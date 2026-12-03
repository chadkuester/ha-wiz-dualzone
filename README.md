# ha-wiz-dualzone

Custom Home Assistant `wiz` integration with **per-zone control for dual-head
WiZ devices** — built for the HALO RL Dual Zone canless downlights
(RLWZDZC6, module `ESP20_DHRGB_01`), where the center flood and the halo
ring are independently controllable at the protocol level but stock HA
treats the fixture as a single light.

Fixes the root cause of
[home-assistant/core#121403](https://github.com/home-assistant/core/issues/121403).

> **Status:** this is a stopgap. Dual-zone support is being added to core
> in [home-assistant/core#177502](https://github.com/home-assistant/core/pull/177502).
> Once that ships in a Home Assistant release, remove this component and use
> the built-in WiZ integration; this repo will then be archived.
>
> Tested on Home Assistant 2026.11.3 with pywizlight 0.6.7; also reported
> working on 2026.12.0b2. HA 2026.12 is not required.

## What it does

For a dual-head fixture, HA gets **two light entities** instead of one:

| Entity | Zone | setPilot key |
|---|---|---|
| `light.<device>_center` | Center flood | `{"devices": 1}` |
| `light.<device>_ring`   | Halo ring    | `{"devices": 2}` |

Each has independent on/off, color (RGB or CCT), and brightness.
Single-head devices behave exactly as stock.

## Why stock HA can't do this

1. Dual-head support landed in pywizlight in PRs #193/#197 (0.6.4/0.6.5),
   but HA pinned `pywizlight==0.6.3` until 2026.12, which pins 0.6.7. This
   component requires **0.6.7** on any HA version: 0.6.6 (PR #209) fixed
   dual-head push updates, which on 0.6.5 left the zone state 12+ s behind
   the fixture.
2. Stock `light.py` creates one entity per bulb and never passes
   `device=` to `PilotBuilder`, so every command hits both zones.
3. The "Dual Head Ratio" number polls `get_ratio()`, but zone-based dual
   heads (like the HALO cans) never report a ratio in any getter or push —
   hence the permanently-unavailable entity in #121403. This component
   gates that entity on the device actually reporting a ratio.

## Protocol notes (verified on real RLWZDZC6 hardware, fw 1.38.0)

- `setPilot` zone selector is the `devices` key, **1-based** (1=center,
  2=ring). Requires at least one real state param alongside it.
- `getPilot` reads are **0-based** (`{"devices": 0}` → head 1,
  `{"devices": 1}` → head 2) — asymmetric with the write side.
  pywizlight 0.6.5+ `updateState()` handles this.
- Per-zone state is also pushed via `syncPilot` on UDP 38900, one frame
  per head, tagged `devices: 1` / `devices: 2`. Push registration expires
  after a few minutes; pywizlight re-registers automatically.
- `ratio` is accepted and bounds-checked (0-100) by this firmware but has
  no visible effect and is never reported back.

## Install

### Via HACS (recommended)

1. HACS → three-dot menu → **Custom repositories** → add this repo's URL,
   category **Integration**.
2. Install **WiZ Dual Zone**, then restart Home Assistant.

### Manual

1. Copy `custom_components/wiz/` into `/config/custom_components/wiz/` on
   the HA box (File Editor, Samba, or SSH with protection mode off).
2. Restart Home Assistant. The custom component shadows core `wiz`;
   HA installs `pywizlight==0.6.7` automatically from the manifest.
3. Existing WiZ config entries pick up the new entities. For a dual-head
   fixture the old single light entity is replaced by `Center` and `Ring`
   entities (new unique_ids: `<mac>_zone_1` / `<mac>_zone_2`).

To revert: delete `/config/custom_components/wiz/` and restart.

## Changes vs core (HA 2026.7 `homeassistant/components/wiz`)

- `manifest.json` — `pywizlight==0.6.7`, added `version` (required for
  custom components).
- `light.py` — two entities per dual-head fixture; `device=` passed on
  turn_on/turn_off; per-zone state readback; per-zone `is_on`.
- `utils.py` — `zone_parser()` helper (0.6.5+ list-state aware, 0.6.3
  fallback).
- `__init__.py` — push callback handles the 0.6.5+ per-head state list.
- `number.py` / `sensor.py` / `binary_sensor.py` / `fan.py` — adapted to
  list-based state; ratio entity gated on runtime ratio support.
