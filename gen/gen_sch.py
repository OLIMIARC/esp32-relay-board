"""Generate the KiCad 7 schematic from design.py.
Every connected pin gets a short wire stub and a net label; unused pins get a no-connect."""
import re, uuid, sys
from design import COMPONENTS, SYMLIB, ESP_L, ESP_R

U = lambda: str(uuid.uuid4())
ROOT = U()
PROJECT = "esp32-relay-board"


def extract_symbol(lib, name):
    s = open(f"{SYMLIB}/{lib}.kicad_sym").read()
    i = s.index(f'\n  (symbol "{name}"') + 1
    depth = 0
    for j in range(i, len(s)):
        if s[j] == "(":
            depth += 1
        elif s[j] == ")":
            depth -= 1
            if depth == 0:
                return s[i:j + 1]
    raise ValueError(name)


def pins_of(block):
    out = {}
    for m in re.finditer(r'\(pin \w+ \w+ \(at ([-\d.]+) ([-\d.]+) (\d+)\)[\s\S]*?\(number "([^"]*)"', block):
        x, y, a, num = float(m.group(1)), float(m.group(2)), int(m.group(3)), m.group(4)
        out.setdefault(num, (x, y, a))
    return out


lib_cache = {}
for _, lib_id, *_ in COMPONENTS:
    if lib_id not in lib_cache:
        lib, name = lib_id.split(":")
        blk = extract_symbol(lib, name)
        lib_cache[lib_id] = (blk.replace(f'(symbol "{name}"', f'(symbol "{lib_id}"', 1), pins_of(blk))

# Placement (schematic mm, on 2.54 grid)
G = 2.54
place = {
    "J1": (30 * G, 30 * G), "J2": (30 * G, 52 * G),
    "J3": (20 * G, 72 * G), "C1": (32 * G, 72 * G),
    "H1": (20 * G, 84 * G), "H2": (26 * G, 84 * G), "H3": (32 * G, 84 * G), "H4": (38 * G, 84 * G),
}
for ch, y0 in ((1, 26 * G), (2, 56 * G)):
    place.update({
        f"R{ch}": (62 * G, y0 + 6 * G), f"Q{ch}": (74 * G, y0 + 6 * G),
        f"D{ch}": (88 * G, y0 - 4 * G), f"K{ch}": (102 * G, y0 + 2 * G),
        f"D{ch + 2}": (74 * G, y0 - 8 * G), f"R{ch + 2}": (84 * G, y0 - 8 * G),
        f"J{ch + 3}": (128 * G, y0 + 2 * G),
    })
rot = {"D1": 90, "D2": 90, "D3": 0, "D4": 0, "R3": 90, "R4": 90}

STUB = G


def xform(px, py, r):
    # symbol coords (y up) -> schematic offset (y down), then rotate CCW by r
    x, y = px, -py
    if r == 90:
        x, y = y, -x
    elif r == 180:
        x, y = -x, -y
    elif r == 270:
        x, y = -y, x
    return x, y


def outward(angle, r):
    # pin angle points from connection point toward body; stub goes the other way
    d = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[angle]
    return xform(d[0], -d[1], r)


out = []
w = out.append
w(f'(kicad_sch (version 20230121) (generator eeschema)\n  (uuid {ROOT})\n  (paper "A3")\n')
w('  (title_block (title "ESP32 2-Channel Relay Board") (date "2026-12-18") (rev "1.0") '
  '(company "IRUGA") (comment 1 "Designer: Olimi Archangel") '
  '(comment 2 "Carrier for ESP32 DevKitC v4 (38-pin), 5 V supply, NPN low-side relay drivers"))\n')
w("  (lib_symbols\n")
for blk, _ in lib_cache.values():
    w("    " + blk.replace("\n  ", "\n    ") + "\n")
w("  )\n")

for ref, lib_id, value, fp, nets in COMPONENTS:
    sx, sy = place[ref]
    r = rot.get(ref, 0)
    _, pins = lib_cache[lib_id]
    show_ref = not ref.startswith("H") or True
    w(f'  (symbol (lib_id "{lib_id}") (at {sx:.2f} {sy:.2f} {r}) (unit 1) (in_bom yes) (on_board yes) (dnp no)\n'
      f'    (uuid {U()})\n'
      f'    (property "Reference" "{ref}" (at {sx + 3.81:.2f} {sy - 3.81:.2f} 0) (effects (font (size 1.27 1.27)) (justify left)))\n'
      f'    (property "Value" "{value}" (at {sx + 3.81:.2f} {sy + 3.81 if not lib_id.endswith("Conn_01x19") else sy + 27.94:.2f} 0) (effects (font (size 1.27 1.27)) (justify left)))\n'
      f'    (property "Footprint" "{fp}" (at {sx:.2f} {sy:.2f} 0) (effects (font (size 1.27 1.27)) hide))\n'
      f'    (property "Datasheet" "~" (at {sx:.2f} {sy:.2f} 0) (effects (font (size 1.27 1.27)) hide))\n')
    for num in pins:
        w(f'    (pin "{num}" (uuid {U()}))\n')
    w(f'    (instances (project "{PROJECT}" (path "/{ROOT}" (reference "{ref}") (unit 1))))\n  )\n')

    for num, (px, py, a) in pins.items():
        ox, oy = xform(px, py, r)
        x0, y0 = sx + ox, sy + oy
        net = nets.get(num)
        if net is None:
            if nets:  # connector with unused pins -> no-connect
                w(f"  (no_connect (at {x0:.2f} {y0:.2f}) (uuid {U()}))\n")
            continue
        dx, dy = outward(a, r)
        x1, y1 = x0 + dx * STUB, y0 + dy * STUB
        w(f"  (wire (pts (xy {x0:.2f} {y0:.2f}) (xy {x1:.2f} {y1:.2f})) (stroke (width 0) (type default)) (uuid {U()}))\n")
        if dx < 0:
            ang, just = 180, "right"
        elif dx > 0:
            ang, just = 0, "left"
        elif dy < 0:
            ang, just = 90, "left"
        else:
            ang, just = 270, "right"
        w(f'  (label "{net}" (at {x1:.2f} {y1:.2f} {ang}) (fields_autoplaced) '
          f'(effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid {U()}))\n')

# ESP32 pin-function annotations next to the header symbols
for ref, names in (("J1", ESP_L), ("J2", ESP_R)):
    sx, sy = place[ref]
    for i, n in enumerate(names):
        w(f'  (text "{n}" (at {sx + 2.54:.2f} {sy - 22.86 + i * 2.54 + 0.6:.2f} 0) '
          f'(effects (font (size 1 1)) (justify left bottom)) (uuid {U()}))\n')

notes = [
    "Relay driver: ESP32 GPIO (3.3 V) -> 470R -> 2N3904 low-side switch: ~5.5 mA base, 72 mA coil, forced beta ~13 (hard saturation).",
    "1N4007 flyback diode across each coil clamps the turn-off spike.",
    "Red LED + 1k across each coil shows relay state.",
    "GPIO19 -> Relay 1, GPIO4 -> Relay 2 (no strapping function: relays stay off during boot).",
]
for i, t in enumerate(notes):
    w(f'  (text "{t}" (at {55 * G:.2f} {84 * G + i * 4:.2f} 0) (effects (font (size 1.5 1.5)) (justify left bottom)) (uuid {U()}))\n')

w('  (sheet_instances (path "/" (page "1")))\n)\n')
open(sys.argv[1], "w").write("".join(out))
print("schematic written")
