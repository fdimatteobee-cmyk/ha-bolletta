"""Native sensors exposing configured electricity or gas bill inputs."""
from __future__ import annotations
from datetime import timedelta
import calendar
import logging
from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, CoordinatorEntity
from .const import DOMAIN, METRICS
from .core.inputs import InputSpec, resolve_input
from .core.periods import BillingPeriod

_LOGGER = logging.getLogger(__name__)
SCAN_INTERVAL = timedelta(seconds=30)

async def async_setup_entry(hass, entry, async_add_entities):
    supply = entry.data["supply"]
    metric_defs = METRICS[supply]
    coordinator = DataUpdateCoordinator(
        hass, _LOGGER, name=f"{DOMAIN}_{entry.entry_id}",
        update_method=lambda: _async_read_values(hass, entry, metric_defs),
        update_interval=SCAN_INTERVAL,
    )
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {}).setdefault("coordinators", {})[entry.entry_id] = {
        "supply": supply,
        "coordinator": coordinator,
    }

    async def _save_period_snapshot(now):
        if now.month not in (2, 4, 6, 8, 10, 12):
            return
        if now.day != calendar.monthrange(now.year, now.month)[1]:
            return
        values = {
            key: value for key, value in coordinator.data["values"].items()
            if key != "period_label" and value is not None
        }
        total_key = "bill_total"
        if values.get(total_key) is None:
            _LOGGER.warning("Skipping %s automatic snapshot: total bill is unavailable", supply)
            return
        period = BillingPeriod.containing(now.date())
        store = hass.data.get(DOMAIN, {}).get("snapshot_store")
        if store is None:
            _LOGGER.error("Snapshot store is unavailable; cannot save %s", supply)
            return
        await hass.async_add_executor_job(
            store.save, supply, period.key, period.label, now.isoformat(), values, "automatic"
        )
        _LOGGER.info("Saved automatic %s snapshot for %s", supply, period.label)

    entry.async_on_unload(
        async_track_time_change(hass, _save_period_snapshot, hour=23, minute=59, second=0)
    )

    async_add_entities(
        BillMetricSensor(coordinator, entry, supply, key, label, unit)
        for key, (label, unit) in metric_defs.items()
    )

async def _async_read_values(hass, entry, metric_defs):
    configured = {**entry.data.get("inputs", {}), **entry.options.get("inputs", {})}
    entity_ids = {
        spec.get("entity_id") for spec in configured.values()
        if isinstance(spec, dict) and spec.get("mode", "entity") == "entity" and spec.get("entity_id")
    }
    entity_states = {}
    for entity_id in entity_ids:
        state = hass.states.get(entity_id)
        if state is not None:
            entity_states[entity_id] = state.state
    values, errors = {}, {}
    for key in metric_defs:
        raw = configured.get(key)
        if not raw:
            values[key] = None
            continue
        try:
            if key == "period_label":
                mode = raw.get("mode", "entity")
                if mode == "fixed":
                    values[key] = str(raw["value"])
                elif mode == "entity":
                    state = hass.states.get(raw["entity_id"])
                    if state is None:
                        raise ValueError(f"Entity {raw['entity_id']} is missing")
                    values[key] = state.state
                else:
                    raise ValueError("Il periodo accetta solo una sorgente entity o fixed")
            else:
                values[key] = resolve_input(InputSpec.from_mapping(raw), entity_states, values)
        except (ValueError, TypeError, ArithmeticError, KeyError) as err:
            values[key] = None
            errors[key] = str(err)
    return {"values": values, "errors": errors}

class BillMetricSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, entry, supply, key, label, unit):
        super().__init__(coordinator)
        self._entry, self._supply, self._key = entry, supply, key
        self._attr_name = label
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_native_unit_of_measurement = unit
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)}, "name": entry.title,
            "manufacturer": "HA Bolletta",
            "model": "Contatore bolletta gas" if supply == "gas" else "Contatore bolletta elettrica",
        }

    @property
    def native_value(self):
        return self.coordinator.data["values"].get(self._key)

    @property
    def extra_state_attributes(self):
        configured = {**self._entry.data.get("inputs", {}), **self._entry.options.get("inputs", {})}
        return {
            "source_mode": configured.get(self._key, {}).get("mode"),
            "configuration_error": self.coordinator.data["errors"].get(self._key),
            "supply": self._supply, "metric": self._key,
        }
