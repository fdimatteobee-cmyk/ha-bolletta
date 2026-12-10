"""Native sensors exposing configured electricity or gas bill inputs."""
from __future__ import annotations
from datetime import timedelta
import logging
from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, CoordinatorEntity
from .const import DOMAIN, METRICS
from .core.inputs import InputSpec, resolve_input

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
