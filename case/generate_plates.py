"""Generate the switch plate and bottom plate boards from the main PCB.

Run with KiCad's bundled Python, from the repository root:

    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" case/generate_plates.py

Switch, encoder, reset switch and mounting-hole positions are read from
hardware/50keyboard.kicad_pcb, so the plates follow the main board when it
changes. Outputs:

    case/plate/50keyboard_plate.kicad_pcb    (FR4 1.2 mm)
    case/bottom/50keyboard_bottom.kicad_pcb  (FR4 1.6 mm)
"""

import math
import os
import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, "hardware", "50keyboard.kicad_pcb")
OUT_PLATE = os.path.join(ROOT, "case", "plate", "50keyboard_plate.kicad_pcb")
OUT_BOTTOM = os.path.join(ROOT, "case", "bottom", "50keyboard_bottom.kicad_pcb")
HOLE_LIB = os.path.join(os.environ.get("KICAD10_FOOTPRINT_DIR",
                        r"C:\Program Files\KiCad\10.0\share\kicad\footprints"),
                        "MountingHole.pretty")

# Board outline (same as the main PCB)
X0, Y0, X1, Y1, R_OUT = 50.0, 50.0, 303.65, 151.25, 1.0

# Plate cutouts
SWITCH_CUT = 14.0          # Choc V2 bottom housing 13.95 mm
CUT_R = 0.5                # inner corner radius left by the router
ENCODER_CUT_W = 17.0       # EC12E terminals sit 7.5 mm from the shaft
ENCODER_CUT_H = 16.0       # EC12E mounting tabs 11.2 mm apart (2.5 mm pads)
ENCODER_SHAFT = (7.5, 2.5) # shaft offset from the encoder footprint origin
RESET_CUT = 10.0           # 6 mm tact switch, pressed through the plate
PROMICRO_SLOT_W = 19.0     # Pro Micro 18.00 mm wide
PROMICRO_SLOT_D = 35.9     # Pro Micro 34.90 mm long, open to the top edge

F = pcbnew.FromMM
M = pcbnew.ToMM


def read_main():
    b = pcbnew.LoadBoard(MAIN)
    switches, holes = [], []
    encoder = reset = promicro_x = None
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        x, y = M(fp.GetPosition()[0]), M(fp.GetPosition()[1])
        if ref.startswith("SW") and fp.GetFPIDAsString().endswith("SW_Kailh_Choc_V2_Hotswap_1u"):
            switches.append((x, y))
        elif ref == "SW61":
            encoder = (x + ENCODER_SHAFT[0], y + ENCODER_SHAFT[1])
        elif ref == "SW62":
            reset = (x + 3.25, y + 2.25)  # SW_PUSH_6mm body center from pin 1
        elif ref == "U1":
            promicro_x = x
        elif ref.startswith("H"):
            holes.append((ref, x, y))
    return switches, encoder, reset, promicro_x, holes


def seg(b, a, c):
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I(F(a[0]), F(a[1])))
    s.SetEnd(pcbnew.VECTOR2I(F(c[0]), F(c[1])))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(F(0.05))
    b.Add(s)


def arc(b, start, center, end):
    """Quarter arc from start to end around center."""
    a0 = math.atan2(start[1] - center[1], start[0] - center[0])
    a1 = math.atan2(end[1] - center[1], end[0] - center[0])
    d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    r = math.hypot(start[0] - center[0], start[1] - center[1])
    mid = (center[0] + r * math.cos(a0 + d / 2), center[1] + r * math.sin(a0 + d / 2))
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetArcGeometry(pcbnew.VECTOR2I(F(start[0]), F(start[1])),
                     pcbnew.VECTOR2I(F(mid[0]), F(mid[1])),
                     pcbnew.VECTOR2I(F(end[0]), F(end[1])))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(F(0.05))
    b.Add(s)


def rounded_rect(b, cx, cy, w, h, r):
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    seg(b, (x0 + r, y0), (x1 - r, y0))
    arc(b, (x1 - r, y0), (x1 - r, y0 + r), (x1, y0 + r))
    seg(b, (x1, y0 + r), (x1, y1 - r))
    arc(b, (x1, y1 - r), (x1 - r, y1 - r), (x1 - r, y1))
    seg(b, (x1 - r, y1), (x0 + r, y1))
    arc(b, (x0 + r, y1), (x0 + r, y1 - r), (x0, y1 - r))
    seg(b, (x0, y1 - r), (x0, y0 + r))
    arc(b, (x0, y0 + r), (x0 + r, y0 + r), (x0 + r, y0))


def outline(b, slot_x=None):
    """Board outline; with slot_x, an open slot for the Pro Micro in the top edge."""
    r = R_OUT
    if slot_x is None:
        seg(b, (X0 + r, Y0), (X1 - r, Y0))
    else:
        sx0, sx1 = slot_x - PROMICRO_SLOT_W / 2, slot_x + PROMICRO_SLOT_W / 2
        sy = Y0 + PROMICRO_SLOT_D
        seg(b, (X0 + r, Y0), (sx0, Y0))
        seg(b, (sx0, Y0), (sx0, sy - CUT_R))
        arc(b, (sx0, sy - CUT_R), (sx0 + CUT_R, sy - CUT_R), (sx0 + CUT_R, sy))
        seg(b, (sx0 + CUT_R, sy), (sx1 - CUT_R, sy))
        arc(b, (sx1 - CUT_R, sy), (sx1 - CUT_R, sy - CUT_R), (sx1, sy - CUT_R))
        seg(b, (sx1, sy - CUT_R), (sx1, Y0))
        seg(b, (sx1, Y0), (X1 - r, Y0))
    arc(b, (X1 - r, Y0), (X1 - r, Y0 + r), (X1, Y0 + r))
    seg(b, (X1, Y0 + r), (X1, Y1 - r))
    arc(b, (X1, Y1 - r), (X1 - r, Y1 - r), (X1 - r, Y1))
    seg(b, (X1 - r, Y1), (X0 + r, Y1))
    arc(b, (X0 + r, Y1), (X0 + r, Y1 - r), (X0, Y1 - r))
    seg(b, (X0, Y1 - r), (X0, Y0 + r))
    arc(b, (X0, Y0 + r), (X0 + r, Y0 + r), (X0 + r, Y0))


def add_holes(b, holes):
    for ref, x, y in holes:
        fp = pcbnew.FootprintLoad(HOLE_LIB, "MountingHole_2.2mm_M2")
        fp.SetPosition(pcbnew.VECTOR2I(F(x), F(y)))
        fp.SetReference(ref)
        fp.Reference().SetLayer(pcbnew.F_Fab)  # keep designators off the silkscreen
        b.Add(fp)


def order_number_marker(b, x, y, layer, mirrored):
    """Text where JLCPCB prints its order number instead of a visible spot."""
    t = pcbnew.PCB_TEXT(b)
    t.SetText("JLCJLCJLCJLC")
    t.SetLayer(layer)
    t.SetMirrored(mirrored)
    t.SetTextSize(pcbnew.VECTOR2I(F(1.0), F(1.0)))
    t.SetTextThickness(F(0.15))
    t.SetPosition(pcbnew.VECTOR2I(F(x), F(y)))
    b.Add(t)


def new_board(thickness):
    b = pcbnew.BOARD()
    b.GetDesignSettings().SetBoardThickness(F(thickness))
    return b


def main():
    switches, encoder, reset, promicro_x, holes = read_main()
    assert len(switches) == 60 and encoder and reset and promicro_x and len(holes) == 12

    plate = new_board(1.2)
    outline(plate, slot_x=promicro_x)
    for x, y in switches:
        rounded_rect(plate, x, y, SWITCH_CUT, SWITCH_CUT, CUT_R)
    rounded_rect(plate, encoder[0], encoder[1], ENCODER_CUT_W, ENCODER_CUT_H, CUT_R)
    rounded_rect(plate, reset[0], reset[1], RESET_CUT, RESET_CUT, CUT_R)
    add_holes(plate, holes)
    # hidden side of the plate (faces the PCB), between the Pro Micro slot and H6
    order_number_marker(plate, promicro_x, Y0 + PROMICRO_SLOT_D + 3.6, pcbnew.B_SilkS, True)
    os.makedirs(os.path.dirname(OUT_PLATE), exist_ok=True)
    pcbnew.SaveBoard(OUT_PLATE, plate)

    bottom = new_board(1.6)
    outline(bottom)
    add_holes(bottom, holes)
    # top side of the bottom plate faces the PCB and is hidden after assembly
    order_number_marker(bottom, (X0 + X1) / 2, (Y0 + Y1) / 2, pcbnew.F_SilkS, False)
    os.makedirs(os.path.dirname(OUT_BOTTOM), exist_ok=True)
    pcbnew.SaveBoard(OUT_BOTTOM, bottom)

    print(f"plate: {len(switches)} switch cutouts, encoder at {encoder}, "
          f"reset at {reset}, Pro Micro slot at x={promicro_x}, {len(holes)} holes")
    print("bottom:", len(holes), "holes")


if __name__ == "__main__":
    main()
