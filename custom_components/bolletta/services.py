"""Snapshot and history services for HA Bolletta."""
from __future__ import annotations

from datetime import datetime
import sqlite3
import logging
from pathlib import Path
from typing import Any

import voluptuous as vol
from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN
from .core.storage import SnapshotStore
from .core.history import build_history_view, normalize_history_records
from .core.migration import import_legacy_database
from .core.periods import BillingPeriod

_LOGGER = logging.getLogger(__name__)

_CREATE_SCHEMA = vol.Schema({
    vol.Required("supply"): vol.In(["electricity", "gas"]),
    vol.Required("period_key"): cv.string,
    vol.Required("period_label"): cv.string,
    vol.Required("values"): dict,
    vol.Optional("captured_at"): cv.string,
    vol.Optional("source", default="manual"): cv.string,
})


async def async_setup_services(hass: HomeAssistant) -> None:
    """Register persistence services once for the integration domain."""
    if hass.data.get(DOMAIN, {}).get("services_registered"):
        return

    folder = Path(hass.config.path("bollette"))
    store = SnapshotStore(folder / "history.db")
    hass.data.setdefault(DOMAIN, {})["snapshot_store"] = store

    # Import each legacy database once, only when that supply has no new-format history.
    legacy_sources = {
        "electricity": folder / "bollette.db",
        "gas": folder / "bollette_gas.db",
    }
    for supply, legacy_path in legacy_sources.items():
        existing = await hass.async_add_executor_job(store.list, supply, 1)
        if not existing and legacy_path.is_file():
            try:
                imported = await hass.async_add_executor_job(
                    import_legacy_database, legacy_path, supply, store
                )
            except (OSError, sqlite3.DatabaseError, ValueError):
                # A damaged or incompatible legacy DB must not prevent HA startup.
                _LOGGER.exception(
                    "Unable to import legacy %s database; it was left untouched",
                    supply,
                )
                continue
            if imported:
                _LOGGER.info("Imported %s legacy %s snapshots", imported, supply)

    async def create_snapshot(call: ServiceCall) -> None:
        payload = dict(call.data["values"])
        captured_at = call.data.get("captured_at") or datetime.now().astimezone().isoformat()
        await hass.async_add_executor_job(
            store.save,
            call.data["supply"],
            call.data["period_key"],
            call.data["period_label"],
            captured_at,
            payload,
            call.data.get("source", "manual"),
        )
        _LOGGER.info(
            "Saved %s snapshot for %s (%s)",
            call.data["supply"], call.data["period_label"], call.data.get("source", "manual"),
        )

    async def get_history(call: ServiceCall) -> dict[str, Any]:
        supply = call.data["supply"]
        limit = call.data.get("limit", 6)
        records = await hass.async_add_executor_job(store.list, supply, limit)
        records = normalize_history_records(records)
        view = build_history_view(records, call.data.get("period_key"), count=min(limit, 6))

        # Keep the current live calculation separate from persisted historical data.
        now = datetime.now().astimezone()
        current_period = BillingPeriod.containing(now.date())
        live_entry = next(
            (
                item for item in hass.data.get(DOMAIN, {}).get("coordinators", {}).values()
                if item["supply"] == supply
            ),
            None,
        )
        live_data = live_entry["coordinator"].data if live_entry else None
        current_values = (
            {
                key: value
                for key, value in live_data["values"].items()
                if key != "period_label"
            }
            if live_data else None
        )
        current_errors = live_data["errors"] if live_data else None

        return {
            "supply": supply,
            "records": records,
            "selected": view["selected"],
            "chart": view["chart"],
            "available_periods": view["available_periods"],
            "current_period": {
                "period_key": current_period.key,
                "period_label": current_period.label,
            },
            "current_values": current_values,
            "current_errors": current_errors,
        }

    hass.services.async_register(
        DOMAIN, "create_snapshot", create_snapshot, schema=_CREATE_SCHEMA,
    )
    hass.services.async_register(
        DOMAIN, "get_history", get_history,
        schema=vol.Schema({
            vol.Required("supply"): vol.In(["electricity", "gas"]),
            vol.Optional("limit", default=12): vol.All(vol.Coerce(int), vol.Range(min=1, max=120)),
            vol.Optional("period_key"): cv.string,
        }),
        supports_response=SupportsResponse.ONLY,
    )
    hass.data[DOMAIN]["services_registered"] = True
