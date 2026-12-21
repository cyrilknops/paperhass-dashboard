"""The house config file: markers, values as data, languages."""

import json
import re

from custom_components.paperhass_dashboard.builder import build, language_of
from custom_components.paperhass_dashboard.const import BLOCK_END, BLOCK_START

OPTIONS = {
    "weather": "weather.home",
    "calendars": ["calendar.family"],
    "front_door": "binary_sensor.front_door",
    "doors": ["binary_sensor.back_door", "binary_sensor.front_door"],
    "vacuum": "vacuum.robot",
    "buttons": ["script.all_off", "scene.movie"],
    "battery_power": "sensor.battery_power",
}
FACTS = {
    "names": {"script.all_off": 'All "off"', "vacuum.robot": "Robbie", "binary_sensor.back_door": "Back door"},
    "icons": {"script.all_off": "mdi:power"},
    "robot_battery": "sensor.robot_battery",
    "room_temps": {"kitchen": "sensor.kitchen_temperature"},
}


def consts(text: str) -> dict:
    """Read the constants back (each line is `const NAME = <json>;`)."""
    block = text[text.index(BLOCK_START) : text.index(BLOCK_END)]
    out = {}
    for m in re.finditer(r"^const ([A-Z_]+) = (.*);$", block, re.M):
        if not m.group(2).startswith("new RegExp"):
            out[m.group(1)] = json.loads(m.group(2))
    return out


def test_markers_version_and_language():
    text = build(OPTIONS, "en-GB", FACTS)
    assert text.index("const APP_VERSION") < text.index(BLOCK_START) < text.index(BLOCK_END)
    c = consts(text)
    assert c["LANG"] == "en" and c["DAYS"][1] == "Monday" and c["WEATHER"]["sunny"] == ["Sunny", "mdi:weather-sunny"]
    assert consts(build(OPTIONS, "nl", FACTS))["DAYS"][1] == "maandag"
    assert language_of("nl-BE") == "nl" and language_of("de") == "en" and language_of(None) == "en"


def test_entities_doors_robot_buttons():
    c = consts(build(OPTIONS, "en", FACTS))
    e = c["E"]
    assert e["weather"] == "weather.home" and e["calendars"] == [["calendar.family", "calendar.family", ""]]
    # the front door first, once; names from HA
    assert e["door"] == "binary_sensor.front_door"
    assert e["doors"] == [["binary_sensor.front_door", "binary_sensor.front_door"], ["binary_sensor.back_door", "Back door"]]
    assert e["battPower"] == "sensor.battery_power"
    assert "grid" not in e and "garage" not in e  # not set: not in the file, so the tile is hidden
    assert c["ROBOT"]["naam"] == "Robbie" and c["ROBOT"]["battery"] == "sensor.robot_battery"
    assert c["ROBOT"]["rooms"] == [["all", "Whole house", None, "mdi:home-outline"]]
    assert c["SNEL"] == [
        {"s": "script.all_off", "n": 'All "off"', "ic": "mdi:power"},
        {"s": "scene.movie", "n": "scene.movie", "ic": "mdi:palette"},
    ]
    assert c["ROOM_TEMP"] == {"kitchen": "sensor.kitchen_temperature"}
    assert c["FLOORS"] is None and c["LABELS"] == {}


def test_names_cannot_become_code():
    evil = {"names": {"script.x": "'; fetch('http://x'); //\n</script>"}}
    text = build({"buttons": ["script.x"]}, "en", evil)
    line = next(l for l in text.splitlines() if l.startswith("const SNEL"))
    assert json.loads(line[len("const SNEL = ") : -1])[0]["n"] == evil["names"]["script.x"]
    assert "\nfetch(" not in text


def test_no_robot_no_entities():
    c = consts(build({}, "en", {}))
    assert c["ROBOT"] is None and c["E"] == {} and c["SNEL"] == []
