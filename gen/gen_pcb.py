"""Build the placed (unrouted) PCB from design.py, then export Specctra DSN for Freerouting."""
import sys
import pcbnew
from design import COMPONENTS, FPLIB, POWER_NETS, CONTACT_NETS

MM = pcbnew.FromMM
OUT = sys.argv[1]
W, H = 100.0, 80.0

board = pcbnew.BOARD()
ds = board.GetDesignSettings()
ds.SetCopperLayerCount(2)

# Net classes: signals 0.4 mm, power/coil 1.0 mm, relay contacts 2.0 mm
ns = ds.m_NetSettings
default = ns.m_DefaultNetClass
default.SetTrackWidth(MM(0.4)); default.SetClearance(MM(0.3))
default.SetViaDiameter(MM(1.0)); default.SetViaDrill(MM(0.5))

nets = {}
def net(name):
    if name not in nets:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        nets[name] = n
    return nets[name]

for name in sorted({n for c in COMPONENTS for n in c[4].values() if n}):
    net(name)
# Placement: (x, y, rotation_deg) in mm
P = {
    "J1": (12.0, 9.0, 0), "J2": (37.4, 9.0, 0),           # ESP32 DevKitC sockets, 25.4 mm apart
    "J3": (11.0, 70.0, 0), "C1": (24.0, 70.0, 0),           # 5 V in + bulk cap
    "K1": (56.0, 17.0, 0), "K2": (56.0, 47.0, 0),          # relays
    "J4": (91.0, 12.0, 270), "J5": (91.0, 42.0, 270),      # relay output terminals
    "Q1": (47.5, 26.0, 90), "R1": (42.0, 32.0, 90), "D1": (52.0, 30.5, 0), "D3": (76.0, 29.5, 0), "R3": (71.62, 34.5, 180),
    "Q2": (47.5, 56.0, 90), "R2": (42.0, 62.0, 90), "D2": (52.0, 60.5, 0), "D4": (76.0, 59.5, 0), "R4": (71.62, 64.5, 180),
    "H1": (4.0, 4.0, 0), "H2": (96.0, 4.0, 0), "H3": (4.0, 76.0, 0), "H4": (96.0, 76.0, 0),
}

for ref, lib_id, value, fp, pin_nets in COMPONENTS:
    lib, name = fp.split(":")
    f = pcbnew.FootprintLoad(f"{FPLIB}/{lib}.pretty", name)
    f.SetReference(ref)
    f.SetValue(value)
    x, y, r = P[ref]
    f.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    f.SetOrientationDegrees(r)
    for pad in f.Pads():
        n = pin_nets.get(pad.GetNumber())
        if n:
            pad.SetNet(net(n))
    if ref.startswith("H") or ref in ("J4", "J5"):
        f.Reference().SetVisible(False)
    board.Add(f)

# Board outline with 3 mm corner radius
def seg(x1, y1, x2, y2):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I(MM(x1), MM(y1))); s.SetEnd(pcbnew.VECTOR2I(MM(x2), MM(y2)))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); board.Add(s)

def arc(cx, cy, sx, sy, ang):
    a = pcbnew.PCB_SHAPE(board)
    a.SetShape(pcbnew.SHAPE_T_ARC)
    a.SetCenter(pcbnew.VECTOR2I(MM(cx), MM(cy)))
    a.SetStart(pcbnew.VECTOR2I(MM(sx), MM(sy)))
    a.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
    a.SetLayer(pcbnew.Edge_Cuts); a.SetWidth(MM(0.1)); board.Add(a)

R = 3.0
seg(R, 0, W - R, 0); seg(W, R, W, H - R); seg(W - R, H, R, H); seg(0, H - R, 0, R)
arc(W - R, R, W - R, 0, 90); arc(W - R, H - R, W, H - R, 90)
arc(R, H - R, R, H, 90); arc(R, R, 0, R, 90)

def text(t, x, y, size=1.5, layer=pcbnew.F_SilkS, bold=False, angle=0):
    s = pcbnew.PCB_TEXT(board)
    s.SetText(t); s.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    s.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size))); s.SetTextThickness(MM(size * 0.15))
    s.SetBold(bold); s.SetLayer(layer); s.SetTextAngleDegrees(angle); board.Add(s)

text("IRUGA ESP32 2CH RELAY v1.0", 62.0, 74.0, 1.6, bold=True)
text("5V IN", 13.5, 76.5, 1.2)
text("+    -", 13.5, 66.0, 1.2)
text("NC", 98.6, 12, 1.0, angle=90)
text("COM", 98.6, 17, 1.0, angle=90)
text("NO", 98.6, 22, 1.0, angle=90)
text("NC", 98.6, 42, 1.0, angle=90)
text("COM", 98.6, 47, 1.0, angle=90)
text("NO", 98.6, 52, 1.0, angle=90)
text("RELAY 1", 80.0, 6.0, 1.2)
text("RELAY 2", 80.0, 37.0, 1.2)
text("ESP32 DevKitC v4", 24.7, 60.5, 1.2)
text("ANTENNA ^", 24.7, 5.0, 1.0)
text("Olimi Archangel / IRUGA", 62.0, 70.0, 1.2, layer=pcbnew.B_SilkS)

board.Save(OUT)
print("placed board saved", OUT)
