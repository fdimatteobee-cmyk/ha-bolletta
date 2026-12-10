"""Config and guided per-input options flows for HA Bolletta."""
from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import DOMAIN, LEGACY_ENTITY_DEFAULTS, METRICS, SUPPLIES
from .core.inputs import MAX_ABS_INPUT


class BollettaConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            name = user_input["name"].strip()
            await self.async_set_unique_id(user_input["supply"])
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
    """Wizard that configures one numeric input at a time."""

    def __init__(self, config_entry):
        self.config_entry = config_entry
        self._keys = [
            key for key in METRICS[config_entry.data["supply"]]
            if key != "period_label"
        ]
        self._index = 0
        self._inputs = {}

    @property
    def _current_key(self):
        return self._keys[self._index]

    def _show_mode_form(self):
        key = self._current_key
        label = METRICS[self.config_entry.data["supply"]][key][0]
        current = self._inputs.get(key, {})
        schema = vol.Schema({
            vol.Required("mode", default=current.get("mode", "entity")):
                selector.SelectSelector(selector.SelectSelectorConfig(
                    options=[
                        {"value": "entity", "label": "Entità Home Assistant"},
                        {"value": "fixed", "label": "Valore fisso"},
                        {"value": "formula", "label": "Formula"},
                    ],
                    mode=selector.SelectSelectorMode.DROPDOWN,
                ))
        })
        return self.async_show_form(
            step_id="input_mode",
            data_schema=schema,
            description_placeholders={
                "metric": label,
                "progress": f"{self._index + 1}/{len(self._keys)}",
            },
        )

    def _show_value_form(self):
        key = self._current_key
        label = METRICS[self.config_entry.data["supply"]][key][0]
        current = self._inputs.get(key, {})
        mode = current["mode"]
        if mode == "entity":
            field = "entity_id"
            default = current.get(field)
            config = selector.EntitySelector(selector.EntitySelectorConfig())
        elif mode == "fixed":
            field = "value"
            default = current.get(field, 0)
            config = selector.NumberSelector(selector.NumberSelectorConfig(
                min=-MAX_ABS_INPUT, max=MAX_ABS_INPUT, step=0.01,
                mode=selector.NumberSelectorMode.BOX,
            ))
        else:
            field = "formula"
            default = current.get(field, "")
            config = selector.TextSelector(selector.TextSelectorConfig(multiline=False))
        marker = vol.Required(field, default=default) if default is not None else vol.Required(field)
        return self.async_show_form(
            step_id="input_value",
            data_schema=vol.Schema({marker: config}),
            description_placeholders={"metric": label, "mode": mode},
        )

    async def async_step_init(self, user_input=None):
        defaults = self.config_entry.data.get("inputs", {})
        overrides = self.config_entry.options.get("inputs", {})
        self._inputs = {**defaults, **overrides}
        self._index = 0
        return self._show_mode_form()

    async def async_step_input_mode(self, user_input=None):
        if user_input is not None:
            key = self._current_key
            previous = dict(self._inputs.get(key, {}))
            mode = user_input["mode"]
            field_for_mode = {"entity": "entity_id", "fixed": "value", "formula": "formula"}[mode]
            self._inputs[key] = {
                "mode": mode,
                **({field_for_mode: previous[field_for_mode]} if field_for_mode in previous else {}),
            }
            return self._show_value_form()
        return self._show_mode_form()

    async def async_step_input_value(self, user_input=None):
        if user_input is not None:
            key = self._current_key
            self._inputs[key][next(iter(user_input))] = next(iter(user_input.values()))
            self._index += 1
            if self._index >= len(self._keys):
                return self.async_create_entry(title="", data={"inputs": self._inputs})
            return self._show_mode_form()
        return self._show_value_form()
