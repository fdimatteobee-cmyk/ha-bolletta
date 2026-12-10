"""Config and options flows for HA Bolletta."""
from __future__ import annotations
import json
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector
from .const import DOMAIN, SUPPLIES, LEGACY_ENTITY_DEFAULTS

class BollettaConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            name = user_input["name"].strip()
            await self.async_set_unique_id(f"{user_input['supply']}_{name.lower()}")
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=name,
                data={
                    "supply": user_input["supply"],
                    "name": name,
                    "inputs": {
                        key: {"mode": "entity", "entity_id": entity_id}
                        for key, entity_id in LEGACY_ENTITY_DEFAULTS[user_input["supply"]].items()
                    },
                },
            )
        schema = vol.Schema({
            vol.Required("name"): str,
            vol.Required("supply"): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=[{"value": key, "label": label} for key, label in SUPPLIES.items()],
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
        })
        return self.async_show_form(step_id="user", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return BollettaOptionsFlow(config_entry)

class BollettaOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry):
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                raw = json.loads(user_input["inputs_json"] or "{}")
                if not isinstance(raw, dict):
                    raise ValueError("La configurazione deve essere un oggetto JSON.")
                for key, item in raw.items():
                    if not isinstance(item, dict) or item.get("mode") not in {"entity", "fixed", "formula"}:
                        raise ValueError(f"Configurazione non valida per {key}.")
                return self.async_create_entry(title="", data={"inputs": raw})
            except (json.JSONDecodeError, ValueError):
                errors["base"] = "invalid_json"
        current = self.config_entry.options.get("inputs", {})
        schema = vol.Schema({
            vol.Required("inputs_json", default=json.dumps(current, ensure_ascii=False, indent=2)):
                selector.TextSelector(selector.TextSelectorConfig(multiline=True))
        })
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
