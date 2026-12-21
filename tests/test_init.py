"""Setup, options pages and the config view."""

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import issue_registry as ir
from homeassistant.setup import async_setup_component

from custom_components.paperhass_dashboard.const import CONFIG_URL, DOMAIN, ISSUE_THUIS


async def _setup(hass: HomeAssistant) -> config_entries.ConfigEntry:
    assert await async_setup_component(hass, "http", {})
    hass.states.async_set("weather.home", "sunny", {"friendly_name": "Home"})
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"language": "en", "weather": "weather.home"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    return hass.config_entries.async_entries(DOMAIN)[0]


async def test_setup_options_and_view(hass: HomeAssistant, hass_client, hass_client_no_auth) -> None:
    entry = await _setup(hass)
    hass.states.async_set("script.all_off", "off", {"friendly_name": "All off", "icon": "mdi:power"})
    hass.states.async_set("binary_sensor.front", "off", {"friendly_name": "Front door", "device_class": "door"})

    # one options page: the others keep their values
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    assert flow["type"] is FlowResultType.MENU and "buttons" in flow["menu_options"]
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"next_step_id": "buttons"})
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"buttons": ["script.all_off"]})
    assert flow["type"] is FlowResultType.CREATE_ENTRY
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"next_step_id": "security"})
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"front_door": "binary_sensor.front"})
    assert entry.options["weather"] == "weather.home" and entry.options["buttons"] == ["script.all_off"]
    assert entry.options["front_door"] == "binary_sensor.front"

    # the file needs the HA token
    assert (await (await hass_client_no_auth()).get(CONFIG_URL)).status == 401
    resp = await (await hass_client()).get(CONFIG_URL)
    assert resp.status == 200 and resp.headers["Content-Type"].startswith("application/javascript")
    text = await resp.text()
    assert '"n": "All off"' in text and '"ic": "mdi:power"' in text
    assert '"doors": [["binary_sensor.front", "Front door"]]' in text and 'const LANG = "en";' in text

    # clearing a field removes it
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"next_step_id": "buttons"})
    await hass.config_entries.options.async_configure(flow["flow_id"], {})
    assert "buttons" not in entry.options and entry.options["front_door"] == "binary_sensor.front"

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert (await (await hass_client()).get(CONFIG_URL)).status == 404


async def test_only_one_entry(hass: HomeAssistant) -> None:
    await _setup(hass)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert result["type"] is FlowResultType.ABORT


async def test_steps_aside_for_the_thuis_app(hass: HomeAssistant, hass_client) -> None:
    hass.config.components.add("thuis_app")
    await _setup(hass)
    assert ir.async_get(hass).async_get_issue(DOMAIN, ISSUE_THUIS) is not None
    assert (await (await hass_client()).get(CONFIG_URL)).status == 404
