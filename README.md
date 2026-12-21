# PaperHass Dashboard

The house config for the **Thuis** design of [PaperHass](https://github.com/cyrilknops/paperhass) (Home Assistant
on the reMarkable), set up in Home Assistant with a form. You do not need the private Thuis app.

![Thuis home screen on the reMarkable](https://raw.githubusercontent.com/cyrilknops/paperhass/main/docs/screenshots/thuis-en.png)

PaperHass reads its home screen settings (weather, agenda, quick buttons, robot vacuum, doors …) from
`/paperhass_dashboard/house.js` (and `/thuis_app/thuis-app.js`, for PaperHass 0.3.0) on your Home Assistant. This
integration makes that file from the options you pick. The
rooms, floors, lights and devices come from Home Assistant itself (areas and floors).

## Install

1. **HACS** → three dots → *Custom repositories* → add `https://github.com/cyrilknops/paperhass-dashboard` as an
   *Integration*. Install **PaperHass Dashboard** and restart Home Assistant.
   (By hand: copy `custom_components/paperhass_dashboard` to your `/config/custom_components/` and restart.)
2. **Settings → Devices & services → Add integration → PaperHass Dashboard.** Pick the language (English or Dutch)
   and your weather entity.
3. **Configure** the integration for the rest. Every field is optional; a part of the screen that you leave empty
   is not shown.

| Page | What it fills on the tablet |
|---|---|
| General | Language, weather, outside temperature, calendars for the agenda |
| Energy | Solar, house use, grid (negative = to the grid), home battery % and its power (charging or discharging) |
| Security | Front door, other doors and windows, garage door, door light |
| Climate | Heating zones (room temperatures are found by themselves: a temperature sensor in each area) |
| Robot vacuum | The robot card; *Whole house* starts `vacuum.start` |
| Quick buttons | Scripts and scenes as buttons on the home screen (name and icon from Home Assistant) |

4. Install PaperHass **v0.3 or later** on the tablet (see its README) and pick the Thuis design. After a change here,
   tap ↻ on the tablet.

Tip: give your areas a floor and an icon in Home Assistant. The *Kamers* page groups rooms by floor. The
*Je bent in* card shows your room when you use a room tracker such as
[Room Presence](https://github.com/cyrilknops/room-presence).

## How it works

- The file is made on each request from the newest options, so there is nothing to reload.
- It holds only data: every name and entity id is written as JSON, never as code. PaperHass runs it in a sandboxed
  JavaScript engine without network or file access.
- The address needs a Home Assistant token (the one PaperHass already uses).
- If the full Thuis app (`thuis_app`) is installed too, it keeps `/thuis_app/thuis-app.js` and this integration
  serves only `/paperhass_dashboard/house.js`. PaperHass 0.3.1 and newer then show **Settings → House config** to
  choose between the two (the Thuis app by default).

## Development

```bash
pip install pytest-homeassistant-custom-component
python -m pytest -q
```

MIT license.
