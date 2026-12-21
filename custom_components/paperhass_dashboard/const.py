"""Constants of PaperHass Dashboard."""

from __future__ import annotations

DOMAIN = "paperhass_dashboard"
VERSION = "0.1.0"

# PaperHass downloads the house config from this address (the path of the Thuis panel, so both work the same).
CONFIG_URL = "/thuis_app/thuis-app.js"
# The full (private) Thuis app owns that address when it is loaded.
THUIS_DOMAIN = "thuis_app"
ISSUE_THUIS = "thuis_app_loaded"

# PaperHass cuts the house config out between these two lines.
BLOCK_START = "// ------------------------------------------------------------------ house config"
BLOCK_END = "// ------------------------------------------------------------------ helpers"

# Options (all optional, entity ids)
CONF_LANGUAGE = "language"
CONF_WEATHER = "weather"
CONF_OUTSIDE = "outside_temperature"
CONF_CALENDARS = "calendars"
CONF_SOLAR = "solar_power"
CONF_GRID = "grid_power"
CONF_HOME = "home_power"
CONF_BATTERY = "battery_level"
CONF_BATTERY_POWER = "battery_power"
CONF_GARAGE = "garage"
CONF_FRONT_DOOR = "front_door"
CONF_DOORS = "doors"
CONF_DOOR_LIGHT = "door_light"
CONF_ZONES = "climate_zones"
CONF_ROBOT = "vacuum"
CONF_ROBOT_BATTERY = "vacuum_battery"
CONF_BUTTONS = "buttons"
CONF_ROOM_TEMPS = "room_temperatures"

LANGUAGES = ["en", "nl"]
