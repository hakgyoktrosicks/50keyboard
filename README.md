# 50keyboard

50% keyboard PCB project, designed in KiCad 10.

## Directory layout

| Path | Contents |
| --- | --- |
| `hardware/` | KiCad 10 project (`50keyboard.kicad_pro` / `.kicad_sch` / `.kicad_pcb`) |
| `hardware/libraries/` | Custom symbols, footprints and 3D models |
| `production/gerber/` | Gerber and drill files for fabrication |
| `production/bom-cpl/` | BOM and pick-and-place (CPL) files for assembly |
| `case/` | Case and plate designs (DXF / STEP / STL) |
| `firmware/` | Keyboard firmware (e.g. QMK / ZMK / Vial keymaps) |
| `docs/` | Build guide, notes and images |
| `datasheets/` | Component datasheets |

## Status

Work in progress.

## License

Copyright (c) 2026 hakgyoktrosicks

The hardware design files, case design and documentation in this repository are licensed under the CERN Open Hardware Licence Version 2 - Permissive (`CERN-OHL-P-2.0`). See [LICENSE](LICENSE).

Firmware will be licensed separately (expected GPL-2.0-or-later, following QMK / Vial); its license will be stated in `firmware/` when added.

Datasheets are not included; see [datasheets/README.md](datasheets/README.md) for their sources.
