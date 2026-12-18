"""Design definition for the IRUGA ESP32 2-channel relay board.
Single source of truth: components, footprints, pin->net maps.
Used by gen_sch.py (schematic) and gen_pcb.py (layout)."""

SYMLIB = "/usr/share/kicad/symbols"
FPLIB = "/usr/share/kicad/footprints"

FP_SOCKET = "Connector_PinSocket_2.54mm:PinSocket_1x19_P2.54mm_Vertical"
FP_RELAY = "Relay_THT:Relay_SPDT_SANYOU_SRD_Series_Form_C"
FP_TO92 = "Package_TO_SOT_THT:TO-92_Inline_Wide"
FP_DIODE = "Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal"
FP_R = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal"
FP_LED = "LED_THT:LED_D5.0mm"
FP_TB2 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal"
FP_TB3 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3_1x03_P5.00mm_Horizontal"
FP_CAP = "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm"
FP_HOLE = "MountingHole:MountingHole_3.2mm_M3"

# ESP32 DevKitC v4 (38-pin) header pinouts, pin 1 at the antenna end
ESP_L = ["3V3", "EN", "GPIO36", "GPIO39", "GPIO34", "GPIO35", "GPIO32", "GPIO33", "GPIO25",
         "GPIO26", "GPIO27", "GPIO14", "GPIO12", "GND", "GPIO13", "GPIO9", "GPIO10", "GPIO11", "5V"]
ESP_R = ["GND", "GPIO23", "GPIO22", "TXD0", "RXD0", "GPIO21", "GND", "GPIO19", "GPIO18", "GPIO5",
         "GPIO17", "GPIO16", "GPIO4", "GPIO0", "GPIO2", "GPIO15", "GPIO8", "GPIO7", "GPIO6"]

left_nets = {14: "GND", 19: "+5V"}
right_nets = {1: "GND", 7: "GND", 8: "RLY1_DRV", 13: "RLY2_DRV"}  # GPIO19, GPIO4

# ref, lib_id, value, footprint, {pin: net}
COMPONENTS = [
    ("J1", "Connector_Generic:Conn_01x19", "ESP32_DevKitC_Left", FP_SOCKET,
     {str(i + 1): left_nets.get(i + 1) for i in range(19)}),
    ("J2", "Connector_Generic:Conn_01x19", "ESP32_DevKitC_Right", FP_SOCKET,
     {str(i + 1): right_nets.get(i + 1) for i in range(19)}),
    ("J3", "Connector:Screw_Terminal_01x02", "5V_IN", FP_TB2, {"1": "+5V", "2": "GND"}),
    ("C1", "Device:C_Polarized", "100uF 16V", FP_CAP, {"1": "+5V", "2": "GND"}),
]
for ch in (1, 2):
    q, r_b, d_fly, k, led, r_led, tb = (f"Q{ch}", f"R{ch}", f"D{ch}", f"K{ch}",
                                         f"D{ch + 2}", f"R{ch + 2}", f"J{ch + 3}")
    COMPONENTS += [
        (r_b, "Device:R", "470", FP_R, {"1": f"RLY{ch}_DRV", "2": f"Q{ch}_B"}),
        (q, "Transistor_BJT:2N3904", "2N3904", FP_TO92, {"1": "GND", "2": f"Q{ch}_B", "3": f"K{ch}_COIL"}),
        (d_fly, "Device:D", "1N4007", FP_DIODE, {"1": "+5V", "2": f"K{ch}_COIL"}),
        (k, "Relay:SANYOU_SRD_Form_C", "SRD-05VDC-SL-C", FP_RELAY,
         {"5": "+5V", "2": f"K{ch}_COIL", "1": f"K{ch}_COM", "3": f"K{ch}_NO", "4": f"K{ch}_NC"}),
        (led, "Device:LED", "LED_Red", FP_LED, {"2": "+5V", "1": f"LED{ch}_K"}),
        (r_led, "Device:R", "1k", FP_R, {"1": f"LED{ch}_K", "2": f"K{ch}_COIL"}),
        (tb, "Connector:Screw_Terminal_01x03", f"RELAY{ch}_OUT", FP_TB3,
         {"1": f"K{ch}_NC", "2": f"K{ch}_COM", "3": f"K{ch}_NO"}),
    ]
COMPONENTS += [(f"H{i}", "Mechanical:MountingHole", "M3", FP_HOLE, {}) for i in range(1, 5)]

POWER_NETS = {"+5V", "GND", "K1_COIL", "K2_COIL"}
CONTACT_NETS = {f"K{c}_{p}" for c in (1, 2) for p in ("COM", "NO", "NC")}
