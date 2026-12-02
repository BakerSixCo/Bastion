# BASTION field trial form (print one per phone)

Phone: ______________________  BASTION version code: ______________  Date: ____________  Helper: ______________

Weather: ____________________  Temperature: ______  Site(s): ________________________________________

Before leaving: `.\tools\field-trial.ps1 -Before -Serial <phone>` (resets battery and frame statistics; release build,
airplane mode on, Bluetooth back on). After: `.\tools\field-trial.ps1 -After -Serial <phone>`.
Write no message text, names or positions on this sheet beyond the stop numbers.

## GPS (5 cold starts: phone off 30 min+, power on outdoors, open Map, time to first fix)

| Run | Seconds to fix | Accuracy shown (m) | Satellites | Warm start (5 min off) seconds |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

GPS accuracy on surveyed marks (mark id, error in metres): ____________________________________________

## Map (scripted pan back at the PC: `python -I tools/map-journey.py`; in the field: yes/no)

| Screen | Smooth while panning? | Readable in direct sun, light scheme | Dark scheme | With polarised glasses |
|---|---|---|---|---|
| Home | | | | |
| Emergency card | | | | |
| Map | | | | |
| Route banner | | | | |

## Mesh (needs the radios; stops at 0.5, 1, 2, 3, 5 km, woods, town)

| Stop | Range test received / sent | SNR | RSSI | Hops | 10 typed messages: sent / acknowledged | 5 `?` cards answered | 2 `@` locates |
|---|---|---|---|---|---|---|---|
| | | | | | | | |
| | | | | | | | |
| | | | | | | | |
| | | | | | | | |
| | | | | | | | |

Wrong cards seen: ______  Duplicate messages seen: ______  Pod vs bridge notes: ________________________________

## Battery (1 h each, full charge, unplugged; read % at start and end)

| Use | Start % | End % | Notes |
|---|---|---|---|
| Idle, screen off, service + radio | | | |
| Map navigating, screen on, fixed brightness | | | |
| Ask in use | | | |
| Pod attached, idle | | | |

## Gloves, wet screen, one hand (seconds; mis-taps)

| Task | Seconds | Mis-taps |
|---|---|---|
| Start Emergency | | |
| Send a canned message | | |
| Start a route | | |

Problems found (each becomes a check in `tools/phone-check.ps1`): ________________________________________________
