"""Hand-planned routing for the relay board.
F.Cu: signals, +5V distribution, relay contacts. B.Cu: coil links under the +5V spine, GND pour.
Width: signal 0.4 mm, power/coil 1.0 mm, relay contacts 2.0 mm."""
import sys
import pcbnew

MM = pcbnew.FromMM
b = pcbnew.LoadBoard(sys.argv[1])
F, B = pcbnew.F_Cu, pcbnew.B_Cu
SIG, PWR, CON = 0.4, 1.0, 2.0


def track(net, pts, width, layer=F):
    n = b.FindNet(net)
    assert n, net
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(MM(x1), MM(y1)))
        t.SetEnd(pcbnew.VECTOR2I(MM(x2), MM(y2)))
        t.SetWidth(MM(width)); t.SetLayer(layer); t.SetNet(n)
        b.Add(t)


for ch, dy in ((1, 0.0), (2, 30.0)):
    y = lambda v: v + dy
    # Relay contacts -> terminal block (NC, COM, NO)
    track(f"K{ch}_NC", [(70.2, y(11.0)), (91.0, y(12.0))], CON)
    track(f"K{ch}_COM", [(56.0, y(17.0)), (91.0, y(17.0))], CON)
    track(f"K{ch}_NO", [(70.15, y(23.05)), (91.0, y(22.0))], CON)
    # +5V branches: relay coil top, indicator LED anode
    track("+5V", [(52.0, y(11.05)), (57.95, y(11.05))], PWR)
    track("+5V", [(52.0, y(27.0)), (78.54, y(27.0)), (78.54, y(29.5))], PWR)
    # Coil low side: transistor collector -> coil -> flyback diode (on B.Cu to cross the +5V spine/LED bus)
    track(f"K{ch}_COIL", [(47.5, y(20.92)), (57.95, y(23.05))], PWR, B)
    track(f"K{ch}_COIL", [(57.95, y(23.05)), (62.16, y(30.5))], PWR, B)
    track(f"K{ch}_COIL", [(62.16, y(30.5)), (64.0, y(34.5))], PWR)
    # LED cathode -> series resistor
    track(f"LED{ch}_K", [(76.0, y(29.5)), (71.62, y(34.5))], SIG)
    # Base resistor -> transistor base
    track(f"Q{ch}_B", [(42.0, y(24.38)), (44.0, y(23.46)), (47.5, y(23.46))], SIG)

# +5V spine and input feed
track("+5V", [(52.0, 11.05), (52.0, 67.0)], PWR)
track("+5V", [(52.0, 67.0), (24.0, 67.0), (11.0, 67.0)], PWR)
track("+5V", [(24.0, 70.0), (24.0, 67.0)], PWR)
track("+5V", [(11.0, 70.0), (11.0, 56.2), (12.0, 54.72)], PWR)

# GPIO drives from the right ESP32 header
track("RLY1_DRV", [(37.4, 26.78), (40.0, 26.78), (40.0, 32.0), (42.0, 32.0)], SIG)   # GPIO19
track("RLY2_DRV", [(37.4, 39.48), (40.0, 39.48), (40.0, 62.0), (42.0, 62.0)], SIG)   # GPIO4


def rect_poly(x1, y1, x2, y2):
    pts = pcbnew.VECTOR_VECTOR2I()
    for x, yy in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)):
        pts.append(pcbnew.VECTOR2I(MM(x), MM(yy)))
    return pts


# GND pour on the bottom layer
z = pcbnew.ZONE(b)
z.SetLayer(B)
z.SetNet(b.FindNet("GND"))
z.AddPolygon(rect_poly(0.5, 0.5, 99.5, 79.5))
z.SetLocalClearance(MM(0.5))
z.SetMinThickness(MM(0.25))
z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
z.SetThermalReliefGap(MM(0.5))
z.SetThermalReliefSpokeWidth(MM(0.6))
z.SetIsFilled(False)
b.Add(z)

# Keep the pour away from the relay-contact side of the board
k = pcbnew.ZONE(b)
k.SetIsRuleArea(True)
k.SetDoNotAllowCopperPour(True)
k.SetDoNotAllowTracks(False); k.SetDoNotAllowVias(False)
k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
ls = pcbnew.LSET(); ls.AddLayer(F); ls.AddLayer(B); k.SetLayerSet(ls)
k.AddPolygon(rect_poly(53.0, 5.0, 99.5, 56.5))
b.Add(k)

pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(sys.argv[2])
print("routed board saved", sys.argv[2])
