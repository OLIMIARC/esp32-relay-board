# ESP32 2-Channel Relay Board — KiCad PCB

A 100 × 80 mm two-layer carrier board for the **ESP32 DevKitC v4 (38-pin)** that switches two 5 V relays. It's designed in KiCad 7, passes design-rule checks, and the Gerbers are ready to order from JLCPCB, PCBWay or any other fab.

![PCB top](docs/pcb-top.png)

| | |
|---|---|
| **Schematic** | [docs/schematic.pdf](docs/schematic.pdf) |
| **Gerbers + drill (fab-ready zip)** | [fab/esp32-relay-board-gerbers-jlcpcb.zip](fab/esp32-relay-board-gerbers-jlcpcb.zip) |
| **Bill of materials** | [fab/bom.csv](fab/bom.csv) |
| **DRC report** | [docs/drc-report.txt](docs/drc-report.txt): 0 violations, 0 unconnected pads |
| **KiCad project** | [hardware/](hardware/) |

## Specifications

- **Board:** 100 × 80 mm, 2 layers, 1.6 mm FR-4, 4 × M3 mounting holes, 3 mm corner radius
- **Supply:** 5 V DC through a screw terminal, 100 µF bulk capacitor. The same rail feeds the ESP32's 5 V pin.
- **Relays:** 2 × SRD-05VDC-SL-C (SPDT). Each has a 3-way screw terminal labelled **NC / COM / NO** on the board.
- **Control pins:** GPIO19 drives Relay 1 and GPIO4 drives Relay 2. Neither is a strapping pin, so both relays stay off while the ESP32 boots.
- **Drivers:** 2N3904 low-side switch per relay, 470 Ω base resistor (about 5.5 mA base drive against a 72 mA coil, forced β ≈ 13, so the transistor fully saturates), 1N4007 flyback diode, and a red LED that shows the relay state.
- **Parts:** all through-hole, easy to hand-solder

## Layout decisions

- **Three track classes:** signals 0.4 mm, 5 V and coil current 1.0 mm, relay contacts 2.0 mm. Net classes are defined in the project file, so KiCad's DRC enforces them.
- **Isolated contact side.** The relay contacts and terminals sit on their own side of the board with a 1 mm contact clearance rule. A keep-out area stops the ground pour from reaching them.
- **Solid ground pour** on the bottom layer, with thermal reliefs so pads are easy to solder.
- **Short coil loops:** each transistor, relay coil and flyback diode are placed close together to keep the switching current loop small.
- **Crossings on the bottom layer.** The two coil links cross the 5 V spine on the bottom layer, so the top-layer power path has no breaks.
- **ESP32 in sockets:** the DevKitC plugs into two 1×19 female headers, antenna end marked on the silkscreen, so the module can be swapped or reflashed.

> **Mains warning:** the SRD relay is rated 10 A / 250 VAC, but this board isn't certified for mains. For mains loads, use an enclosure, fuse the load, and have the wiring checked by a qualified electrician.

## Bill of materials

| Qty | Ref | Part |
|---|---|---|
| 2 | J1, J2 | 1×19 female header, 2.54 mm |
| 2 | K1, K2 | SRD-05VDC-SL-C relay |
| 2 | Q1, Q2 | 2N3904 NPN (TO-92) |
| 2 | D1, D2 | 1N4007 |
| 2 | D3, D4 | 5 mm red LED |
| 2 | R1, R2 | 470 Ω ¼ W (base) |
| 2 | R3, R4 | 1 kΩ ¼ W (LED) |
| 1 | C1 | 100 µF 16 V electrolytic |
| 1 | J3 | 2-pin 5.00 mm screw terminal |
| 2 | J4, J5 | 3-pin 5.00 mm screw terminal |

## Test firmware

`firmware/relay_test/relay_test.ino` is a serial console for bring-up. Send `1` or `2` to toggle a relay, or `0` to turn both off.

## How it was built

The design is generated from one source of truth, `gen/design.py`, which lists every part, footprint and pin connection. The scripts build the schematic and the PCB from it and cross-check that both match the design pin for pin. Routing was planned by hand in `gen/route.py`, then verified with KiCad's DRC.

```
gen/design.py     components, footprints, pin -> net map
gen/gen_sch.py    generates hardware/esp32-relay-board.kicad_sch
gen/gen_pcb.py    places footprints, outline, silkscreen
gen/route.py      tracks, ground pour, contact keep-out
gen/check_net.py  verifies the schematic netlist matches the design
```

## Author

**Olimi Archangel**, electrical and embedded engineer and founder of [IRUGA](https://github.com/OLIMIARC/iruga).
