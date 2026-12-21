"""PaperHass Dashboard: the house config for the PaperHass Thuis design, without the Thuis app."""

from __future__ import annotations

import logging
from typing import Any

from aiohttp import web

from homeassistant.components.http import HomeAssistantView
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir

from .builder import build
from .const import (
    CONF_LANGUAGE,
    CONF_ROBOT,
    CONFIG_URL,
    DOMAIN,
    ISSUE_THUIS,
    OWN_URL,
    THUIS_DOMAIN,
)

_LOGGER = logging.getLogger(__name__)
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
_VIEW = f"{DOMAIN}_view"


def thuis_app_present(hass: HomeAssistant) -> bool:
    """The Thuis app owns CONFIG_URL when it is loaded or has a config entry (also a disabled one:
    its component still serves the panel files). Config entries are known before any setup, so
    this does not depend on which integration HA sets up first."""
    return THUIS_DOMAIN in hass.config.components or bool(
        hass.config_entries.async_entries(THUIS_DOMAIN)
    )


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    ir.async_delete_issue(hass, DOMAIN, ISSUE_THUIS)  # notice of 0.1.0; both together is fine now
    hass.data[DOMAIN] = entry.entry_id
    views: set[str] = hass.data.setdefault(_VIEW, set())
    if OWN_URL not in views:
        hass.http.register_view(HouseConfigView(OWN_URL))
        views.add(OWN_URL)
    if thuis_app_present(hass):
        _LOGGER.info("The Thuis app is there: PaperHass Dashboard serves only %s", OWN_URL)
    elif CONFIG_URL not in views:
        hass.http.register_view(HouseConfigView(CONFIG_URL))
        views.add(CONFIG_URL)
    entry.async_on_unload(entry.add_update_listener(_updated))
    return True


async def _updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Nothing to reload: the file is made on each request from the newest options."""


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if hass.data.get(DOMAIN) == entry.entry_id:
        hass.data.pop(DOMAIN)
    ir.async_delete_issue(hass, DOMAIN, ISSUE_THUIS)
    return True


def options_of(entry: ConfigEntry) -> dict[str, Any]:
    return {**entry.data, **entry.options}


def facts(hass: HomeAssistant, options: dict[str, Any]) -> dict[str, Any]:
    """Names and icons of the chosen entities, the robot's battery and a temperature sensor per room."""
    ent_reg = er.async_get(hass)
    dev_reg = dr.async_get(hass)
    ids: list[str] = []
    for value in options.values():
        if isinstance(value, str) and "." in value:
            ids.append(value)
        elif isinstance(value, list):
            ids += [v for v in value if isinstance(v, str)]
    names: dict[str, str] = {}
    icons: dict[str, str] = {}
    for entity_id in ids:
        state = hass.states.get(entity_id)
        reg = ent_reg.async_get(entity_id)
        name = state.attributes.get("friendly_name") if state else None
        names[entity_id] = name or (reg and (reg.name or reg.original_name)) or entity_id
        icon = (state and state.attributes.get("icon")) or (reg and (reg.icon or reg.original_icon))
        if icon:
            icons[entity_id] = icon

    out: dict[str, Any] = {"names": names, "icons": icons}

    if (vac := options.get(CONF_ROBOT)) and (reg := ent_reg.async_get(vac)) and reg.device_id:
        for ent in er.async_entries_for_device(ent_reg, reg.device_id):
            state = hass.states.get(ent.entity_id)
            if ent.domain == "sensor" and state and state.attributes.get("device_class") == "battery":
                out["robot_battery"] = ent.entity_id
                break

    temps: dict[str, str] = {}
    for ent in ent_reg.entities.values():
        if ent.domain != "sensor" or ent.disabled_by or ent.hidden_by or ent.entity_category:
            continue
        state = hass.states.get(ent.entity_id)
        if not state or state.attributes.get("device_class") != "temperature":
            continue
        area = ent.area_id or (ent.device_id and (dev := dev_reg.async_get(ent.device_id)) and dev.area_id)
        if area and ar.async_get(hass).async_get_area(area) and area not in temps:
            temps[area] = ent.entity_id
    out["room_temps"] = temps
    return out


class HouseConfigView(HomeAssistantView):
    """GET the house config (OWN_URL, and CONFIG_URL without the Thuis app), with the HA token
    PaperHass already has."""

    requires_auth = True

    def __init__(self, url: str) -> None:
        self.url = url
        self.name = "api:paperhass_dashboard:" + ("own" if url == OWN_URL else "config")

    async def get(self, request: web.Request) -> web.Response:
        hass: HomeAssistant = request.app["hass"]
        entry_id = hass.data.get(DOMAIN)
        entry = hass.config_entries.async_get_entry(entry_id) if entry_id else None
        if entry is None:
            return web.Response(status=404, text="PaperHass Dashboard is not set up")
        options = options_of(entry)
        text = build(options, options.get(CONF_LANGUAGE) or hass.config.language, facts(hass, options))
        return web.Response(
            text=text, content_type="application/javascript", charset="utf-8",
            headers={"Cache-Control": "no-cache"},
        )

