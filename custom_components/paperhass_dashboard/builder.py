"""Build the PaperHass house config: a JavaScript file with constants only.

PaperHass downloads this file, cuts out the block between BLOCK_START and BLOCK_END and runs it in a sandboxed JS
engine. Every value is written with json.dumps, so a name or an entity id can never become code.
"""

from __future__ import annotations

import json
from typing import Any

from .const import (
    BLOCK_END,
    BLOCK_START,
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
    CONF_OUTSIDE,
    CONF_ROBOT,
    CONF_ROBOT_BATTERY,
    CONF_SOLAR,
    CONF_WEATHER,
    CONF_ZONES,
    VERSION,
)

TEXTS: dict[str, dict[str, Any]] = {
    "en": {
        "days": ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
        "months": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
                   "November", "December"],
        "weather": {
            "clear-night": "Clear", "cloudy": "Cloudy", "fog": "Fog", "hail": "Hail", "lightning": "Thunderstorm",
            "lightning-rainy": "Thunder and rain", "partlycloudy": "Partly cloudy", "pouring": "Pouring rain",
            "rainy": "Rain", "snowy": "Snow", "snowy-rainy": "Sleet", "sunny": "Sunny", "windy": "Windy",
            "windy-variant": "Windy", "exceptional": "Exceptional",
        },
        "robot": {
            "cleaning": "Cleaning", "returning": "Going back to the dock", "docked": "Docked", "charging": "Charging",
            "idle": "Idle", "paused": "Paused", "error": "Error",
        },
        "whole_house": "Whole house",
    },
    "nl": {
        "days": ["zondag", "maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag"],
        "months": ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober",
                   "november", "december"],
        "weather": {
            "clear-night": "Helder", "cloudy": "Bewolkt", "fog": "Mist", "hail": "Hagel", "lightning": "Onweer",
            "lightning-rainy": "Onweer en regen", "partlycloudy": "Half bewolkt", "pouring": "Stortregen",
            "rainy": "Regen", "snowy": "Sneeuw", "snowy-rainy": "Natte sneeuw", "sunny": "Zonnig",
            "windy": "Winderig", "windy-variant": "Winderig", "exceptional": "Uitzonderlijk",
        },
        "robot": {
            "cleaning": "Bezig", "returning": "Terug naar de basis", "docked": "In de basis", "charging": "Laden",
            "idle": "Klaar", "paused": "Gepauzeerd", "error": "Fout",
        },
        "whole_house": "Alles",
    },
}

WEATHER_ICONS = {
    "clear-night": "mdi:weather-night", "cloudy": "mdi:weather-cloudy", "fog": "mdi:weather-fog",
    "hail": "mdi:weather-hail", "lightning": "mdi:weather-lightning", "lightning-rainy": "mdi:weather-lightning-rainy",
    "partlycloudy": "mdi:weather-partly-cloudy", "pouring": "mdi:weather-pouring", "rainy": "mdi:weather-rainy",
    "snowy": "mdi:weather-snowy", "snowy-rainy": "mdi:weather-snowy-rainy", "sunny": "mdi:weather-sunny",
    "windy": "mdi:weather-windy", "windy-variant": "mdi:weather-windy-variant",
    "exceptional": "mdi:alert-circle-outline",
}

# Kinds of entities that are tiles in a room (Kamers), and words that make a switch a light.
ROOM_DOMAINS = ["light", "switch", "fan", "cover", "media_player", "humidifier", "vacuum"]
LIGHTLIKE = r"light|lamp|spot|led|licht|verlichting"
# Integration words at the end of a device name, cut off on the tablet ("Desk lamp Zigbee" -> "Desk lamp").
INT_WORDS = ["Tuya Local", "Android TV", "Fully Kiosk", "Browser Mod", "HomeWizard", "SwitchBot", "ESPHome", "HomeKit",
             "Zigbee", "Matter", "Shelly", "Tuya", "WLED", "Hue", "Z-Wave"]
EXCLUDE_PLATFORMS = ["fully_kiosk", "browser_mod"]


def language_of(lang: str | None) -> str:
    """'nl' for Dutch, else 'en'."""
    return "nl" if (lang or "").lower().startswith("nl") else "en"


def _pairs(ids: list[str], names: dict[str, str]) -> list[list[str]]:
    return [[i, names.get(i) or i] for i in ids if i]


def build(options: dict[str, Any], lang: str, facts: dict[str, Any]) -> str:
    """The file. facts: what comes from HA at build time (names, icons, room temperatures)."""
    lang = language_of(lang)
    t = TEXTS[lang]
    names: dict[str, str] = facts.get("names", {})
    icons: dict[str, str] = facts.get("icons", {})
    opt = lambda k: options.get(k) or None  # noqa: E731
    many = lambda k: [x for x in (options.get(k) or []) if x]  # noqa: E731

    front = opt(CONF_FRONT_DOOR)
    doors = ([front] if front else []) + [d for d in many(CONF_DOORS) if d != front]
    e: dict[str, Any] = {
        "weather": opt(CONF_WEATHER),
        "outside": opt(CONF_OUTSIDE),
        "calendars": [[c, names.get(c) or c, ""] for c in many(CONF_CALENDARS)],
        "pv": opt(CONF_SOLAR),
        "grid": opt(CONF_GRID),
        "homeLoad": opt(CONF_HOME),
        "batt": opt(CONF_BATTERY),
        "battPower": opt(CONF_BATTERY_POWER),  # positive = charging
        "garage": opt(CONF_GARAGE),
        "door": front,
        "doors": _pairs(doors, names),
        "doorLight": opt(CONF_DOOR_LIGHT),
        "zones": _pairs(many(CONF_ZONES), names),
    }
    e = {k: v for k, v in e.items() if v not in (None, [])}

    robot: dict[str, Any] = {}
    if vac := opt(CONF_ROBOT):
        robot = {
            "id": vac,
            "naam": names.get(vac) or vac,
            "battery": opt(CONF_ROBOT_BATTERY) or facts.get("robot_battery"),
            "status": t["robot"],
            "rooms": [["all", t["whole_house"], None, "mdi:home-outline"]],
            "modes": [],
        }
        robot = {k: v for k, v in robot.items() if v is not None}

    snel = [
        {"s": b, "n": names.get(b) or b, "ic": icons.get(b) or ("mdi:palette" if b.startswith("scene.") else "mdi:play")}
        for b in many(CONF_BUTTONS)
    ]

    consts: list[tuple[str, Any]] = [
        ("LANG", lang),
        ("E", e),
        ("LABELS", {}),
        ("LABEL_RULES", []),
        ("AREA_NL", {}),
        ("FLOORS", None),  # the floors of Home Assistant
        ("HIDE_AREAS", []),
        ("ROOM_TEMP", facts.get("room_temps", {})),
        ("EXTRA_IN_ROOM", {}),
        ("HIDE_ENTITIES", []),
        ("ALWAYS_ON", []),
        ("HOUSE_IGNORE", []),
        ("LIGHT_SWITCHES", []),
        ("RELAY_LIGHTS", []),
        ("POWER_LIGHTS", []),
        ("BOILER", {}),
        ("GARAGE_STATES", {}),
        ("EXCLUDE_PLATFORMS", EXCLUDE_PLATFORMS),
        ("ROBOT", robot or None),
        ("ROOM_DOMAINS", ROOM_DOMAINS),
        ("SNEL", snel),
        ("WEATHER", {k: [v, WEATHER_ICONS[k]] for k, v in t["weather"].items()}),
        ("DAYS", t["days"]),
        ("MONTHS", t["months"]),
        ("INT_WORDS", INT_WORDS),
        ("PANEL", {"neverOff": []}),
    ]
    lines = [
        f"// PaperHass Dashboard {VERSION}: the house config for PaperHass, made from the integration's options.",
        "// Made by Home Assistant on each request; change it in Settings > Devices & services > PaperHass Dashboard.",
        f"const APP_VERSION = {json.dumps('paperhass-dashboard ' + VERSION)};",
        BLOCK_START,
    ]
    lines += [f"const {name} = {json.dumps(value, ensure_ascii=False)};" for name, value in consts]
    lines.append(f"const LIGHTLIKE = new RegExp({json.dumps(LIGHTLIKE)}, 'i');")
    lines += [BLOCK_END, ""]
    return "\n".join(lines)
