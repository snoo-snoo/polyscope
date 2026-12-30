#!/usr/bin/env python3
"""
Hex7-203 (Plan 2: 7x D203F1600 + 21x NEMA 17 + 30x30 Alu Frame)
AND OnStepX Alt-Az GoTo Drive Blocks (Plan 1 & Plan 2)
Precision Parametric Build123d CAD & Snapmaker U1 4-Color Print-Plate Generator.

Fixes all engineering defects from the initial OpenSCAD drafts:
1. outer_wedge_203: Solid tapered wedge pedestal flat on Z = 0.00 mm (ZERO floating gap!)
   rising cleanly to the 3.99 deg / +16.2 mm tilted NEMA 17 motor plane with hollow underside.
2. Integrated M6 anti-rotation guide towers on center_plate_203 & outer_wedge_203.
3. mirror_cell_203_full (OD 216.2 mm) prints in ONE PIECE on the 270x270 mm Snapmaker U1!
   PLUS mirror_cell_203_third with REAL stepped M4 bolted splice lugs for 220x220 beds.
4. Modular 6-segment interlocking Focus Spider 203 (assembled OD 460 mm -> fits on U1!)
   with exact 3.15 deg split pinch-clamps for 20 mm carbon tubes & 2" central camera hub.
5. GoTo Plan 1 (2-stage GT2): Full 15.5 mm boss for twin stacked 608ZZ bearings + gussets.
6. GoTo Plan 2 (PG5): True triangular structural gussets (fixed from vertical blocks!).
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from build123d import (
    Axis,
    BuildLine,
    BuildPart,
    BuildSketch,
    Circle,
    Color,
    Compound,
    FontStyle,
    Line,
    Locations,
    Mode,
    Plane,
    Polygon,
    Pos,
    Rectangle,
    RectangleRounded,
    RegularPolygon,
    Rot,
    Shape,
    Solid,
    Sphere,
    Text,
    export_step,
    extrude,
    make_face,
    revolve,
)

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from u1_multiplate_3mf import (
    JWST_TOOLHEAD_COLORS,
    JWST_TOOLHEAD_MATERIALS,
    U1ObjectOnPlate,
    U1PartMesh,
    U1PlateSpec,
    export_u1_multiplate_3mf,
    shape_to_watertight_trimesh,
)

# ==============================================================================
# 1. Constants (Plan 2: Hex7-203 & GoTo OnStepX)
# ==============================================================================
M203_DIA = 203.0
M203_CLR = 1.2
M203_WALL = 6.0
M203_CELL_ID = M203_DIA + M203_CLR             # 204.2 mm
M203_CELL_OD = M203_CELL_ID + 2.0 * M203_WALL  # 216.2 mm
M203_RING_R = 222.0
M203_TILT_DEG = 3.99
M203_Z_OFF = 16.20
M203_FOCAL = 1600.0
M203_MOUNT_R = 72.0
M203_PLATE_R = 102.0
M203_PLATE_H = 12.0

NEMA_BOLT = 31.0
NEMA_PILOT = 22.6
PG5_PILOT = 28.4
BEARING_608_D = 22.25
M3_H = 3.4
M4_H = 4.4
M5_H = 5.4
M6_H = 6.5
M8_H = 8.4
M6_NUT_CIRC_D = 11.85

TRUSS20_ID = 20.4
SPIDER203_R_OUT = 230.0
SPIDER203_R_IN = 212.0
SPIDER203_TRUSS_R = 221.0
TRUSS203_BOT_R = 310.0
TRUSS203_ANGLE_DEG = math.degrees(math.atan2(TRUSS203_BOT_R - SPIDER203_TRUSS_R, M203_FOCAL))  # 3.148 deg

INLAY_D = 0.60

RGB_T1_BLACK = (0.11, 0.12, 0.14)
RGB_T2_GOLD = (0.83, 0.63, 0.09)
RGB_T3_SILVER = (0.66, 0.69, 0.73)
RGB_T4_ORANGE = (0.91, 0.36, 0.02)
RGB_MIRROR_GLASS = (0.76, 0.85, 0.94)


def _col(shape: Shape, label: str, rgb: tuple[float, float, float]) -> Shape:
    shape.label = label
    shape.color = Color(*rgb)
    return shape


def _arrow(cx: float, cy: float, z_top: float, depth: float, length: float = 13.0, width: float = 7.0, angle_deg: float = 0.0) -> Solid:
    hw, sw, hl = width / 2.0, width * 0.28, length / 2.0
    pts = [(-hl, -sw), (hl * 0.15, -sw), (hl * 0.15, -hw), (hl, 0.0), (hl * 0.15, hw), (hl * 0.15, sw), (-hl, sw)]
    with BuildPart() as bp:
        with BuildSketch(Plane.XY.offset(z_top - depth)):
            Polygon(*pts, align=None)
        extrude(amount=depth)
    return Pos(cx, cy, 0.0) * Rot(0, 0, angle_deg) * bp.part


def _make_m6_guide_towers(z_deck: float, height: float = 18.0) -> Solid:
    """3x slotted anti-rotation towers for M6 actuator nuts (5.0 mm wing in 5.6 mm channel)."""
    solids: list[Solid] = []
    for a in (0.0, 120.0, 240.0):
        for side_y in (-4.4, 4.4):
            with BuildPart() as rbp:
                with BuildSketch(Plane.XY.offset(z_deck)):
                    with Locations((M203_MOUNT_R + 13.5, side_y)):
                        RectangleRounded(9.0, 3.2, 0.7)
                extrude(amount=height)
            solids.append(Rot(0, 0, a) * rbp.part)
        with BuildPart() as bbp:
            with BuildSketch(Plane.XY.offset(z_deck)):
                with Locations((M203_MOUNT_R + 18.2, 0.0)):
                    RectangleRounded(2.8, 12.0, 0.7)
            extrude(amount=height)
        solids.append(Rot(0, 0, a) * bbp.part)
    res = solids[0]
    for s in solids[1:]:
        res = res + s
    return res


def _nema17_deck_holes(z0: float, depth: float) -> Solid:
    with BuildPart() as cp:
        with BuildSketch(Plane.XY.offset(z0)):
            Circle(26.0)
            for a in (0.0, 120.0, 240.0):
                rad = math.radians(a)
                ca, sa = math.cos(rad), math.sin(rad)
                cx, cy = M203_MOUNT_R * ca, M203_MOUNT_R * sa
                with Locations((cx, cy)):
                    Circle(NEMA_PILOT / 2.0)
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        bx = cx + sx * (NEMA_BOLT / 2.0) * ca - sy * (NEMA_BOLT / 2.0) * sa
                        by = cy + sx * (NEMA_BOLT / 2.0) * sa + sy * (NEMA_BOLT / 2.0) * ca
                        with Locations((bx, by)):
                            Circle(M3_H / 2.0)
            for a in (60.0, 180.0, 300.0):
                rad = math.radians(a)
                with Locations((90.0 * math.cos(rad), 90.0 * math.sin(rad))):
                    Circle(M4_H / 2.0)
        extrude(amount=depth)
    return cp.part


# ==============================================================================
# 2. Plan 2 Parts: Center Plate 203 & Outer Wedge 203 (3.99 deg solid pedestal!)
# ==============================================================================
def build_center_plate_203() -> dict[str, Shape]:
    with BuildPart() as bp:
        with BuildSketch():
            RegularPolygon(radius=M203_PLATE_R, side_count=6, rotation=0.0)
        extrude(amount=M203_PLATE_H)
    body = bp.part + _make_m6_guide_towers(M203_PLATE_H, 18.0)
    body = body - _nema17_deck_holes(-2.0, M203_PLATE_H + 6.0)

    # 4x M6 Alu-extrusion mounting holes (100x100 grid -> +/- 50 mm)
    with BuildPart() as m6cut:
        with BuildSketch(Plane.XY.offset(-2.0)):
            for sx in (-48.0, 48.0):
                for sy in (-48.0, 48.0):
                    with Locations((sx, sy)):
                        Circle(M6_H / 2.0)
        extrude(amount=M203_PLATE_H + 6.0)
    body = body - m6cut.part

    # Multicolor top inlays
    with BuildPart() as gbp:
        with BuildSketch(Plane.XY.offset(M203_PLATE_H - INLAY_D)):
            RegularPolygon(radius=M203_PLATE_R - 2.5, side_count=6, rotation=0.0)
            RegularPolygon(radius=M203_PLATE_R - 5.2, side_count=6, rotation=0.0, mode=Mode.SUBTRACT)
            with Locations((0.0, -35.0)):
                Text("HEX7-203", font_size=8.0, font="Liberation Sans", font_style=FontStyle.BOLD)
            with Locations((0.0, 35.0)):
                Text("NEMA17 #0", font_size=7.0, font="Liberation Sans", font_style=FontStyle.BOLD)
        extrude(amount=INLAY_D)
    gold = gbp.part & body

    with BuildPart() as sbp:
        with BuildSketch(Plane.XY.offset(M203_PLATE_H - INLAY_D)):
            for a in (0.0, 120.0, 240.0):
                rad = math.radians(a)
                with Locations((M203_MOUNT_R * math.cos(rad), M203_MOUNT_R * math.sin(rad))):
                    Circle(14.5)
                    Circle(11.6, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    silver = sbp.part & body

    orange = _arrow(36.0, 0.0, M203_PLATE_H, INLAY_D, 13.0, 7.0, 0.0) & body
    silver = silver - orange
    gold = gold - silver - orange
    body = body - gold - silver - orange

    return {
        "T1": _col(body, "CenterPlate203_T1_Black", RGB_T1_BLACK),
        "T2": _col(gold, "CenterPlate203_T2_Gold", RGB_T2_GOLD),
        "T3": _col(silver, "CenterPlate203_T3_Silver", RGB_T3_SILVER),
        "T4": _col(orange, "CenterPlate203_T4_Orange", RGB_T4_ORANGE),
    }


def build_outer_wedge_203() -> dict[str, Shape]:
    """Solid tapered 3.99 deg wedge sitting 100% flat on Z=0.00 mm (fixes floating gap!)."""
    tilt_tf = Pos(0.0, 0.0, M203_Z_OFF) * Rot(0.0, -M203_TILT_DEG, 0.0)
    with BuildPart() as wloc:
        with BuildSketch(Plane.XY.offset(-36.0)):
            RegularPolygon(radius=M203_PLATE_R, side_count=6, rotation=0.0)
        extrude(amount=M203_PLATE_H + 36.0)
    wedge = tilt_tf * wloc.part

    # Hollow underside cavity (leaves 12 mm perimeter wall sitting flat on Z=0 + 12 mm deck)
    with BuildPart() as uloc:
        with BuildSketch(Plane.XY.offset(-38.0)):
            RegularPolygon(radius=M203_PLATE_R - 11.5, side_count=6, rotation=0.0)
        extrude(amount=38.0)
    wedge = wedge - (tilt_tf * uloc.part)

    body = wedge + (tilt_tf * _make_m6_guide_towers(M203_PLATE_H, 18.0))
    body = body - (tilt_tf * _nema17_deck_holes(-36.0, M203_PLATE_H + 42.0))

    # 4x M6 vertical mounting bosses on the inner perimeter skirt for 30x30 Alu-frame
    with BuildPart() as m6boss:
        with BuildSketch(Plane.XY.offset(0.0)):
            for sx in (-55.0, 55.0):
                for sy in (-55.0, 55.0):
                    with Locations((sx, sy)):
                        Circle(8.5)
        extrude(amount=14.0)
    body = body + m6boss.part
    with BuildPart() as m6cut:
        with BuildSketch(Plane.XY.offset(-2.0)):
            for sx in (-55.0, 55.0):
                for sy in (-55.0, 55.0):
                    with Locations((sx, sy)):
                        Circle(M6_H / 2.0)
        extrude(amount=45.0)
    body = body - m6cut.part

    # Trim strictly flat at Z = 0.00 mm
    with BuildPart() as ftrim:
        with BuildSketch(Plane.XY.offset(-50.0)):
            Rectangle(260.0, 260.0)
        extrude(amount=50.0)
    body = body - ftrim.part

    # Multicolor inlays on tilted deck
    with BuildPart() as gloc:
        with BuildSketch(Plane.XY.offset(M203_PLATE_H - INLAY_D)):
            RegularPolygon(radius=M203_PLATE_R - 2.5, side_count=6, rotation=0.0)
            RegularPolygon(radius=M203_PLATE_R - 5.2, side_count=6, rotation=0.0, mode=Mode.SUBTRACT)
            with Locations((0.0, -35.0)):
                Text("3.99°", font_size=8.5, font="Liberation Sans", font_style=FontStyle.BOLD)
        extrude(amount=INLAY_D)
    gold = (tilt_tf * gloc.part) & body

    with BuildPart() as sloc:
        with BuildSketch(Plane.XY.offset(M203_PLATE_H - INLAY_D)):
            for a in (0.0, 120.0, 240.0):
                rad = math.radians(a)
                with Locations((M203_MOUNT_R * math.cos(rad), M203_MOUNT_R * math.sin(rad))):
                    Circle(14.5)
                    Circle(11.6, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    silver = (tilt_tf * sloc.part) & body

    orange = (tilt_tf * _arrow(-36.0, 0.0, M203_PLATE_H, INLAY_D, 13.0, 7.0, 180.0)) & body
    silver = silver - orange
    gold = gold - silver - orange
    body = body - gold - silver - orange

    return {
        "T1": _col(body, "OuterWedge203_T1_Black", RGB_T1_BLACK),
        "T2": _col(gold, "OuterWedge203_T2_Gold", RGB_T2_GOLD),
        "T3": _col(silver, "OuterWedge203_T3_Silver", RGB_T3_SILVER),
        "T4": _col(orange, "OuterWedge203_T4_Orange", RGB_T4_ORANGE),
    }


# ==============================================================================
# 3. Plan 2 Mirror Cell 203 (Full 1-Piece for U1 + Bolted 120° Third for 220x220!)
# ==============================================================================
def build_mirror_cell_203(seg_label: str = "203") -> dict[str, Shape]:
    cell_h = 16.0
    floor_h = 8.0
    hex_rim_r = M203_CELL_OD / 2.0 + 7.0  # ~115 mm circumradius -> ~230 mm flat-to-point (fits 270x270 U1!)

    with BuildPart() as bp:
        with BuildSketch():
            Circle(M203_CELL_OD / 2.0)
        extrude(amount=floor_h)
        with BuildSketch(Plane.XY.offset(floor_h - 1.5)):
            RegularPolygon(radius=hex_rim_r, side_count=6, rotation=30.0)
        extrude(amount=cell_h - (floor_h - 1.5))
        with BuildSketch():
            for a in (60.0, 180.0, 300.0):
                rad = math.radians(a)
                with Locations(((M203_CELL_OD / 2.0 + 6.5) * math.cos(rad), (M203_CELL_OD / 2.0 + 6.5) * math.sin(rad))):
                    Circle(7.0)
        extrude(amount=floor_h)
    body = bp.part

    with BuildPart() as cuts:
        with BuildSketch(Plane.XY.offset(floor_h)):
            Circle(M203_CELL_ID / 2.0)
        extrude(amount=cell_h + 6.0)
        with BuildSketch(Plane.XY.offset(-1.0)):
            Circle(40.0)
            for a in (60.0, 180.0, 300.0):
                rad = math.radians(a)
                with Locations((68.0 * math.cos(rad), 68.0 * math.sin(rad))):
                    Circle(9.0)
                with Locations(((M203_CELL_OD / 2.0 + 6.5) * math.cos(rad), (M203_CELL_OD / 2.0 + 6.5) * math.sin(rad))):
                    Circle(M4_H / 2.0)
        extrude(amount=floor_h + 4.0)
    body = body - cuts.part

    # Maxwell 3-point seats on R = 72 mm
    with BuildPart() as cone_c:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Line((0.0, -0.2), (6.0, -0.2))
                Line((6.0, -0.2), (1.0, 5.0))
                Line((1.0, 5.0), (0.0, 5.0))
                Line((0.0, 5.0), (0.0, -0.2))
            make_face()
        revolve(axis=Axis.Z)
    body = body - (Pos(M203_MOUNT_R, 0.0, 0.0) * cone_c.part)

    with BuildPart() as vg_c:
        with BuildSketch(Plane.YZ):
            with BuildLine():
                Line((-5.2, -0.2), (5.2, -0.2))
                Line((5.2, -0.2), (0.8, 4.6))
                Line((0.8, 4.6), (-0.8, 4.6))
                Line((-0.8, 4.6), (-5.2, -0.2))
            make_face()
        extrude(amount=6.5, both=True)
    body = body - (Rot(0, 0, 120.0) * Pos(M203_MOUNT_R, 0.0, 0.0) * vg_c.part)

    with BuildPart() as fl_c:
        with BuildSketch(Plane.XY.offset(-0.2)):
            Circle(9.2)  # M6 DIN 9021 18 mm steel washer
        extrude(amount=2.2)
    body = body - (Rot(0, 0, 240.0) * Pos(M203_MOUNT_R, 0.0, 0.0) * fl_c.part)

    # Multicolor JWST gold hex rim + floor markings
    with BuildPart() as gbp:
        with BuildSketch(Plane.XY.offset(cell_h - INLAY_D)):
            RegularPolygon(radius=hex_rim_r - 1.0, side_count=6, rotation=30.0)
            Circle(M203_CELL_ID / 2.0 + 2.0, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
        with BuildSketch(Plane.XY.offset(floor_h - INLAY_D)):
            with Locations((0.0, -76.0)):
                Text(f"D{seg_label}", font_size=9.0, font="Liberation Sans", font_style=FontStyle.BOLD)
        extrude(amount=INLAY_D)
    gold = gbp.part & body

    with BuildPart() as sbp:
        with BuildSketch(Plane.XY.offset(floor_h - INLAY_D)):
            for a in (60.0, 180.0, 300.0):
                rad = math.radians(a)
                with Locations((68.0 * math.cos(rad), 68.0 * math.sin(rad))):
                    Circle(12.5)
                    Circle(9.5, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    silver = sbp.part & body

    orange = _arrow(-78.0, 0.0, floor_h, INLAY_D, 12.0, 6.5, 180.0) & body
    silver = silver - orange
    gold = gold - silver - orange
    body = body - gold - silver - orange

    return {
        "T1": _col(body, "MirrorCell203_T1_Black", RGB_T1_BLACK),
        "T2": _col(gold, "MirrorCell203_T2_Gold", RGB_T2_GOLD),
        "T3": _col(silver, "MirrorCell203_T3_Silver", RGB_T3_SILVER),
        "T4": _col(orange, "MirrorCell203_T4_Orange", RGB_T4_ORANGE),
    }


def build_mirror_cell_203_third() -> dict[str, Shape]:
    """120-deg bolted segment for smaller 220x220 printers with REAL stepped M4 splice lugs!"""
    full = build_mirror_cell_203("203-1/3")

    def _sector(a0: float, a1: float, z0: float, h: float, r_max: float = 150.0) -> Solid:
        pts = [(0.0, 0.0)]
        for i in range(17):
            a = math.radians(a0 + (a1 - a0) * i / 16.0)
            pts.append((r_max * math.cos(a), r_max * math.sin(a)))
        with BuildPart() as bp:
            with BuildSketch(Plane.XY.offset(z0)):
                Polygon(*pts, align=None)
            extrude(amount=h)
        return bp.part

    # Base 120-deg slice (-56..+56) + stepped lap overlap ears (+56..+63.8 lower Z=0..4, -63.8..-56 upper Z=4..8)
    main_mask = _sector(-56.0, 56.0, -1.0, 20.0)
    lap_pos_mask = _sector(55.8, 63.8, -1.0, 5.0)
    lap_neg_mask = _sector(-63.8, -55.8, 4.0, 15.0)
    splice_mask = main_mask + lap_pos_mask + lap_neg_mask

    # Cut M4 splice bolt holes at +/- 60.0 deg on R = 56 mm & R = 90 mm
    with BuildPart() as bolt_cut:
        with BuildSketch(Plane.XY.offset(-2.0)):
            for sa in (-60.0, 60.0):
                rad = math.radians(sa)
                for r in (56.0, 90.0):
                    with Locations((r * math.cos(rad), r * math.sin(rad))):
                        Circle(M4_H / 2.0)
        extrude(amount=22.0)

    out = {}
    for k, shp in full.items():
        inter = shp & splice_mask
        if getattr(inter, "volume", 0.0) > 0.1:
            sliced = inter - bolt_cut.part
            if getattr(sliced, "volume", 0.0) > 0.1:
                out[k] = _col(sliced, f"MirrorCell203Third_{k}", shp.color)
    return out


# ==============================================================================
# 4. Plan 2 M6 Actuator Nut (T3 Silver + T4 Orange Ø 10 mm Maxwell Dome)
# ==============================================================================
def build_actuator_nut_m6() -> dict[str, Shape]:
    with BuildPart() as body_bp:
        with BuildSketch():
            Circle(8.0)
            with Locations((8.0, 0.0)):
                RectangleRounded(16.0, 5.0, 0.8)
        extrude(amount=14.0)
    nut_body = body_bp.part

    dome_r = 5.0
    dome_pts = [(0.0, 14.0)]
    for i in range(13):
        ang = math.radians(i * (82.0 / 12.0))
        dome_pts.append((dome_r * math.cos(ang), 14.0 + dome_r * math.sin(ang)))
    dome_pts.append((0.0, 14.0 + dome_r * math.sin(math.radians(82.0))))
    with BuildPart() as dome_bp:
        with BuildSketch(Plane.XZ):
            Polygon(*dome_pts, align=None)
        revolve(axis=Axis.Z)
    dome = dome_bp.part

    with BuildPart() as ncut:
        with BuildSketch(Plane.XY.offset(-1.0)):
            Circle(M6_H / 2.0)
        extrude(amount=14.5)
        with BuildSketch(Plane.XY.offset(-0.2)):
            RegularPolygon(radius=M6_NUT_CIRC_D / 2.0, side_count=6)
        extrude(amount=5.8)
    nut_body = nut_body - ncut.part

    return {
        "T3": _col(nut_body, "ActuatorNutM6_T3_Silver", RGB_T3_SILVER),
        "T4": _col(dome, "ActuatorNutM6_T4_Orange", RGB_T4_ORANGE),
    }


# ==============================================================================
# 5. Plan 2 Modular 6-Segment Focus Spider 203 (Ø 460 mm -> fits U1 270x270!)
# ==============================================================================
def build_focus_spider_203_parts() -> dict[str, dict[str, Shape]]:
    ring_h = 24.0
    hub_r = 35.0
    r_out = SPIDER203_R_OUT  # 230 mm
    r_in = SPIDER203_R_IN    # 212 mm
    r_mid = 0.5 * (r_out + r_in)

    # Central 2" Camera Hub (Ø 70 mm)
    with BuildPart() as hub_bp:
        with BuildSketch():
            Circle(hub_r)
            for a in (0.0, 120.0, 240.0):
                rad = math.radians(a)
                with Locations((38.0 * math.cos(rad), 38.0 * math.sin(rad))):
                    RectangleRounded(14.0, 10.0, 1.8, rotation=a)
        extrude(amount=ring_h)
    hub_body = hub_bp.part

    with BuildPart() as hcut:
        with BuildSketch(Plane.XY.offset(-1.0)):
            Circle(51.2 / 2.0)  # 2" focuser / adapter bore
        extrude(amount=ring_h + 2.0)
    hub_body = hub_body - hcut.part

    for a in (0.0, 120.0, 240.0):
        with BuildPart() as sc:
            with BuildSketch(Plane.XY.offset(-1.0)):
                with Locations((39.5, 0.0)):
                    Rectangle(12.0, 3.4)
            extrude(amount=ring_h + 2.0)
        with BuildPart() as bc:
            with BuildSketch(Plane.XZ.offset(-9.0)):
                with Locations((39.5, ring_h / 2.0)):
                    Circle(M4_H / 2.0)
            extrude(amount=18.0)
        hub_body = hub_body - (Rot(0, 0, a) * (sc.part + bc.part))

    with BuildPart() as ho:
        with BuildSketch(Plane.XY.offset(ring_h - INLAY_D)):
            Circle(30.5)
            Circle(27.5, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    with BuildPart() as hg:
        with BuildSketch(Plane.XY.offset(ring_h - INLAY_D)):
            Circle(hub_r - 1.0)
            Circle(hub_r - 3.6, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    h_o = ho.part & hub_body
    h_g = hg.part & hub_body
    hub_body = hub_body - h_o - h_g
    spider_hub = {
        "T1": _col(hub_body, "Spider203Hub_T1_Black", RGB_T1_BLACK),
        "T2": _col(h_g, "Spider203Hub_T2_Gold", RGB_T2_GOLD),
        "T4": _col(h_o, "Spider203Hub_T4_Orange", RGB_T4_ORANGE),
    }

    # 60-deg Arc Segment (chord ~242 mm -> fits diagonally or straight along Y on 270x270 U1!)
    def _arc(a0: float, a1: float, r0: float, r1: float, z0: float, h: float) -> Solid:
        pts = []
        for i in range(17):
            a = math.radians(a0 + (a1 - a0) * i / 16.0)
            pts.append((r1 * math.cos(a), r1 * math.sin(a)))
        for i in range(16, -1, -1):
            a = math.radians(a0 + (a1 - a0) * i / 16.0)
            pts.append((r0 * math.cos(a), r0 * math.sin(a)))
        with BuildPart() as bp:
            with BuildSketch(Plane.XY.offset(z0)):
                Polygon(*pts, align=None)
            extrude(amount=h)
        return bp.part

    arc_b = (
        _arc(-27.0, 27.0, r_in, r_out, 0.0, ring_h)
        + _arc(26.8, 32.9, r_in, r_out, 0.0, ring_h / 2.0)
        + _arc(-32.9, -26.8, r_in, r_out, ring_h / 2.0, ring_h / 2.0)
    )
    with BuildPart() as aboss:
        with BuildSketch():
            with Locations((SPIDER203_TRUSS_R, 0.0)):
                Circle(TRUSS20_ID / 2.0 + 5.5)
            with Locations((SPIDER203_TRUSS_R + 16.0, 0.0)):
                RectangleRounded(12.0, 14.0, 2.0)
            with Locations((r_in - 4.5, 0.0)):
                RectangleRounded(12.0, 10.0, 1.8)
        extrude(amount=ring_h)
    arc_b = arc_b + aboss.part

    with BuildPart() as tb:
        with BuildSketch(Plane.XY.offset(-5.0)):
            Circle(TRUSS20_ID / 2.0)
        extrude(amount=ring_h + 16.0)
    arc_b = arc_b - (Pos(SPIDER203_TRUSS_R, 0.0, 0.0) * Rot(0.0, -TRUSS203_ANGLE_DEG, 0.0) * tb.part)

    with BuildPart() as acuts:
        with BuildSketch(Plane.XY.offset(-1.0)):
            with Locations((SPIDER203_TRUSS_R + 15.0, 0.0)):
                Rectangle(20.0, 2.4)
            with Locations((r_in - 5.0, 0.0)):
                Rectangle(12.0, 3.4)
            for sa in (-30.0, 30.0):
                rad = math.radians(sa)
                with Locations((r_mid * math.cos(rad), r_mid * math.sin(rad))):
                    Circle(M4_H / 2.0)
        extrude(amount=ring_h + 2.0)
        with BuildSketch(Plane.XZ.offset(-9.0)):
            with Locations((SPIDER203_TRUSS_R + 17.5, ring_h / 2.0)):
                Circle(M4_H / 2.0)
            with Locations((r_in - 5.0, ring_h / 2.0)):
                Circle(M4_H / 2.0)
        extrude(amount=18.0)
    arc_b = arc_b - acuts.part

    arc_g = _arc(-24.0, 24.0, r_in + 3.0, r_in + 6.5, ring_h - INLAY_D, INLAY_D) & arc_b
    arc_b = arc_b - arc_g
    spider_arc = {
        "T1": _col(arc_b, "Spider203Arc_T1_Black", RGB_T1_BLACK),
        "T2": _col(arc_g, "Spider203Arc_T2_Gold", RGB_T2_GOLD),
    }

    # Rigid 3.1 mm Vane (length = 212 - 35 = 177 mm -> fits flat on U1!)
    v_len = 176.0
    with BuildPart() as vbp:
        with BuildSketch():
            RectangleRounded(v_len, 24.0, 1.2)
        extrude(amount=3.1)
        with BuildSketch(Plane.XY.offset(-1.0)):
            with Locations((-(v_len / 2.0 - 5.5), 0.0), (+(v_len / 2.0 - 5.5), 0.0)):
                Circle(M4_H / 2.0)
        extrude(amount=6.0, mode=Mode.SUBTRACT)
    v_b = vbp.part
    with BuildPart() as vgbp:
        with BuildSketch(Plane.XY.offset(3.1 - INLAY_D)):
            RectangleRounded(v_len - 28.0, 3.0, 0.8)
        extrude(amount=INLAY_D)
    v_g = vgbp.part & v_b
    v_b = v_b - v_g
    spider_vane = {
        "T1": _col(v_b, "Spider203Vane_T1_Black", RGB_T1_BLACK),
        "T2": _col(v_g, "Spider203Vane_T2_Gold", RGB_T2_GOLD),
    }

    return {"hub": spider_hub, "arc": spider_arc, "vane": spider_vane}


# ==============================================================================
# 6. GoTo OnStepX Alt-Az Drive Blocks (Plan 1 GT2 Two-Stage & Plan 2 PG5!)
# ==============================================================================
def build_goto_plan1_drive(axis_tag: str = "AZ") -> dict[str, Shape]:
    """
    Plan 1 Two-Stage GT2 Drive Block (103.1:1 reduction, 5-EUR NEMA 17 + twin 608ZZ).
    Fixes shallow bearing pocket -> full 15.5 mm tall bearing boss for 2x 7mm 608ZZ!
    Adds true triangular structural flange gussets & 4-color markings.
    """
    pw, pd, thick = 118.0, 64.0, 10.0
    flange_h = 40.0
    shaft_x = 28.0 + 46.0  # 74.0 mm
    shaft_y = pd / 2.0 + 5.0  # 37.0 mm

    with BuildPart() as bp:
        # Base plate
        with BuildSketch():
            with Locations((pw / 2.0, pd / 2.0)):
                RectangleRounded(pw, pd, 4.0)
        extrude(amount=thick)
        # Vertical Rockerbox mounting flange along Y = 0..10 mm
        with BuildSketch():
            with Locations((pw / 2.0, 5.0)):
                Rectangle(pw, 10.0)
        extrude(amount=flange_h)
        # Full-depth bearing boss for TWIN stacked 608ZZ bearings (14 mm stack -> 16 mm total boss!)
        with BuildSketch():
            with Locations((shaft_x, shaft_y)):
                Circle(BEARING_608_D / 2.0 + 5.0)
        extrude(amount=16.5)
    body = bp.part

    # True triangular side gussets (YZ plane extruded along X!)
    for gx in (0.0, pw - 7.0):
        with BuildPart() as gusp:
            with BuildSketch(Plane.YZ.offset(gx)):
                Polygon((10.0, thick), (42.0, thick), (10.0, flange_h), align=None)
            extrude(amount=7.0)
        body = body + gusp.part

    # Cut NEMA 17 +/- 3 mm tension slots, twin 608ZZ pocket (Z=2.2..17.5), idler M8 bores, M5 flange slots
    with BuildPart() as cuts:
        # NEMA 17 pilot slot
        with BuildSketch(Plane.XY.offset(-1.0)):
            with Locations((28.0, shaft_y)):
                RectangleRounded(NEMA_PILOT + 6.0, NEMA_PILOT, NEMA_PILOT / 2.0 - 0.1)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    with Locations((28.0 + sx * NEMA_BOLT / 2.0, shaft_y + sy * NEMA_BOLT / 2.0)):
                        RectangleRounded(M3_H + 6.0, M3_H, M3_H / 2.0 - 0.05)
            # Bearing inner-race clearance bore (through)
            with Locations((shaft_x, shaft_y)):
                Circle(6.2)
            # 2x M8 idler bores
            with Locations((shaft_x + 26.0, shaft_y - 16.0), (shaft_x + 26.0, shaft_y + 16.0)):
                Circle(M8_H / 2.0)
        extrude(amount=22.0)
        # Bearing press-fit pocket (Z = 2.2..18.0 -> 14.3 mm depth for twin 608ZZ!)
        with BuildSketch(Plane.XY.offset(2.2)):
            with Locations((shaft_x, shaft_y)):
                Circle(BEARING_608_D / 2.0)
        extrude(amount=18.0)
        # 3x M5 vertical tension slots in Rockerbox flange
        with BuildSketch(Plane.XZ.offset(-12.0)):
            for fx in (22.0, 59.0, 96.0):
                with Locations((fx, 25.0)):
                    RectangleRounded(M5_H, 16.0, M5_H / 2.0 - 0.05)
        extrude(amount=16.0)
    body = body - cuts.part

    # Multicolor inlays on top surface (Z = 9.4..10.0 mm) & flange front (Y = 0..0.6 mm)
    with BuildPart() as gbp:
        with BuildSketch(Plane.XY.offset(thick - INLAY_D)):
            with Locations((58.0, 15.5)):
                Text(f"GT2 {axis_tag}", font_size=6.5, font="Liberation Sans", font_style=FontStyle.BOLD)
        extrude(amount=INLAY_D)
    gold = gbp.part & body

    with BuildPart() as sbp:
        with BuildSketch(Plane.XY.offset(16.5 - INLAY_D)):
            with Locations((shaft_x, shaft_y)):
                Circle(BEARING_608_D / 2.0 + 4.2)
                Circle(BEARING_608_D / 2.0 + 1.2, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    silver = sbp.part & body

    orange = (_arrow(28.0, 15.5, thick, INLAY_D, 11.0, 5.5, 0.0) + _arrow(92.0, 15.5, thick, INLAY_D, 11.0, 5.5, 180.0)) & body
    body = body - gold - silver - orange

    return {
        "T1": _col(body, f"GoToPlan1_{axis_tag}_T1_Black", RGB_T1_BLACK),
        "T2": _col(gold, f"GoToPlan1_{axis_tag}_T2_Gold", RGB_T2_GOLD),
        "T3": _col(silver, f"GoToPlan1_{axis_tag}_T3_Silver", RGB_T3_SILVER),
        "T4": _col(orange, f"GoToPlan1_{axis_tag}_T4_Orange", RGB_T4_ORANGE),
    }


def build_goto_plan2_pg5_drive(axis_tag: str = "AZ") -> dict[str, Shape]:
    """
    Plan 2 Heavy-Duty NEMA 17 PG5 (5.18:1 Planetary -> 203.4:1 total) Drive Block.
    Fixes broken vertical block ribs -> true triangular structural side gussets!
    """
    pw, pd, thick = 106.0, 76.0, 12.0
    flange_h = 48.0

    with BuildPart() as bp:
        with BuildSketch():
            with Locations((pw / 2.0, pd / 2.0)):
                RectangleRounded(pw, pd, 4.0)
        extrude(amount=thick)
        with BuildSketch():
            with Locations((pw / 2.0, 6.0)):
                Rectangle(pw, 12.0)
        extrude(amount=flange_h)
    body = bp.part

    # True triangular structural gussets (YZ plane extruded in X!)
    for gx in (0.0, pw - 8.5):
        with BuildPart() as gusp:
            with BuildSketch(Plane.YZ.offset(gx)):
                Polygon((12.0, thick), (52.0, thick), (12.0, flange_h), align=None)
            extrude(amount=8.5)
        body = body + gusp.part

    with BuildPart() as cuts:
        with BuildSketch(Plane.XY.offset(-1.0)):
            with Locations((pw / 2.0, 44.0)):
                Circle(PG5_PILOT / 2.0)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    with Locations((pw / 2.0 + sx * NEMA_BOLT / 2.0, 44.0 + sy * NEMA_BOLT / 2.0)):
                        Circle(M3_H / 2.0)
            with Locations((pw / 2.0 - 30.0, 58.0), (pw / 2.0 + 30.0, 58.0)):
                Circle(M8_H / 2.0)
        extrude(amount=thick + 4.0)
        with BuildSketch(Plane.XZ.offset(-14.0)):
            for fx in (20.0, 42.0, 64.0, 86.0):
                with Locations((fx, 29.0)):
                    RectangleRounded(M6_H, 18.0, M6_H / 2.0 - 0.05)
        extrude(amount=18.0)
    body = body - cuts.part

    with BuildPart() as gbp:
        with BuildSketch(Plane.XY.offset(thick - INLAY_D)):
            with Locations((pw / 2.0, 19.0)):
                Text(f"PG5 {axis_tag}", font_size=6.8, font="Liberation Sans", font_style=FontStyle.BOLD)
        extrude(amount=INLAY_D)
    gold = gbp.part & body

    with BuildPart() as sbp:
        with BuildSketch(Plane.XY.offset(thick - INLAY_D)):
            with Locations((pw / 2.0, 44.0)):
                Circle(PG5_PILOT / 2.0 + 3.2)
                Circle(PG5_PILOT / 2.0 + 0.8, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    silver = sbp.part & body

    orange = (_arrow(22.0, 19.0, thick, INLAY_D, 10.5, 5.5, 0.0) + _arrow(84.0, 19.0, thick, INLAY_D, 10.5, 5.5, 180.0)) & body
    body = body - gold - silver - orange

    return {
        "T1": _col(body, f"GoToPlan2_PG5_{axis_tag}_T1_Black", RGB_T1_BLACK),
        "T2": _col(gold, f"GoToPlan2_PG5_{axis_tag}_T2_Gold", RGB_T2_GOLD),
        "T3": _col(silver, f"GoToPlan2_PG5_{axis_tag}_T3_Silver", RGB_T3_SILVER),
        "T4": _col(orange, f"GoToPlan2_PG5_{axis_tag}_T4_Orange", RGB_T4_ORANGE),
    }


# ==============================================================================
# 7. Export All Plan 2 + GoTo Parts & Snapmaker U1 Plates
# ==============================================================================
def build_all_plan2_and_goto() -> dict:
    p2_root = PROJECT_ROOT / "print_files" / "plan2_hex7_203"
    goto_root = PROJECT_ROOT / "print_files" / "goto_onstepx_mount"
    for r in (p2_root, goto_root):
        for sub in ("stl", "step", "snapmaker_u1_plates"):
            (r / sub).mkdir(parents=True, exist_ok=True)

    print("Building Plan 2 (Hex7-203) & OnStepX GoTo parametric parts...")
    cp203 = build_center_plate_203()
    ow203 = build_outer_wedge_203()
    mc203 = build_mirror_cell_203("203")
    mc203_3 = build_mirror_cell_203_third()
    nut_m6 = build_actuator_nut_m6()
    sp203 = build_focus_spider_203_parts()

    goto1_az = build_goto_plan1_drive("AZ")
    goto1_alt = build_goto_plan1_drive("ALT")
    goto2_az = build_goto_plan2_pg5_drive("AZ")
    goto2_alt = build_goto_plan2_pg5_drive("ALT")

    # Export STEPs
    export_step(Compound(label="Center_Plate_203", children=list(cp203.values())), str(p2_root / "step" / "01_center_plate_203.step"))
    export_step(Compound(label="Outer_Wedge_203", children=list(ow203.values())), str(p2_root / "step" / "02_outer_wedge_203_3p99deg.step"))
    export_step(Compound(label="Mirror_Cell_203_Full", children=list(mc203.values())), str(p2_root / "step" / "03_mirror_cell_203_full.step"))
    export_step(Compound(label="Mirror_Cell_203_Third", children=list(mc203_3.values())), str(p2_root / "step" / "03b_mirror_cell_203_third_220mm.step"))
    export_step(Compound(label="Actuator_Nut_M6", children=list(nut_m6.values())), str(p2_root / "step" / "04_actuator_nut_m6.step"))
    export_step(Compound(label="Spider203_Hub", children=list(sp203["hub"].values())), str(p2_root / "step" / "05_focus_spider_203_hub.step"))
    export_step(Compound(label="Spider203_Arc", children=list(sp203["arc"].values())), str(p2_root / "step" / "06_focus_spider_203_arc_60deg.step"))
    export_step(Compound(label="Spider203_Vane", children=list(sp203["vane"].values())), str(p2_root / "step" / "07_focus_spider_203_vane.step"))

    export_step(Compound(label="GoTo_Plan1_AZ", children=list(goto1_az.values())), str(goto_root / "step" / "01_goto_plan1_gt2_AZ.step"))
    export_step(Compound(label="GoTo_Plan1_ALT", children=list(goto1_alt.values())), str(goto_root / "step" / "02_goto_plan1_gt2_ALT.step"))
    export_step(Compound(label="GoTo_Plan2_PG5_AZ", children=list(goto2_az.values())), str(goto_root / "step" / "03_goto_plan2_pg5_AZ.step"))
    export_step(Compound(label="GoTo_Plan2_PG5_ALT", children=list(goto2_alt.values())), str(goto_root / "step" / "04_goto_plan2_pg5_ALT.step"))

    # Showcase STEP of both GoTo drives side-by-side
    goto_showcase = Compound(
        label="OnStepX_GoTo_Drives_Showcase",
        children=[
            *[Pos(-75.0, 0.0, 0.0) * s for s in goto1_az.values()],
            *[Pos(75.0, 0.0, 0.0) * s for s in goto2_az.values()],
        ],
    )
    export_step(goto_showcase, str(goto_root / "OnStepX_GoTo_Drives_Showcase.step"))

    # Tessellate to watertight meshes
    import trimesh as tm
    ext_map = {"T1": 1, "T2": 2, "T3": 3, "T4": 4}
    def _to_pm(d: dict[str, Shape], pref: str) -> list[U1PartMesh]:
        return [U1PartMesh(f"{pref}_{k}", ext_map[k], shape_to_watertight_trimesh(s, label=f"{pref}_{k}")) for k, s in d.items()]

    def _export_stls(pms: list[U1PartMesh], folder: Path, stem: str) -> None:
        tm.util.concatenate([p.mesh for p in pms]).export(str(folder / f"{stem}_singlecolor.stl"))
        for p in pms:
            p.mesh.export(str(folder / f"{stem}_T{p.extruder}.stl"))

    pm_cp203 = _to_pm(cp203, "CenterPlate203")
    pm_ow203 = _to_pm(ow203, "OuterWedge203")
    pm_mc203 = _to_pm(mc203, "MirrorCell203")
    pm_mc203_3 = _to_pm(mc203_3, "MirrorCell203Third")
    pm_nm6 = _to_pm(nut_m6, "ActuatorNutM6")
    pm_sp203_h = _to_pm(sp203["hub"], "Spider203Hub")
    pm_sp203_a = _to_pm(sp203["arc"], "Spider203Arc")
    pm_sp203_v = _to_pm(sp203["vane"], "Spider203Vane")

    pm_g1_az = _to_pm(goto1_az, "GoToPlan1_AZ")
    pm_g1_alt = _to_pm(goto1_alt, "GoToPlan1_ALT")
    pm_g2_az = _to_pm(goto2_az, "GoToPlan2_PG5_AZ")
    pm_g2_alt = _to_pm(goto2_alt, "GoToPlan2_PG5_ALT")

    for pms, st in [
        (pm_cp203, "01_center_plate_203_x1"),
        (pm_ow203, "02_outer_wedge_203_3p99deg_x6"),
        (pm_mc203, "03_mirror_cell_203_full_x7"),
        (pm_mc203_3, "03b_mirror_cell_203_third_220mm_x21"),
        (pm_nm6, "04_actuator_nut_m6_x21"),
        (pm_sp203_h, "05_focus_spider_203_hub_x1"),
        (pm_sp203_a, "06_focus_spider_203_arc_60deg_x6"),
        (pm_sp203_v, "07_focus_spider_203_vane_x3"),
    ]:
        _export_stls(pms, p2_root / "stl", st)

    for pms, st in [
        (pm_g1_az, "01_goto_plan1_gt2_AZ_x1"),
        (pm_g1_alt, "02_goto_plan1_gt2_ALT_x1"),
        (pm_g2_az, "03_goto_plan2_pg5_AZ_x1"),
        (pm_g2_alt, "04_goto_plan2_pg5_ALT_x1"),
    ]:
        _export_stls(pms, goto_root / "stl", st)

    # --- Snapmaker U1 Plates: Plan 2 (Hex7-203) ---
    p2_p1 = U1PlateSpec(1, "P1_CenterPlate203_x1", [U1ObjectOnPlate("Center_Plate_203", pm_cp203, 135.0, 135.0)])
    p2_p2 = U1PlateSpec(2, "P2_OuterWedge203_Print6x", [U1ObjectOnPlate("Outer_Wedge_203", pm_ow203, 135.0, 135.0)])
    p2_p3 = U1PlateSpec(3, "P3_MirrorCell203_1Piece_Print7x", [U1ObjectOnPlate("Mirror_Cell_203_Full", pm_mc203, 135.0, 135.0)])
    # 21x M6 Actuator Nuts on 1 plate (3x7 grid -> 3*44=132 mm x 7*32=224 mm!)
    m6_nut_objs = []
    n_idx = 1
    for r in range(7):
        for c in range(3):
            m6_nut_objs.append(U1ObjectOnPlate(f"Actuator_Nut_M6_{n_idx}", pm_nm6, 75.0 + c * 60.0, 39.0 + r * 32.0))
            n_idx += 1
    p2_p4 = U1PlateSpec(4, "P4_ActuatorNuts_M6_21x", m6_nut_objs)
    # Focus Spider 203: Arcs (chord ~246 mm -> fits along Y=135, width ~68 mm in X -> 2 arcs per plate + Hub/Vanes!)
    p2_p5 = U1PlateSpec(
        5,
        "P5_FocusSpider203_Hub_Vanes_2xArcs",
        [
            U1ObjectOnPlate("Spider203_Arc_1", pm_sp203_a, 52.0, 135.0, 0.0),
            U1ObjectOnPlate("Spider203_Arc_2", pm_sp203_a, 126.0, 135.0, 0.0),
            U1ObjectOnPlate("Spider203_Hub", pm_sp203_h, 212.0, 215.0, 0.0),
            U1ObjectOnPlate("Spider203_Vane_1", pm_sp203_v, 194.0, 100.0, 90.0),
            U1ObjectOnPlate("Spider203_Vane_2", pm_sp203_v, 224.0, 100.0, 90.0),
            U1ObjectOnPlate("Spider203_Vane_3", pm_sp203_v, 252.0, 100.0, 90.0),
        ],
    )
    p2_p6 = U1PlateSpec(
        6,
        "P6_FocusSpider203_2xArcs_Print2x",
        [
            U1ObjectOnPlate("Spider203_Arc_A", pm_sp203_a, 92.0, 135.0, 0.0),
            U1ObjectOnPlate("Spider203_Arc_B", pm_sp203_a, 178.0, 135.0, 0.0),
        ],
    )

    p2_plates = [p2_p1, p2_p2, p2_p3, p2_p4, p2_p5, p2_p6]
    p2_indiv = []
    for pl in p2_plates:
        rep = export_u1_multiplate_3mf(
            p2_root / "snapmaker_u1_plates" / f"{pl.plate_name}.3mf",
            [U1PlateSpec(1, pl.plate_name, pl.objects)],
            title=f"Hex7-203 {pl.plate_name}",
            toolhead_colors=JWST_TOOLHEAD_COLORS,
            toolhead_materials=JWST_TOOLHEAD_MATERIALS,
            layer_height=0.20,
            wall_loops=5,
            infill_pct=35,
        )
        p2_indiv.append(rep)

    p2_master = export_u1_multiplate_3mf(
        p2_root / "Hex7_203_Snapmaker_U1_Complete_Multicolor.3mf",
        p2_plates,
        title="Hex7-203 JWST DIY Telescope (Snapmaker U1 4-Color PETG)",
        toolhead_colors=JWST_TOOLHEAD_COLORS,
        toolhead_materials=JWST_TOOLHEAD_MATERIALS,
        layer_height=0.20,
        wall_loops=5,
        infill_pct=35,
    )

    # --- Snapmaker U1 Plates: GoTo OnStepX Drives (Plan 1 & Plan 2) ---
    g_p1 = U1PlateSpec(
        1,
        "P1_GoTo_Plan1_GT2_AZ_and_ALT",
        [
            U1ObjectOnPlate("GoTo_Plan1_AZ", pm_g1_az, 135.0, 82.0, 0.0),
            U1ObjectOnPlate("GoTo_Plan1_ALT", pm_g1_alt, 135.0, 188.0, 180.0),
        ],
    )
    g_p2 = U1PlateSpec(
        2,
        "P2_GoTo_Plan2_PG5_AZ_and_ALT",
        [
            U1ObjectOnPlate("GoTo_Plan2_PG5_AZ", pm_g2_az, 135.0, 80.0, 0.0),
            U1ObjectOnPlate("GoTo_Plan2_PG5_ALT", pm_g2_alt, 135.0, 190.0, 180.0),
        ],
    )
    g1_rep = export_u1_multiplate_3mf(
        goto_root / "snapmaker_u1_plates" / "P1_GoTo_Plan1_GT2_AZ_and_ALT.3mf",
        [U1PlateSpec(1, g_p1.plate_name, g_p1.objects)],
        title="OnStepX GoTo Plan 1 GT2 Drives (AZ + ALT)",
        toolhead_colors=JWST_TOOLHEAD_COLORS,
        toolhead_materials=JWST_TOOLHEAD_MATERIALS,
        layer_height=0.20,
        wall_loops=5,
        infill_pct=40,
    )
    g2_rep = export_u1_multiplate_3mf(
        goto_root / "snapmaker_u1_plates" / "P2_GoTo_Plan2_PG5_AZ_and_ALT.3mf",
        [U1PlateSpec(1, g_p2.plate_name, g_p2.objects)],
        title="OnStepX GoTo Plan 2 PG5 Drives (AZ + ALT)",
        toolhead_colors=JWST_TOOLHEAD_COLORS,
        toolhead_materials=JWST_TOOLHEAD_MATERIALS,
        layer_height=0.20,
        wall_loops=5,
        infill_pct=40,
    )
    goto_master = export_u1_multiplate_3mf(
        goto_root / "OnStepX_GoTo_Drives_Snapmaker_U1_Multicolor.3mf",
        [g_p1, g_p2],
        title="Hex7 OnStepX Alt-Az GoTo Drives (Plan 1 & Plan 2)",
        toolhead_colors=JWST_TOOLHEAD_COLORS,
        toolhead_materials=JWST_TOOLHEAD_MATERIALS,
        layer_height=0.20,
        wall_loops=5,
        infill_pct=40,
    )

    # Plan 2 Chassis Assembly STEP for showcase
    p2_ch: list[Shape] = list(cp203.values())
    with BuildPart() as mg2:
        with BuildSketch(Plane.XY.offset(8.0)):
            Circle(M203_DIA / 2.0)
        extrude(amount=22.0)
    mglass2 = _col(mg2.part, "Mirror_Glass_D203", RGB_MIRROR_GLASS)
    p2_ch.extend([Pos(0.0, 0.0, 34.0) * s for s in mc203.values()])
    p2_ch.append(Pos(0.0, 0.0, 34.0) * mglass2)
    for k in range(6):
        rtf = Rot(0, 0, k * 60.0 + 30.0) * Pos(M203_RING_R, 0.0, 0.0)
        p2_ch.extend([rtf * s for s in ow203.values()])
        dtf = rtf * Pos(0.0, 0.0, M203_Z_OFF) * Rot(0.0, -M203_TILT_DEG, 0.0)
        p2_ch.extend([dtf * Pos(0.0, 0.0, 34.0) * s for s in mc203.values()])
        p2_ch.append(dtf * Pos(0.0, 0.0, 34.0) * mglass2)
    export_step(Compound(label="Hex7_203_Chassis_Assembly", children=p2_ch), str(p2_root / "Hex7_203_Chassis_Assembly.step"))

    summary = {
        "plan2": {"master_3mf": p2_master, "individual_plates": p2_indiv},
        "goto": {"master_3mf": goto_master, "plan1_plate": g1_rep, "plan2_plate": g2_rep},
    }
    (p2_root / "plan2_metrology_report.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Plan 2 & GoTo COMPLETE!")
    return summary


if __name__ == "__main__" or "build123d" in globals():
    _summary = build_all_plan2_and_goto()
    _g1 = build_goto_plan1_drive("AZ")
    _g2 = build_goto_plan2_pg5_drive("AZ")
    result = Compound(
        label="OnStepX_GoTo_Drives_Verification",
        children=[*[Pos(-75.0, 0.0, 0.0) * s for s in _g1.values()], *[Pos(75.0, 0.0, 0.0) * s for s in _g2.values()]],
    )
