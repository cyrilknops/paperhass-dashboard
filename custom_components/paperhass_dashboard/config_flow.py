"""Setup and options of PaperHass Dashboard: entity pickers, all optional."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector

from .builder import language_of
from .const import (
    CONF_BATTERY,
    CONF_BATTERY_POWER,
    CONF_BUTTONS,
    CONF_CALENDARS,
    CONF_DOOR_LIGHT,
    CONF_DOORS,
    CONF_FRONT_DOOR,
    CONF_GARAGE,
    CONF_GRID,
    CONF_HOME,
    CONF_LANGUAGE,
    CONF_OUTSIDE,
    CONF_ROBOT,
    CONF_ROBOT_BATTERY,
    CONF_SOLAR,
    CONF_WEATHER,
    CONF_ZONES,
    DOMAIN,
    LANGUAGES,
)


def _ent(domain: str | list[str], device_class: str | list[str] | None = None, multiple: bool = False):
    cfg: dict[str, Any] = {"domain": domain, "multiple": multiple}
    if device_class:
        cfg["device_class"] = device_class
    return selector.EntitySelector(selector.EntitySelectorConfig(**cfg))


LANGUAGE = selector.SelectSelector(
    selector.SelectSelectorConfig(options=LANGUAGES, translation_key="language", mode=selector.SelectSelectorMode.LIST)
)

# Options pages: key -> fields
PAGES: dict[str, dict[str, Any]] = {
    "general": {
        CONF_LANGUAGE: LANGUAGE,
        CONF_WEATHER: _ent("weather"),
        CONF_OUTSIDE: _ent("sensor", "temperature"),
        CONF_CALENDARS: _ent("calendar", multiple=True),
    },
    "energy": {
        CONF_SOLAR: _ent("sensor", "power"),
        CONF_HOME: _ent("sensor", "power"),
        CONF_GRID: _ent("sensor", "power"),
        CONF_BATTERY: _ent("sensor", "battery"),
        CONF_BATTERY_POWER: _ent("sensor", "power"),
    },
    "security": {
        CONF_FRONT_DOOR: _ent("binary_sensor", ["door", "garage_door", "opening"]),
        CONF_DOORS: _ent("binary_sensor", ["door", "garage_door", "opening", "window"], multiple=True),
        CONF_GARAGE: _ent("cover"),
        CONF_DOOR_LIGHT: _ent(["light", "switch"]),
    },
    "climate": {
        CONF_ZONES: _ent("climate", multiple=True),
    },
    "robot": {
        CONF_ROBOT: _ent("vacuum"),
        CONF_ROBOT_BATTERY: _ent("sensor", "battery"),
    },
    "buttons": {
        CONF_BUTTONS: _ent(["script", "scene"], multiple=True),
    },
}


def _schema(fields: dict[str, Any], current: dict[str, Any]) -> vol.Schema:
    out: dict[Any, Any] = {}
    for key, sel in fields.items():
        value = current.get(key)
        if value in (None, "", []):
            out[vol.Optional(key)] = sel
        else:
            out[vol.Optional(key, description={"suggested_value": value})] = sel
    return vol.Schema(out)


class PaperHassDashboardConfigFlow(ConfigFlow, domain=DOMAIN):
    """One entry per Home Assistant."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        if user_input is not None:
            return self.async_create_entry(title="PaperHass Dashboard", data={}, options=user_input)
        current = {CONF_LANGUAGE: language_of(self.hass.config.language)}
        weather = sorted(self.hass.states.async_entity_ids("weather"))
        if weather:
            current[CONF_WEATHER] = weather[0]
        fields = {CONF_LANGUAGE: LANGUAGE, CONF_WEATHER: _ent("weather")}
        return self.async_show_form(step_id="user", data_schema=_schema(fields, current))

    @staticmethod
    @callback
    def async_get_options_flow(entry: ConfigEntry) -> OptionsFlow:
        return PaperHassDashboardOptionsFlow()


class PaperHassDashboardOptionsFlow(OptionsFlow):
    """A menu with one page per part of the screen. Each page keeps the other pages' values."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self.async_show_menu(step_id="init", menu_options=list(PAGES))

    async def _page(self, page: str, user_input: dict[str, Any] | None) -> ConfigFlowResult:
        current = dict(self.config_entry.options)
        if user_input is not None:
            for key in PAGES[page]:
                if user_input.get(key) in (None, "", []):
                    current.pop(key, None)  # a cleared field is gone
                else:
                    current[key] = user_input[key]
            return self.async_create_entry(data=current)
        return self.async_show_form(step_id=page, data_schema=_schema(PAGES[page], current))

    async def async_step_general(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return await self._page("general", user_input)

    async def async_step_energy(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return await self._page("energy", user_input)

    async def async_step_security(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return await self._page("security", user_input)

    async def async_step_climate(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return await self._page("climate", user_input)

    async def async_step_robot(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return await self._page("robot", user_input)

    async def async_step_buttons(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return await self._page("buttons", user_input)
