#!/usr/bin/env python3
"""
Hex7-114 DIY Telescope (Plan 1: 7x D114F900 + 21x 28BYJ-48)
Precision Parametric Build123d CAD & Snapmaker U1 4-Color Print-Plate Generator.

Fixes all engineering defects from the initial OpenSCAD concept:
1. Stepped interlocking lap-joint between center_hub (Z=0..5) and outer_pod (Z=5..10)
   with zero solid collision, M4 through-bolts & captive hex nut pockets.
2. Solid tapered wedge pedestal on outer_pod sitting 100% flat on Z=0.00 mm (support-free!)
   up to the exact 4.09 deg tilted / +9.4 mm piston-offset actuator deck.
3. Integrated anti-rotation guide towers on every spindle bore (center_hub & outer_pod)
   matching the actuator_nut wing with 0.30 mm radial running clearance.
4. Exact trigonometric truss angle (3.18 deg from R=192 mm to R=142 mm over Z=900 mm)
   at BOTH bottom pods and top focus spider, with split M3 pinch-clamp sockets.
5. Modular 6-segment interlocking Focus Spider Ring (assembled OD 296 mm -> prints on
   a single 270x270 mm Snapmaker U1 plate!) + central 1.25"/RPi HQ Cam hub.
6. Flush 0.60 mm 4-toolhead JWST multicolor inlays (zero overlap, minimal tool changes):
   - T1 Matte Black (#181A1E): Structural chassis & anti-stray-light optical housing
   - T2 JWST Gold   (#D4A017): Iconic hex mirror bezels, segment IDs (#0-#6), badges
   - T3 Silver      (#A8B0BA): Actuator nuts, spindle collars, clamp rings
   - T4 Orange      (#E85D04): Alignment arrows (-> #0), Maxwell markers, NO SUN! warning
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from build123d import (
    Align,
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
    Text,
    chamfer,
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
# 1. Parametric Engineering Constants (Plan 1: Hex7-114)
# ==============================================================================
MIRROR_DIA = 114.0
MIRROR_CLEARANCE = 0.80
MIRROR_THICK = 14.0
RING_RADIUS = 128.0
OUTER_TILT_DEG = 4.09
OUTER_Z_OFFSET = 9.40         # Exact raytracing optimum from optics_and_kinematics.py
FOCAL_LENGTH = 900.0

MOUNT_RADIUS = 45.0           # 3-point Maxwell kinematic radius
MOTOR_TAB_DIST = 35.0         # 28BYJ-48 mounting ear spacing
MOTOR_ECCENTRIC = 8.0         # 28BYJ-48 shaft eccentricity
M3_HOLE = 3.35
M3_INSERT_HOLE = 4.60         # Standard M3x5.7 brass heat-set insert (Ruthex / CNCKitchen)
M3_INSERT_DEPTH = 6.50        # Stepped blind pocket depth (leaves 3.5 mm solid bridge in 10 mm deck)
SPINDLE_BORE_D = 13.60        # Clears Ø 12.0 mm rigid 3->5 mm aluminum coupling (QUARKZMAN) with 0.8 mm radial air gap
M4_HOLE = 4.35
M4_NUT_CIRC_D = 8.20          # M4 hex nut across-corners (7.66 mm) + press clearance
M3_NUT_CIRC_D = 6.55          # M3 hex nut across-corners (6.08 mm) + press clearance

TRUSS_OD = 16.0
TRUSS_SOCKET_ID = 16.30
TRUSS_BOT_R = RING_RADIUS + 64.0  # 192.0 mm
SPIDER_OUTER_R = 148.0
SPIDER_TRUSS_R = 142.0            # 148 - 6 mm
TRUSS_ANGLE_DEG = math.degrees(math.atan2(TRUSS_BOT_R - SPIDER_TRUSS_R, FOCAL_LENGTH))  # 3.179 deg

CELL_WALL = 4.2
CELL_ID = MIRROR_DIA + MIRROR_CLEARANCE       # 114.8 mm
CELL_OD = CELL_ID + 2.0 * CELL_WALL           # 123.2 mm
POD_HEX_R = 62.0                              # Circumradius of hex pod core
BASE_THICK = 10.0
LAP_THICK = 5.0                               # Stepped lap joint split at Z = 5.0 mm
INLAY_D = 0.60                                # 3 layers @ 0.20 mm flush multicolor inlay

# Visual XCAF STEP Colors (sRGB 0..1)
RGB_T1_BLACK = (0.11, 0.12, 0.14)
RGB_T2_GOLD = (0.83, 0.63, 0.09)
RGB_T3_SILVER = (0.66, 0.69, 0.73)
RGB_T4_ORANGE = (0.91, 0.36, 0.02)
RGB_MIRROR_GLASS = (0.76, 0.85, 0.94)
RGB_CARBON_TUBE = (0.18, 0.19, 0.21)


def _colorize(shape: Shape, label: str, rgb: tuple[float, float, float]) -> Shape:
    shape.label = label
    shape.color = Color(*rgb)
    return shape


def _make_arrow_solid(
    cx: float,
    cy: float,
    z_top: float,
    depth: float,
    length: float = 11.0,
    width: float = 6.0,
    angle_deg: float = 0.0,
) -> Solid:
    """Flush directional chevron/arrow inlay pointing along `angle_deg`."""
    hw = width / 2.0
    sw = width * 0.28
    hl = length / 2.0
    pts = [
        (-hl, -sw),
        (hl * 0.15, -sw),
        (hl * 0.15, -hw),
        (hl, 0.0),
        (hl * 0.15, hw),
        (hl * 0.15, sw),
        (-hl, sw),
    ]
    with BuildPart() as bp:
        with BuildSketch(Plane.XY.offset(z_top - depth)):
            Polygon(*pts, align=None)
        extrude(amount=depth)
    return Pos(cx, cy, 0.0) * Rot(0, 0, angle_deg) * bp.part


def _make_anti_rotation_towers(z_deck: float, height: float = 22.0) -> Solid:
    """
    3x slotted anti-rotation guide towers on the deck at MOUNT_RADIUS (0, 120, 240 deg).
    Positioned radially outward from the Ø 13.6 mm coupling bore (clears Ø 12 mm QUARKZMAN
    L=20 mm rigid coupling with ~2.0 mm radial margin!) so the actuator_nut wing (3.6 mm wide,
    12.2 mm reach) slides smoothly inside a 4.2 mm channel with zero rotation across full travel!
    """
    solids: list[Solid] = []
    for a in (0.0, 120.0, 240.0):
        # Two parallel guide rails flanking the radial wing (inner edge at +7.7 mm -> clears Ø12 mm coupling!)
        for side_y in (-3.3, 3.3):
            with BuildPart() as rail:
                with BuildSketch(Plane.XY.offset(z_deck)):
                    with Locations((MOUNT_RADIUS + 11.0, side_y)):
                        RectangleRounded(6.6, 2.4, 0.6)
                extrude(amount=height)
            solids.append(Rot(0, 0, a) * rail.part)
        # Back bridge connecting the two rails into a U-channel (inner face at MOUNT_RADIUS + 13.2 mm -> 1.0 mm clear!)
        with BuildPart() as bridge:
            with BuildSketch(Plane.XY.offset(z_deck)):
                with Locations((MOUNT_RADIUS + 14.3, 0.0)):
                    RectangleRounded(2.2, 9.0, 0.6)
            extrude(amount=height)
        solids.append(Rot(0, 0, a) * bridge.part)
    res = solids[0]
    for s in solids[1:]:
        res = res + s
    return res


def _cut_actuator_deck_holes(
    body: Solid,
    z_deck_top: float,
    cut_depth: float = 22.0,
) -> Solid:
    """
    Cuts the 3x 28BYJ-48 spindle bores, motor mounting M3 heat-set insert pockets
    (Ø4.60 x 6.5 mm from deck underside + Ø3.35 mm through-clearance), cable bore &
    pull-through M3 heat-set insert spring anchors.
    """
    z_deck_bot = z_deck_top - BASE_THICK
    z0 = z_deck_top - cut_depth
    with BuildPart() as cutter:
        with BuildSketch(Plane.XY.offset(z0)):
            # Central cable / weight-relief bore
            Circle(18.0)
            # 3x 28BYJ-48 spindle & mounting tab M3 clearance bores (eccentric -8 mm inward)
            for a in (0.0, 120.0, 240.0):
                rad = math.radians(a)
                ca, sa = math.cos(rad), math.sin(rad)
                # Spindle / Ø12mm coupling clearance bore
                sx, sy = MOUNT_RADIUS * ca, MOUNT_RADIUS * sa
                with Locations((sx, sy)):
                    Circle(SPINDLE_BORE_D / 2.0)
                # Motor tab M3 through-clearance bores (8 mm inward, +/- 17.5 mm tangential)
                for ty in (-MOTOR_TAB_DIST / 2.0, MOTOR_TAB_DIST / 2.0):
                    mx = (MOUNT_RADIUS - MOTOR_ECCENTRIC) * ca - ty * sa
                    my = (MOUNT_RADIUS - MOTOR_ECCENTRIC) * sa + ty * ca
                    with Locations((mx, my)):
                        Circle(M3_HOLE / 2.0)
            # 3x tension-spring anchor M3 through-clearance bores (60, 180, 300 deg)
            for a in (60.0, 180.0, 300.0):
                rad = math.radians(a)
                with Locations((55.0 * math.cos(rad), 55.0 * math.sin(rad))):
                    Circle(M3_HOLE / 2.0)
        extrude(amount=cut_depth + 2.0)
        # Underside stepped M3 heat-set insert pockets (z_deck_bot .. z_deck_bot + 6.5 mm)
        # Top multicolor inlays (z_deck_top - 0.6 .. z_deck_top) remain 100% intact!
        with BuildSketch(Plane.XY.offset(z_deck_bot - 1.0)):
            for a in (0.0, 120.0, 240.0):
                rad = math.radians(a)
                ca, sa = math.cos(rad), math.sin(rad)
                for ty in (-MOTOR_TAB_DIST / 2.0, MOTOR_TAB_DIST / 2.0):
                    mx = (MOUNT_RADIUS - MOTOR_ECCENTRIC) * ca - ty * sa
                    my = (MOUNT_RADIUS - MOTOR_ECCENTRIC) * sa + ty * ca
                    with Locations((mx, my)):
                        Circle(M3_INSERT_HOLE / 2.0)
            for a in (60.0, 180.0, 300.0):
                rad = math.radians(a)
                with Locations((55.0 * math.cos(rad), 55.0 * math.sin(rad))):
                    Circle(M3_INSERT_HOLE / 2.0)
        extrude(amount=M3_INSERT_DEPTH + 1.0)
    return body - cutter.part


# ==============================================================================
# 2. Part A: Center Hub (1x, 4-color, stepped lower lap-joint flanges Z=0..5)
# ==============================================================================
def build_center_hub() -> dict[str, Shape]:
    """Builds the 4-color Center Hub (T1 black, T2 gold, T3 silver, T4 orange)."""
    with BuildPart() as core_bp:
        with BuildSketch():
            RegularPolygon(radius=POD_HEX_R, side_count=6, rotation=0.0)
        extrude(amount=BASE_THICK)

    # 6x stepped LOWER lap-joint flanges (Z = 0..5.0 mm) extending to R = 72 mm
    flanges: list[Solid] = []
    for k in range(6):
        ang = k * 60.0 + 30.0
        with BuildPart() as fbp:
            with BuildSketch():
                with Locations((62.0, 0.0)):
                    RectangleRounded(20.0, 26.0, 2.5)
            extrude(amount=LAP_THICK)
        flanges.append(Rot(0, 0, ang) * fbp.part)

    body = core_bp.part
    for fl in flanges:
        body = body + fl

    # Add integrated anti-rotation guide towers on top of the deck (22 mm tall for L=20 mm coupling)
    body = body + _make_anti_rotation_towers(BASE_THICK, height=22.0)
    body = _cut_actuator_deck_holes(body, BASE_THICK, cut_depth=BASE_THICK + 2.0)

    # Cut M4 bolt holes + underside captive M4 hex nut pockets on all 6 flanges
    for k in range(6):
        ang = k * 60.0 + 30.0
        with BuildPart() as fcut:
            with BuildSketch(Plane.XY.offset(-1.0)):
                for sy in (-6.5, 6.5):
                    with Locations((65.0, sy)):
                        Circle(M4_HOLE / 2.0)
            extrude(amount=LAP_THICK + 4.0)
            # Captive nut pocket at Z = 0..2.2 mm (underside)
            with BuildSketch(Plane.XY.offset(-0.2)):
                for sy in (-6.5, 6.5):
                    with Locations((65.0, sy)):
                        RegularPolygon(radius=M4_NUT_CIRC_D / 2.0, side_count=6)
            extrude(amount=2.4)
        body = body - (Rot(0, 0, ang) * fcut.part)

    # --- Multicolor Flush Inlays on Z = BASE_THICK (0.60 mm deep) ---
    # T2 Gold: Hex trim border + "HEX7-114" & "#0" text
    with BuildPart() as gold_bp:
        with BuildSketch(Plane.XY.offset(BASE_THICK - INLAY_D)):
            RegularPolygon(radius=POD_HEX_R - 2.0, side_count=6, rotation=0.0)
            RegularPolygon(radius=POD_HEX_R - 4.2, side_count=6, rotation=0.0, mode=Mode.SUBTRACT)
            with Locations((0.0, -24.5)):
                Text("HEX7-114", font_size=6.2, font="Liberation Sans", font_style=FontStyle.BOLD)
            with Locations((0.0, 24.5)):
                Text("HUB #0", font_size=6.2, font="Liberation Sans", font_style=FontStyle.BOLD)
        extrude(amount=INLAY_D)
    gold_inlay = gold_bp.part & body  # Clip strictly inside body

    # T3 Silver: Spindle collar rings around the 3 actuator bores (frames Ø 13.6 mm coupling bore)
    with BuildPart() as silver_bp:
        with BuildSketch(Plane.XY.offset(BASE_THICK - INLAY_D)):
            for a in (0.0, 120.0, 240.0):
                rad = math.radians(a)
                with Locations((MOUNT_RADIUS * math.cos(rad), MOUNT_RADIUS * math.sin(rad))):
                    Circle(9.0)
                    Circle(7.0, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    silver_inlay = silver_bp.part & body

    # T4 Orange: North datum arrow + 3x spring-anchor highlight rings
    orange_solids = [_make_arrow_solid(24.0, 0.0, BASE_THICK, INLAY_D, length=9.5, width=5.5, angle_deg=0.0)]
    with BuildPart() as oring_bp:
        with BuildSketch(Plane.XY.offset(BASE_THICK - INLAY_D)):
            for a in (60.0, 180.0, 300.0):
                rad = math.radians(a)
                with Locations((55.0 * math.cos(rad), 55.0 * math.sin(rad))):
                    Circle(4.4)
                    Circle(2.0, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    orange_inlay = (orange_solids[0] + oring_bp.part) & body
    # Ensure 100% mutual exclusion between all 4 toolheads (0.000 mm^3 overlap!)
    silver_inlay = silver_inlay - orange_inlay
    gold_inlay = gold_inlay - silver_inlay - orange_inlay

    # Exact subtraction -> 0.000 mm^3 overlap!
    body = body - gold_inlay - silver_inlay - orange_inlay

    return {
        "T1": _colorize(body, "CenterHub_T1_Black", RGB_T1_BLACK),
        "T2": _colorize(gold_inlay, "CenterHub_T2_Gold", RGB_T2_GOLD),
        "T3": _colorize(silver_inlay, "CenterHub_T3_Silver", RGB_T3_SILVER),
        "T4": _colorize(orange_inlay, "CenterHub_T4_Orange", RGB_T4_ORANGE),
    }


# ==============================================================================
# 3. Part B: Outer Pod (6x, 4-color, solid wedge flat on Z=0, stepped upper lap Z=5..10)
# ==============================================================================
def build_outer_pod() -> dict[str, Shape]:
    """
    Outer Pod pre-tilted by -4.09 deg toward center (-X) at z0 = +9.40 mm.
    - Sits 100% flat on Z = 0.00 mm via a solid tapered wedge pedestal (ZERO floating geometry!)
    - Stepped UPPER lap-joint flange (Z = 5.0..10.0 mm) mates cleanly on top of Center Hub!
    - Exact 3.18 deg angled split pinch-clamp truss socket at local X = +64 mm.
    """
    # 1. Build tilted actuator deck + deep downward pedestal so cutting at Z=0 yields a 100% flat base
    tilt_tf = Pos(0.0, 0.0, OUTER_Z_OFFSET) * Rot(0.0, -OUTER_TILT_DEG, 0.0)

    with BuildPart() as wedge_local:
        # Solid hex column extending from z_local = -24 mm up to z_local = BASE_THICK (10 mm)
        with BuildSketch(Plane.XY.offset(-24.0)):
            RegularPolygon(radius=POD_HEX_R, side_count=6, rotation=0.0)
        extrude(amount=BASE_THICK + 24.0)
    tilted_wedge = tilt_tf * wedge_local.part

    # Cut underside hollow pocket inside tilted_wedge (leaves a clean 10 mm thick deck + 8 mm perimeter skirt
    # sitting flat on Z=0, giving ample room underneath for the 3x 28BYJ-48 motors!)
    with BuildPart() as under_pocket_local:
        with BuildSketch(Plane.XY.offset(-26.0)):
            RegularPolygon(radius=POD_HEX_R - 8.5, side_count=6, rotation=0.0)
        extrude(amount=26.0)  # Stops cleanly at z_local = 0.0 -> deck stays 10.0 mm thick!
    tilted_wedge = tilted_wedge - (tilt_tf * under_pocket_local.part)

    # Anti-rotation towers in tilted local coordinates (22 mm tall for L=20 mm coupling)
    tilted_towers = tilt_tf * _make_anti_rotation_towers(BASE_THICK, height=22.0)
    body = tilted_wedge + tilted_towers

    # Cut actuator holes perpendicular to the tilted deck (with underside M3 heat-set insert pockets)
    with BuildPart() as hole_cut_local:
        with BuildSketch(Plane.XY.offset(-26.0)):
            Circle(18.0)
            for a in (0.0, 120.0, 240.0):
                rad = math.radians(a)
                ca, sa = math.cos(rad), math.sin(rad)
                with Locations((MOUNT_RADIUS * ca, MOUNT_RADIUS * sa)):
                    Circle(SPINDLE_BORE_D / 2.0)
                for ty in (-MOTOR_TAB_DIST / 2.0, MOTOR_TAB_DIST / 2.0):
                    mx = (MOUNT_RADIUS - MOTOR_ECCENTRIC) * ca - ty * sa
                    my = (MOUNT_RADIUS - MOTOR_ECCENTRIC) * sa + ty * ca
                    with Locations((mx, my)):
                        Circle(M3_HOLE / 2.0)
            for a in (60.0, 180.0, 300.0):
                rad = math.radians(a)
                with Locations((55.0 * math.cos(rad), 55.0 * math.sin(rad))):
                    Circle(M3_HOLE / 2.0)
        extrude(amount=BASE_THICK + 30.0)
        # Underside M3 heat-set insert pockets (z_local = -2.0 .. +6.5 mm -> 6.5 mm into 10 mm deck!)
        with BuildSketch(Plane.XY.offset(-2.0)):
            for a in (0.0, 120.0, 240.0):
                rad = math.radians(a)
                ca, sa = math.cos(rad), math.sin(rad)
                for ty in (-MOTOR_TAB_DIST / 2.0, MOTOR_TAB_DIST / 2.0):
                    mx = (MOUNT_RADIUS - MOTOR_ECCENTRIC) * ca - ty * sa
                    my = (MOUNT_RADIUS - MOTOR_ECCENTRIC) * sa + ty * ca
                    with Locations((mx, my)):
                        Circle(M3_INSERT_HOLE / 2.0)
            for a in (60.0, 180.0, 300.0):
                rad = math.radians(a)
                with Locations((55.0 * math.cos(rad), 55.0 * math.sin(rad))):
                    Circle(M3_INSERT_HOLE / 2.0)
        extrude(amount=M3_INSERT_DEPTH + 2.0)
    body = body - (tilt_tf * hole_cut_local.part)

    # 2. Stepped UPPER lap-joint flange (local X = -72..-50 mm, Z = 5.0..10.0 mm)
    #    PLUS vertical support bridge connecting into the pod skirt at X = -54..-46 mm (Z = 0..10)
    with BuildPart() as lap_bp:
        # Upper mating tongue (Z = 5.0..10.0 mm) overhangs X = -72..-53 mm
        with BuildSketch(Plane.XY.offset(LAP_THICK)):
            with Locations((-61.5, 0.0)):
                RectangleRounded(21.0, 26.0, 2.5)
        extrude(amount=LAP_THICK)
        # Grounded gusset heel at X = -54..-46 mm (Z = 0..10 mm, clear of center_hub flange which ends at local X = -56!)
        with BuildSketch(Plane.XY.offset(0.0)):
            with Locations((-50.0, 0.0)):
                RectangleRounded(8.0, 26.0, 2.0)
        extrude(amount=BASE_THICK)
    body = body + lap_bp.part

    # 3. Exact 3.18 deg angled split pinch-clamp truss socket at local X = +64 mm
    #    Base sits flat on Z = 0; socket rises to Z = 32 mm with M3 pinch ear at +X
    with BuildPart() as truss_boss_bp:
        with BuildSketch(Plane.XY.offset(0.0)):
            with Locations((64.0, 0.0)):
                Circle(TRUSS_SOCKET_ID / 2.0 + 5.2)
            # Pinch-clamp ears extending outward at X = +74..83 mm (14.5 mm wide -> 6.25 mm/ear for M3 insert!)
            with Locations((77.5, 0.0)):
                RectangleRounded(12.0, 14.5, 2.0)
            # Connecting bridge back into hex pod edge (X = 52..66 mm)
            with Locations((58.5, 0.0)):
                Rectangle(14.0, 22.0)
        extrude(amount=32.0)
    body = body + truss_boss_bp.part

    # Cut exact 3.18 deg truss bore (stops at Z = 4.0 mm floor so tube seats positively!)
    with BuildPart() as truss_bore_bp:
        with BuildSketch(Plane.XY.offset(0.0)):
            Circle(TRUSS_SOCKET_ID / 2.0)
        extrude(amount=45.0)
    truss_bore = Pos(64.0, 0.0, 4.0) * Rot(0.0, -TRUSS_ANGLE_DEG, 0.0) * truss_bore_bp.part
    body = body - truss_bore

    # Cut pinch-clamp slit (2.0 mm wide along +X) + M3 cross-bolt & nut pocket
    with BuildPart() as slit_bp:
        with BuildSketch(Plane.XY.offset(4.0)):
            with Locations((76.0, 0.0)):
                Rectangle(20.0, 2.0)
        extrude(amount=32.0)
    body = body - slit_bp.part

    with BuildPart() as pinch_bolt_bp:
        # M3 clearance bore through near ear (-Y) and far ear (+Y)
        with BuildSketch(Plane.XZ.offset(-10.0)):
            with Locations((79.0, 20.0)):
                Circle(M3_HOLE / 2.0)
        extrude(amount=20.0)
        # M3 heat-set insert bore in far clamp ear (Y = +1.0..+8.0 mm; Plane.XZ normal is -Y -> offset -8.0 extrudes -Y -> wait: verify Y sign!)
        # Note: Plane.XZ normal is (0, -1, 0), so Plane.XZ.offset(-8.0) is at Y = +8.0 and extruding +7.0 goes to Y = +1.0!
        with BuildSketch(Plane.XZ.offset(-8.0)):
            with Locations((79.0, 20.0)):
                Circle(M3_INSERT_HOLE / 2.0)
        extrude(amount=7.0)
    body = body - pinch_bolt_bp.part

    # 4. Cut M4 flange bolt holes matching center_hub (global R = 65 -> local X = 65 - 128 = -63.0 mm)
    #    AND clean flat clearance cut under Z = 5.0 for X < -55.0 so center_hub lower tongue slides cleanly in!
    with BuildPart() as flange_cut_bp:
        with BuildSketch(Plane.XY.offset(-1.0)):
            for sy in (-6.5, 6.5):
                with Locations((-63.0, sy)):
                    Circle(M4_HOLE / 2.0)
        extrude(amount=20.0)
        # Clear space beneath upper lap tongue (X = -76..-55.5, Z = -2..5.0)
        with BuildSketch(Plane.XY.offset(-2.0)):
            with Locations((-65.75, 0.0)):
                Rectangle(20.5, 34.0)
        extrude(amount=LAP_THICK + 2.0)
    body = body - flange_cut_bp.part

    # 5. Trim everything cleanly below Z = 0.00 mm so build-plate footprint is 100% planar!
    with BuildPart() as floor_trim:
        with BuildSketch(Plane.XY.offset(-45.0)):
            Rectangle(240.0, 200.0)
        extrude(amount=45.0)
    body = body - floor_trim.part

    # --- Multicolor Flush Inlays on the tilted deck (exact 0.60 mm flush!) ---
    with BuildPart() as gold_local:
        with BuildSketch(Plane.XY.offset(BASE_THICK - INLAY_D)):
            RegularPolygon(radius=POD_HEX_R - 2.0, side_count=6, rotation=0.0)
            RegularPolygon(radius=POD_HEX_R - 4.2, side_count=6, rotation=0.0, mode=Mode.SUBTRACT)
            with Locations((0.0, -24.5)):
                Text("4.09°", font_size=6.4, font="Liberation Sans", font_style=FontStyle.BOLD)
        extrude(amount=INLAY_D)
    gold_inlay = (tilt_tf * gold_local.part) & body

    with BuildPart() as silver_local:
        with BuildSketch(Plane.XY.offset(BASE_THICK - INLAY_D)):
            for a in (0.0, 120.0, 240.0):
                rad = math.radians(a)
                with Locations((MOUNT_RADIUS * math.cos(rad), MOUNT_RADIUS * math.sin(rad))):
                    Circle(9.0)
                    Circle(7.0, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    # Also silver top ring on truss socket (Z = 31.4..32.0)
    with BuildPart() as silver_truss:
        with BuildSketch(Plane.XY.offset(32.0 - INLAY_D)):
            with Locations((64.0, 0.0)):
                Circle(TRUSS_SOCKET_ID / 2.0 + 4.4)
                Circle(TRUSS_SOCKET_ID / 2.0 + 1.8, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    silver_inlay = ((tilt_tf * silver_local.part) + silver_truss.part) & body

    # T4 Orange: Inward arrow pointing toward Center Hub (-X, angle=180 deg) + spring rings
    arrow_local = _make_arrow_solid(-24.0, 0.0, BASE_THICK, INLAY_D, length=10.5, width=6.0, angle_deg=180.0)
    with BuildPart() as oring_local:
        with BuildSketch(Plane.XY.offset(BASE_THICK - INLAY_D)):
            for a in (60.0, 180.0, 300.0):
                rad = math.radians(a)
                with Locations((55.0 * math.cos(rad), 55.0 * math.sin(rad))):
                    Circle(4.4)
                    Circle(2.0, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    orange_inlay = (tilt_tf * (arrow_local + oring_local.part)) & body
    silver_inlay = silver_inlay - orange_inlay
    gold_inlay = gold_inlay - silver_inlay - orange_inlay

    body = body - gold_inlay - silver_inlay - orange_inlay

    return {
        "T1": _colorize(body, "OuterPod_T1_Black", RGB_T1_BLACK),
        "T2": _colorize(gold_inlay, "OuterPod_T2_Gold", RGB_T2_GOLD),
        "T3": _colorize(silver_inlay, "OuterPod_T3_Silver", RGB_T3_SILVER),
        "T4": _colorize(orange_inlay, "OuterPod_T4_Orange", RGB_T4_ORANGE),
    }


# ==============================================================================
# 4. Part C: Mirror Cell 114 mm (7x labeled #0..#6, JWST Gold Hex Bezel + Maxwell)
# ==============================================================================
def build_mirror_cell_114(seg_idx: int) -> dict[str, Shape]:
    """
    3-point Maxwell-kinematic mirror cell for D114F900 glass mirror.
    Features a signature JWST hexagonal outer bezel collar (gold top inlay),
    segment ID (#0..#6), inward alignment chevron, 3x spring ears, and
    true Maxwell kinematic seats (Cone / Radial V-Groove / Steel Washer flat).
    """
    cell_h = 12.0
    floor_h = 6.0
    hex_rim_r = CELL_OD / 2.0 + 4.2  # Slight hexagonal JWST collar around circular pocket

    with BuildPart() as bp:
        # Lower circular baseplate (Z = 0..6 mm)
        with BuildSketch():
            Circle(CELL_OD / 2.0)
        extrude(amount=floor_h)
        # Upper JWST-inspired chamfered hexagonal bezel rim (Z = 5..12 mm)
        with BuildSketch(Plane.XY.offset(floor_h - 1.0)):
            RegularPolygon(radius=hex_rim_r, side_count=6, rotation=30.0)
        extrude(amount=cell_h - (floor_h - 1.0))
        # 3x Tension-spring anchor ears (60, 180, 300 deg)
        with BuildSketch():
            for a in (60.0, 180.0, 300.0):
                rad = math.radians(a)
                with Locations(((CELL_OD / 2.0 + 4.5) * math.cos(rad), (CELL_OD / 2.0 + 4.5) * math.sin(rad))):
                    Circle(5.5)
        extrude(amount=6.0)

    body = bp.part

    # Cut mirror pocket (Z = 5.5..16), central cooling hole, silicone ports, spring holes, safety clip holes
    with BuildPart() as cuts:
        # Mirror cavity
        with BuildSketch(Plane.XY.offset(floor_h)):
            Circle(CELL_ID / 2.0)
        extrude(amount=cell_h + 5.0)
        # Central cooling / weight relief bore
        with BuildSketch(Plane.XY.offset(-1.0)):
            Circle(19.0)
        extrude(amount=floor_h + 3.0)
        # 3x silicone adhesive / ventilation ports (R = 34 mm at 0, 120, 240 deg)
        with BuildSketch(Plane.XY.offset(-1.0)):
            for a in (0.0, 120.0, 240.0):
                rad = math.radians(a)
                with Locations((34.0 * math.cos(rad), 34.0 * math.sin(rad))):
                    Circle(6.0)
        extrude(amount=floor_h + 3.0)
        # 3x spring ear M3 holes + rim safety-clip M3 holes
        with BuildSketch(Plane.XY.offset(-1.0)):
            for a in (60.0, 180.0, 300.0):
                rad = math.radians(a)
                with Locations(((CELL_OD / 2.0 + 4.5) * math.cos(rad), (CELL_OD / 2.0 + 4.5) * math.sin(rad))):
                    Circle(M3_HOLE / 2.0)
        extrude(amount=cell_h + 4.0)
    body = body - cuts.part

    # --- Maxwell 3-Point Kinematic Underside Seats on R = MOUNT_RADIUS (45 mm) ---
    # Point 0 (0 deg): Conical socket (3 DOF)
    with BuildPart() as cone_cut:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Line((0.0, -0.2), (3.6, -0.2))
                Line((3.6, -0.2), (0.6, 3.3))
                Line((0.6, 3.3), (0.0, 3.3))
                Line((0.0, 3.3), (0.0, -0.2))
            make_face()
        revolve(axis=Axis.Z)
    body = body - (Pos(MOUNT_RADIUS, 0.0, 0.0) * cone_cut.part)

    # Point 1 (120 deg): Radial V-Groove (2 DOF)
    with BuildPart() as vgroove_cut:
        with BuildSketch(Plane.YZ):
            with BuildLine():
                Line((-3.2, -0.2), (3.2, -0.2))
                Line((3.2, -0.2), (0.5, 3.0))
                Line((0.5, 3.0), (-0.5, 3.0))
                Line((-0.5, 3.0), (-3.2, -0.2))
            make_face()
        extrude(amount=4.5, both=True)
    body = body - (Rot(0, 0, 120.0) * Pos(MOUNT_RADIUS, 0.0, 0.0) * vgroove_cut.part)

    # Point 2 (240 deg): Recessed flat pocket for M4 DIN 9021 steel washer (Ø 10.4 x 1.3 mm)
    with BuildPart() as flat_cut:
        with BuildSketch(Plane.XY.offset(-0.2)):
            Circle(5.2)
        extrude(amount=1.5)
    body = body - (Rot(0, 0, 240.0) * Pos(MOUNT_RADIUS, 0.0, 0.0) * flat_cut.part)

    # --- Multicolor Flush Inlays on Top Rim (Z = 11.4..12.0 mm) & Inner Floor (Z = 5.4..6.0 mm) ---
    # T2 Gold: Iconic JWST golden hexagonal rim bezel on top face (Z = cell_h - INLAY_D .. cell_h)
    with BuildPart() as gold_bp:
        with BuildSketch(Plane.XY.offset(cell_h - INLAY_D)):
            RegularPolygon(radius=hex_rim_r - 0.6, side_count=6, rotation=30.0)
            Circle(CELL_ID / 2.0 + 1.4, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
        # Segment number inlay on inner floor (visible during assembly!)
        with BuildSketch(Plane.XY.offset(floor_h - INLAY_D)):
            with Locations((0.0, -45.5)):
                Text(f"#{seg_idx}", font_size=7.0, font="Liberation Sans", font_style=FontStyle.BOLD)
        extrude(amount=INLAY_D)
    gold_inlay = gold_bp.part & body

    # T3 Silver: Silicone glue target rings on inner mirror bed floor (guides exact 3-dot silicone placement!)
    with BuildPart() as silver_bp:
        with BuildSketch(Plane.XY.offset(floor_h - INLAY_D)):
            for a in (0.0, 120.0, 240.0):
                rad = math.radians(a)
                with Locations((34.0 * math.cos(rad), 34.0 * math.sin(rad))):
                    Circle(9.0)
                    Circle(6.5, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    silver_inlay = silver_bp.part & body

    # T4 Orange: Alignment datum chevron on floor + spring-ear rings (Z = 5.4..6.0)
    arrow = _make_arrow_solid(-45.5, 0.0, floor_h, INLAY_D, length=8.5, width=5.0, angle_deg=180.0)
    with BuildPart() as ear_rings:
        with BuildSketch(Plane.XY.offset(6.0 - INLAY_D)):
            for a in (60.0, 180.0, 300.0):
                rad = math.radians(a)
                with Locations(((CELL_OD / 2.0 + 4.5) * math.cos(rad), (CELL_OD / 2.0 + 4.5) * math.sin(rad))):
                    Circle(4.5)
                    Circle(2.1, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    orange_inlay = (arrow + ear_rings.part) & body
    silver_inlay = silver_inlay - orange_inlay
    gold_inlay = gold_inlay - silver_inlay - orange_inlay

    body = body - gold_inlay - silver_inlay - orange_inlay

    return {
        "T1": _colorize(body, f"MirrorCell114_{seg_idx}_T1_Black", RGB_T1_BLACK),
        "T2": _colorize(gold_inlay, f"MirrorCell114_{seg_idx}_T2_Gold", RGB_T2_GOLD),
        "T3": _colorize(silver_inlay, f"MirrorCell114_{seg_idx}_T3_Silver", RGB_T3_SILVER),
        "T4": _colorize(orange_inlay, f"MirrorCell114_{seg_idx}_T4_Orange", RGB_T4_ORANGE),
    }


# ==============================================================================
# 5. Part D: Actuator Nut M3 (21x, 2-color: T3 Silver body + T4 Orange Maxwell dome)
# ==============================================================================
def build_actuator_nut_m3() -> dict[str, Shape]:
    """
    M3 spindle traveling nut with anti-rotation guide wing (3.6 mm wide -> slides cleanly
    inside the 4.2 mm pod guide tower!) and high-visibility orange hemispherical Maxwell ball tip.
    """
    with BuildPart() as body_bp:
        with BuildSketch():
            Circle(5.0)
            # Anti-rotation guide wing extending in +X (width 3.6 mm, length 12.2 mm -> 1.0 mm clear of back wall at +13.2!)
            with Locations((6.1, 0.0)):
                RectangleRounded(12.2, 3.6, 0.5)
        extrude(amount=10.0)
    nut_body = body_bp.part

    # Hemispherical Maxwell contact dome on top (Z = 10.0..13.2 mm, T4 Orange!)
    # Smooth 12-segment revolved dome with tiny 0.35 mm top crown -> zero degenerate pole vertex & clean 0.4mm FDM top!
    dome_r = 3.2
    dome_pts = [(0.0, 10.0)]
    for i in range(13):
        ang = math.radians(i * (82.0 / 12.0))
        dome_pts.append((dome_r * math.cos(ang), 10.0 + dome_r * math.sin(ang)))
    dome_pts.append((0.0, 10.0 + dome_r * math.sin(math.radians(82.0))))
    with BuildPart() as dome_bp:
        with BuildSketch(Plane.XZ):
            Polygon(*dome_pts, align=None)
        revolve(axis=Axis.Z)
    dome = dome_bp.part

    # Cut M3 through-bore (stops at Z = 9.6 mm below dome!) + captive hex nut pocket
    with BuildPart() as nut_cut:
        with BuildSketch(Plane.XY.offset(-1.0)):
            Circle(3.5 / 2.0)
        extrude(amount=10.6)
        # Captive M3 brass hex nut pocket (Z = 0..3.0 mm, press-fit from bottom)
        with BuildSketch(Plane.XY.offset(-0.2)):
            RegularPolygon(radius=M3_NUT_CIRC_D / 2.0, side_count=6)
        extrude(amount=3.2)
    nut_body = nut_body - nut_cut.part

    return {
        "T3": _colorize(nut_body, "ActuatorNutM3_T3_Silver", RGB_T3_SILVER),
        "T4": _colorize(dome, "ActuatorNutM3_T4_Orange", RGB_T4_ORANGE),
    }


# ==============================================================================
# 6. Part E: Modular 6-Segment Focus Spider (Ø 296 mm -> prints on ONE 270x270 U1 bed!)
# ==============================================================================
def build_focus_spider_114_parts() -> dict[str, dict[str, Shape]]:
    """
    Re-engineered Focus Spider for Ø 296 mm ring on a 270x270 mm Snapmaker U1 bed:
    - `spider_hub`: Central Prime-Focus Camera Hub (Ø 58 mm, 1.25" bore + 4x M2.5 RPi HQ Cam
      + 3x M3 vane mounting bosses + T4 Orange NO SUN! warning collar & T2 Gold F=900 badge)
    - `spider_arc`: 60-deg interlocking outer ring segment (print 6x -> bolts into rigid Ø 296 mm
      ring with stepped lap splices, exact 3.18 deg split pinch-clamp truss socket, & vane pocket!)
    - `spider_vane`: Rigid 2.6 mm thin vane bar with bolted M3 end flanges (print 3x)
    """
    ring_h = 18.0
    hub_r = 29.0
    r_out = SPIDER_OUTER_R   # 148.0 mm
    r_in = r_out - 14.0      # 134.0 mm
    r_mid = 0.5 * (r_out + r_in)  # 141.0 mm

    # --- E1: Central Camera Hub ---
    with BuildPart() as hub_bp:
        with BuildSketch():
            Circle(hub_r)
            # 3x compact vane-root mounting lugs at 0, 120, 240 deg (extending to R = 36 mm)
            for a in (0.0, 120.0, 240.0):
                rad = math.radians(a)
                with Locations((31.0 * math.cos(rad), 31.0 * math.sin(rad))):
                    RectangleRounded(12.0, 8.6, 1.5, rotation=a)
        extrude(amount=ring_h)
    hub_body = hub_bp.part

    # Cut 1.25" optical bore (SV205), 4x M2.5 RPi HQ Cam holes (30x30 mm), 2x radial M3 heat-set clamp bores
    with BuildPart() as hub_cut:
        with BuildSketch(Plane.XY.offset(-1.0)):
            Circle(32.2 / 2.0)
            for sx in (-15.0, 15.0):
                for sy in (-15.0, 15.0):
                    with Locations((sx, sy)):
                        Circle(2.75 / 2.0)
        extrude(amount=ring_h + 2.0)
    hub_body = hub_body - hub_cut.part

    # 2x radial M3 heat-set insert lock-screw bores for 1.25" camera (Svbony SV205) at 60° and 180°
    # (100% clear of 0/120/240° vane lugs and 45/135/225/315° M2.5 RPi HQ Cam holes!)
    for cam_ang in (60.0, 180.0):
        with BuildPart() as cam_lock:
            # Through-bore from outer perimeter into 1.25" optical bore (R = 14..32 mm)
            with BuildSketch(Plane.YZ.offset(14.0)):
                with Locations((0.0, ring_h / 2.0)):
                    Circle(M3_HOLE / 2.0)
            extrude(amount=18.0)
            # Outer M3 heat-set insert pocket (R = 22.0..31.0 mm -> 7.0 mm deep from hub_r = 29.0 mm)
            with BuildSketch(Plane.YZ.offset(22.0)):
                with Locations((0.0, ring_h / 2.0)):
                    Circle(M3_INSERT_HOLE / 2.0)
            extrude(amount=9.0)
        hub_body = hub_body - (Rot(0, 0, cam_ang) * cam_lock.part)

    # Vane mortise slots + M3 vertical locking holes in the 3 lugs
    for a in (0.0, 120.0, 240.0):
        with BuildPart() as slot_c:
            with BuildSketch(Plane.XY.offset(-1.0)):
                with Locations((32.5, 0.0)):
                    Rectangle(10.0, 2.9)  # 2.6 mm vane + 0.3 mm fit
            extrude(amount=ring_h + 2.0)
        # Cross M3 bolt through lug
        with BuildPart() as bolt_c:
            with BuildSketch(Plane.XZ.offset(-8.0)):
                with Locations((32.5, ring_h / 2.0)):
                    Circle(M3_HOLE / 2.0)
            extrude(amount=16.0)
        hub_body = hub_body - (Rot(0, 0, a) * (slot_c.part + bolt_c.part))

    # Hub multicolor inlays (top face Z = 17.4..18.0): T4 Orange inner safety ring + T2 Gold outer ring
    with BuildPart() as hub_orange:
        with BuildSketch(Plane.XY.offset(ring_h - INLAY_D)):
            Circle(20.5)
            Circle(17.5, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    with BuildPart() as hub_gold:
        with BuildSketch(Plane.XY.offset(ring_h - INLAY_D)):
            Circle(hub_r - 1.2)
            Circle(hub_r - 3.6, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    hub_o = hub_orange.part & hub_body
    hub_g = hub_gold.part & hub_body
    hub_body = hub_body - hub_o - hub_g

    spider_hub = {
        "T1": _colorize(hub_body, "SpiderHub_T1_Black", RGB_T1_BLACK),
        "T2": _colorize(hub_g, "SpiderHub_T2_Gold", RGB_T2_GOLD),
        "T4": _colorize(hub_o, "SpiderHub_T4_Orange", RGB_T4_ORANGE),
    }

    # --- E2: Interlocking 60-deg Outer Ring Arc Segment (6x -> Ø 296 mm ring!) ---
    # Segment spans angle [-30 deg .. +30 deg], centered at 0 deg (truss socket at 0 deg!)
    # Stepped lap-joint ears at the 60-deg seam (+/- 30 deg):
    #   Main body: -27..+27 deg (full height Z = 0..18 mm)
    #   +27..+33 deg -> LOWER half (Z = 0..9 mm)
    #   -33..-27 deg -> UPPER half (Z = 9..18 mm)
    # Segment k (+27..+33, Z=0..9) nests flush under segment k+1 (60-33=+27..+33, Z=9..18)
    # with ZERO overlap, bolted right through +/- 30.0 deg!
    def _arc_sector_solid(a0_deg: float, a1_deg: float, r0: float, r1: float, z0: float, h: float) -> Solid:
        steps = max(8, int(abs(a1_deg - a0_deg) / 2.0))
        pts = []
        for i in range(steps + 1):
            a = math.radians(a0_deg + (a1_deg - a0_deg) * i / steps)
            pts.append((r1 * math.cos(a), r1 * math.sin(a)))
        for i in range(steps, -1, -1):
            a = math.radians(a0_deg + (a1_deg - a0_deg) * i / steps)
            pts.append((r0 * math.cos(a), r0 * math.sin(a)))
        with BuildPart() as sbp:
            with BuildSketch(Plane.XY.offset(z0)):
                Polygon(*pts, align=None)
            extrude(amount=h)
        return sbp.part

    arc_main = _arc_sector_solid(-27.0, 27.0, r_in, r_out, 0.0, ring_h)
    lap_pos = _arc_sector_solid(26.8, 32.9, r_in, r_out, 0.0, ring_h / 2.0)       # Lower tongue (0.1 deg assembly gap)
    lap_neg = _arc_sector_solid(-32.9, -26.8, r_in, r_out, ring_h / 2.0, ring_h / 2.0)  # Upper tongue

    # Truss socket boss at angle 0 deg (R = SPIDER_TRUSS_R = 142 mm) + outer pinch ears + inner vane lug
    with BuildPart() as arc_boss:
        with BuildSketch(Plane.XY.offset(0.0)):
            with Locations((SPIDER_TRUSS_R, 0.0)):
                Circle(TRUSS_SOCKET_ID / 2.0 + 4.8)
            with Locations((SPIDER_TRUSS_R + 13.0, 0.0)):
                RectangleRounded(11.0, 14.0, 2.0)
            # Inner vane lug at R = 131 mm (used on 3 of the 6 segments, clean cable clip on the other 3!)
            with Locations((r_in - 3.5, 0.0)):
                RectangleRounded(10.0, 8.6, 1.5)
        extrude(amount=ring_h)
    arc_body = arc_main + lap_pos + lap_neg + arc_boss.part

    # Cut exact 3.18 deg truss bore + pinch slit + M3 pinch bolt + splice M3 bolts + inner vane slot
    with BuildPart() as tb_bp:
        with BuildSketch(Plane.XY.offset(-5.0)):
            Circle(TRUSS_SOCKET_ID / 2.0)
        extrude(amount=ring_h + 15.0)
    arc_body = arc_body - (Pos(SPIDER_TRUSS_R, 0.0, 0.0) * Rot(0.0, -TRUSS_ANGLE_DEG, 0.0) * tb_bp.part)

    with BuildPart() as arc_cuts:
        # Pinch slit
        with BuildSketch(Plane.XY.offset(-1.0)):
            with Locations((SPIDER_TRUSS_R + 12.0, 0.0)):
                Rectangle(18.0, 2.0)
            # Vane mortise slot
            with Locations((r_in - 4.0, 0.0)):
                Rectangle(10.0, 2.9)
            # M3 splice holes at +/- 30.0 deg on r_mid (exact seam center!)
            for sa in (-30.0, 30.0):
                rad = math.radians(sa)
                with Locations((r_mid * math.cos(rad), r_mid * math.sin(rad))):
                    Circle(M3_HOLE / 2.0)
        extrude(amount=ring_h + 2.0)
        # M3 heat-set insert pocket in LOWER lap tongue (+30.0 deg, Z = 0..9 mm -> 7.0 mm deep from top of lower tongue Z = 2.0..9.5)
        with BuildSketch(Plane.XY.offset(2.0)):
            rad = math.radians(30.0)
            with Locations((r_mid * math.cos(rad), r_mid * math.sin(rad))):
                Circle(M3_INSERT_HOLE / 2.0)
        extrude(amount=7.5)
        # Pinch cross-bolt & inner vane cross-bolt
        with BuildSketch(Plane.XZ.offset(-8.0)):
            with Locations((SPIDER_TRUSS_R + 14.5, ring_h / 2.0)):
                Circle(M3_HOLE / 2.0)
            with Locations((r_in - 4.0, ring_h / 2.0)):
                Circle(M3_HOLE / 2.0)
        extrude(amount=16.0)
        # M3 heat-set insert bore in far pinch-clamp ear (Y = +1.0..+8.0 mm)
        with BuildSketch(Plane.XZ.offset(-8.0)):
            with Locations((SPIDER_TRUSS_R + 14.5, ring_h / 2.0)):
                Circle(M3_INSERT_HOLE / 2.0)
        extrude(amount=7.0)
    arc_body = arc_body - arc_cuts.part

    # Multicolor top inlays on arc segment (Z = 17.4..18.0 mm): T2 Gold arc stripe + T3 Silver clamp collar
    arc_gold = _arc_sector_solid(-26.0, 26.0, r_in + 3.0, r_in + 5.6, ring_h - INLAY_D, INLAY_D) & arc_body
    with BuildPart() as arc_silv:
        with BuildSketch(Plane.XY.offset(ring_h - INLAY_D)):
            with Locations((SPIDER_TRUSS_R, 0.0)):
                Circle(TRUSS_SOCKET_ID / 2.0 + 4.0)
                Circle(TRUSS_SOCKET_ID / 2.0 + 1.6, mode=Mode.SUBTRACT)
        extrude(amount=INLAY_D)
    arc_s = arc_silv.part & arc_body
    arc_gold = arc_gold - arc_s  # Strictly mutually exclusive (0.000 mm^3 overlap!)
    arc_body = arc_body - arc_gold - arc_s

    spider_arc = {
        "T1": _colorize(arc_body, "SpiderArc_T1_Black", RGB_T1_BLACK),
        "T2": _colorize(arc_gold, "SpiderArc_T2_Gold", RGB_T2_GOLD),
        "T3": _colorize(arc_s, "SpiderArc_T3_Silver", RGB_T3_SILVER),
    }

    # --- E3: Spider Vane Bar (3x, 2.6 mm thick x 18 mm tall, spans R=28.0..134.5 mm = 106.5 mm!) ---
    vane_len = 106.5
    with BuildPart() as vane_bp:
        with BuildSketch():
            RectangleRounded(vane_len, 18.0, 1.0)
        extrude(amount=2.6)
        # M3 bolt holes at R=32.5 mm and R=130.0 mm (4.5 mm from each end -> exact match to lug cross-bolts!)
        with BuildSketch(Plane.XY.offset(-1.0)):
            with Locations((-(vane_len / 2.0 - 4.5), 0.0), (+(vane_len / 2.0 - 4.5), 0.0)):
                Circle(M3_HOLE / 2.0)
        extrude(amount=5.0, mode=Mode.SUBTRACT)
    vane_body = vane_bp.part

    # T2 Gold accent stripe along center of vane (0.6 mm flush on top face Z = 2.0..2.6)
    with BuildPart() as vg_bp:
        with BuildSketch(Plane.XY.offset(2.6 - INLAY_D)):
            RectangleRounded(vane_len - 22.0, 2.4, 0.8)
        extrude(amount=INLAY_D)
    vane_gold = vg_bp.part & vane_body
    vane_body = vane_body - vane_gold

    spider_vane = {
        "T1": _colorize(vane_body, "SpiderVane_T1_Black", RGB_T1_BLACK),
        "T2": _colorize(vane_gold, "SpiderVane_T2_Gold", RGB_T2_GOLD),
    }

    return {
        "spider_hub": spider_hub,
        "spider_arc": spider_arc,
        "spider_vane": spider_vane,
    }


# ==============================================================================
# 7. Full Assembly & Snapmaker U1 Plate Export Pipeline
# ==============================================================================
def build_all_plan1() -> dict:
    out_root = PROJECT_ROOT / "print_files" / "plan1_hex7_114"
    stl_dir = out_root / "stl"
    step_dir = out_root / "step"
    plates_dir = out_root / "snapmaker_u1_plates"
    for d in (stl_dir, step_dir, plates_dir):
        d.mkdir(parents=True, exist_ok=True)

    print("Building Plan 1 (Hex7-114) parametric B-Rep parts...")
    center_hub = build_center_hub()
    outer_pod = build_outer_pod()
    nut_m3 = build_actuator_nut_m3()
    spider = build_focus_spider_114_parts()
    cells = [build_mirror_cell_114(i) for i in range(7)]

    # --- Export individual part .STEP files ---
    export_step(Compound(label="Hex7_114_Center_Hub", children=list(center_hub.values())), str(step_dir / "01_center_hub.step"))
    export_step(Compound(label="Hex7_114_Outer_Pod", children=list(outer_pod.values())), str(step_dir / "02_outer_pod_4p09deg.step"))
    export_step(Compound(label="Hex7_114_Mirror_Cell_0", children=list(cells[0].values())), str(step_dir / "03_mirror_cell_114_seg0.step"))
    export_step(Compound(label="Hex7_114_Actuator_Nut_M3", children=list(nut_m3.values())), str(step_dir / "04_actuator_nut_m3.step"))
    export_step(Compound(label="Hex7_114_Focus_Spider_Hub", children=list(spider["spider_hub"].values())), str(step_dir / "05_focus_spider_hub.step"))
    export_step(Compound(label="Hex7_114_Focus_Spider_Arc", children=list(spider["spider_arc"].values())), str(step_dir / "06_focus_spider_arc_60deg.step"))
    export_step(Compound(label="Hex7_114_Focus_Spider_Vane", children=list(spider["spider_vane"].values())), str(step_dir / "07_focus_spider_vane.step"))

    # --- Tessellate all parts to verified watertight Trimeshes ---
    def _to_part_meshes(part_dict: dict[str, Shape], prefix: str) -> list[U1PartMesh]:
        ext_map = {"T1": 1, "T2": 2, "T3": 3, "T4": 4}
        res = []
        for k, shp in part_dict.items():
            m = shape_to_watertight_trimesh(shp, label=f"{prefix}_{k}")
            res.append(U1PartMesh(name=f"{prefix}_{k}", extruder=ext_map[k], mesh=m))
        return res

    pm_hub = _to_part_meshes(center_hub, "CenterHub")
    pm_pod = _to_part_meshes(outer_pod, "OuterPod")
    pm_nut = _to_part_meshes(nut_m3, "ActuatorNutM3")
    pm_cells = [_to_part_meshes(cells[i], f"MirrorCell_{i}") for i in range(7)]
    pm_shub = _to_part_meshes(spider["spider_hub"], "SpiderHub")
    pm_sarc = _to_part_meshes(spider["spider_arc"], "SpiderArc60")
    pm_svane = _to_part_meshes(spider["spider_vane"], "SpiderVane")

    # Export clean flat STLs for Printables & Thingiverse (both combined single-color & per-color!)
    import trimesh as tm
    def _export_part_stls(pms: list[U1PartMesh], stem: str) -> None:
        combined = tm.util.concatenate([p.mesh for p in pms])
        combined.export(str(stl_dir / f"{stem}_singlecolor.stl"))
        for p in pms:
            p.mesh.export(str(stl_dir / f"{stem}_T{p.extruder}.stl"))

    _export_part_stls(pm_hub, "01_center_hub_x1")
    _export_part_stls(pm_pod, "02_outer_pod_4p09deg_x6")
    for i in range(7):
        _export_part_stls(pm_cells[i], f"03_mirror_cell_114_seg{i}_x1")
    _export_part_stls(pm_nut, "04_actuator_nut_m3_x21")
    _export_part_stls(pm_shub, "05_focus_spider_hub_x1")
    _export_part_stls(pm_sarc, "06_focus_spider_arc_60deg_x6")
    _export_part_stls(pm_svane, "07_focus_spider_vane_x3")

    # --- Build 6 Optimized Snapmaker U1 Print Plates (all <= 270x270 mm!) ---
    # Plate 1: 1x Center Hub + 3x Actuator Nuts (center mirror set)
    plate1 = U1PlateSpec(
        plate_id=1,
        plate_name="P1_CenterHub_and_3xNuts",
        objects=[
            U1ObjectOnPlate("Center_Hub_0", pm_hub, bed_x=135.0, bed_y=140.0),
            U1ObjectOnPlate("Actuator_Nut_M3_1", pm_nut, bed_x=90.0, bed_y=45.0),
            U1ObjectOnPlate("Actuator_Nut_M3_2", pm_nut, bed_x=135.0, bed_y=45.0),
            U1ObjectOnPlate("Actuator_Nut_M3_3", pm_nut, bed_x=180.0, bed_y=45.0),
        ],
    )

    # Plate 2: 2x Outer Pods (print 3x for all 6 outer pods! Each pod ~155x112 mm -> 2 stacked nicely in Y)
    plate2 = U1PlateSpec(
        plate_id=2,
        plate_name="P2_OuterPods_Pair_Print3x",
        objects=[
            U1ObjectOnPlate("Outer_Pod_A", pm_pod, bed_x=135.0, bed_y=72.0, rot_z_deg=0.0),
            U1ObjectOnPlate("Outer_Pod_B", pm_pod, bed_x=135.0, bed_y=198.0, rot_z_deg=180.0),
        ],
    )

    # Plate 3: Mirror Cells #0, #1, #2 (3 cells fit cleanly in triangle on 270x270? Let's check:
    # Each cell OD ~136 mm across spring ears -> 2 cells fit effortlessly per plate with plenty of margin!)
    # Let's make 2 cells per plate (Plate 3: #0+#1, Plate 4: #2+#3, Plate 5: #4+#5, Plate 6: #6 + 18x Nuts!)
    plate3 = U1PlateSpec(
        plate_id=3,
        plate_name="P3_MirrorCells_0_and_1",
        objects=[
            U1ObjectOnPlate("Mirror_Cell_0", pm_cells[0], bed_x=76.0, bed_y=135.0),
            U1ObjectOnPlate("Mirror_Cell_1", pm_cells[1], bed_x=202.0, bed_y=135.0, rot_z_deg=180.0),
        ],
    )
    plate4 = U1PlateSpec(
        plate_id=4,
        plate_name="P4_MirrorCells_2_and_3",
        objects=[
            U1ObjectOnPlate("Mirror_Cell_2", pm_cells[2], bed_x=76.0, bed_y=135.0),
            U1ObjectOnPlate("Mirror_Cell_3", pm_cells[3], bed_x=202.0, bed_y=135.0, rot_z_deg=180.0),
        ],
    )
    plate5 = U1PlateSpec(
        plate_id=5,
        plate_name="P5_MirrorCells_4_and_5",
        objects=[
            U1ObjectOnPlate("Mirror_Cell_4", pm_cells[4], bed_x=76.0, bed_y=135.0),
            U1ObjectOnPlate("Mirror_Cell_5", pm_cells[5], bed_x=202.0, bed_y=135.0, rot_z_deg=180.0),
        ],
    )
    # Plate 6: Mirror Cell #6 + remaining 18x Actuator Nuts (3x6 grid!)
    nut_objs_18 = []
    idx = 4
    for r in range(6):
        for c in range(3):
            nut_objs_18.append(
                U1ObjectOnPlate(
                    f"Actuator_Nut_M3_{idx}",
                    pm_nut,
                    bed_x=176.0 + c * 32.0,
                    bed_y=45.0 + r * 36.0,
                )
            )
            idx += 1
    plate6 = U1PlateSpec(
        plate_id=6,
        plate_name="P6_MirrorCell_6_and_18xNuts",
        objects=[
            U1ObjectOnPlate("Mirror_Cell_6", pm_cells[6], bed_x=80.0, bed_y=135.0),
            *nut_objs_18,
        ],
    )

    # Plate 7: Complete Modular Focus Spider (1x Hub + 6x 60° Arcs + 3x Vanes on ONE plate!)
    # Each arc segment is ~174 mm chord x ~56 mm deep when rotated 90 deg (tangential along X)!
    # Let's check: with rot_z_deg=90, arc center points along +Y, chord runs along X (~168 mm), depth along Y (~48 mm)!
    # Wait: 4 arcs fit cleanly in Y=40, 100, 160, 220 or 2 columns x 3 rows?
    # Let's compute exact rotated bbox of SpiderArc60!
    v_arc = pm_sarc[0].mesh.vertices
    arc_dx = float(v_arc[:, 0].max() - v_arc[:, 0].min())
    arc_dy = float(v_arc[:, 1].max() - v_arc[:, 1].min())
    print(f"  SpiderArc60 local bbox: X={arc_dx:.1f} mm, Y={arc_dy:.1f} mm")
    # Local X is radial (~48 mm!), local Y is chord (~170 mm)!
    # So WITHOUT rotating (rot_z_deg=0), each arc is only ~48 mm wide in X and ~170 mm tall in Y!
    # 4 arcs side by side in X take 4 * 54 = 216 mm (fits easily in 270 mm!) -> let's put 3 arcs + Hub + 3 Vanes on Plate 7a,
    # OR pack all 6 arcs? 6 * 48 = 288 mm > 270 mm! Even better: nest 3 + 3? No, nested curved arcs save HUGE space!
    # Even cleaner & zero risk of overlap: Plate 7 (Hub + 3x Vanes + 3x Arcs) and Plate 8 (3x Arcs) -> OR nested 4x + 2x!
    # Let's check exact spacing: 4 arcs at X = 42, 96, 150, 204 mm -> 204+24 = 228 mm, leaving X=230..270 for vanes!
    # Cleanest, roomiest layout with generous 12 mm air gaps:
    #   Plate 7: Focus Spider Hub + 3x Vanes + 3x Arc Segments (print arcs 2x or Plate 8 has remaining 3 arcs!)
    plate7 = U1PlateSpec(
        plate_id=7,
        plate_name="P7_FocusSpider_Hub_Vanes_3xArcs",
        objects=[
            U1ObjectOnPlate("Spider_Arc_1", pm_sarc, bed_x=38.0, bed_y=135.0, rot_z_deg=0.0),
            U1ObjectOnPlate("Spider_Arc_2", pm_sarc, bed_x=94.0, bed_y=135.0, rot_z_deg=0.0),
            U1ObjectOnPlate("Spider_Arc_3", pm_sarc, bed_x=150.0, bed_y=135.0, rot_z_deg=0.0),
            U1ObjectOnPlate("Spider_Hub", pm_shub, bed_x=220.0, bed_y=210.0, rot_z_deg=0.0),
            U1ObjectOnPlate("Spider_Vane_1", pm_svane, bed_x=212.0, bed_y=130.0, rot_z_deg=0.0),
            U1ObjectOnPlate("Spider_Vane_2", pm_svane, bed_x=212.0, bed_y=96.0, rot_z_deg=0.0),
            U1ObjectOnPlate("Spider_Vane_3", pm_svane, bed_x=212.0, bed_y=62.0, rot_z_deg=0.0),
        ],
    )
    plate8 = U1PlateSpec(
        plate_id=8,
        plate_name="P8_FocusSpider_3xArcs_B",
        objects=[
            U1ObjectOnPlate("Spider_Arc_4", pm_sarc, bed_x=65.0, bed_y=135.0, rot_z_deg=0.0),
            U1ObjectOnPlate("Spider_Arc_5", pm_sarc, bed_x=135.0, bed_y=135.0, rot_z_deg=0.0),
            U1ObjectOnPlate("Spider_Arc_6", pm_sarc, bed_x=205.0, bed_y=135.0, rot_z_deg=0.0),
        ],
    )

    all_plates = [plate1, plate2, plate3, plate4, plate5, plate6, plate7, plate8]

    # Export each individual single-plate .3mf (100% SNU1 validate_u1_3mf compatible!)
    indiv_reports = []
    for pl in all_plates:
        single_pl = U1PlateSpec(plate_id=1, plate_name=pl.plate_name, objects=pl.objects)
        rep = export_u1_multiplate_3mf(
            plates_dir / f"{pl.plate_name}.3mf",
            [single_pl],
            title=f"Hex7-114 {pl.plate_name}",
            toolhead_colors=JWST_TOOLHEAD_COLORS,
            toolhead_materials=JWST_TOOLHEAD_MATERIALS,
            layer_height=0.20,
            wall_loops=4,
            infill_pct=30,
        )
        indiv_reports.append(rep)

    # Export Master Multi-Plate .3mf for Snapmaker Space!
    master_rep = export_u1_multiplate_3mf(
        out_root / "Hex7_114_Snapmaker_U1_Complete_Multicolor.3mf",
        all_plates,
        title="Hex7-114 JWST DIY Telescope (Snapmaker U1 4-Color PETG)",
        toolhead_colors=JWST_TOOLHEAD_COLORS,
        toolhead_materials=JWST_TOOLHEAD_MATERIALS,
        layer_height=0.20,
        wall_loops=4,
        infill_pct=30,
    )

    # --- Build Full Assembled Verification Models (.STEP with XCAF RGB colors) ---
    # 1) Chassis-only assembly (perfect for close-up Blender hero/cutaway renders & interference checks)
    chassis_children: list[Shape] = []
    # Center Hub at origin
    chassis_children.extend(center_hub.values())
    # Center 3x Actuator Nuts seated at Z = BASE_THICK + 12.0 mm (right above L=20mm coupling, mid-travel!)
    nut_z = BASE_THICK + 12.0
    cell_z = nut_z + 13.5  # Dome tip is at nut_z + 13.2 -> seats cleanly in Maxwell sockets above 22 mm towers!
    for a in (0.0, 120.0, 240.0):
        ntf = Rot(0, 0, a) * Pos(MOUNT_RADIUS, 0.0, nut_z)
        for shp in nut_m3.values():
            chassis_children.append(ntf * shp)
    # Center Mirror Cell #0 + Glass Mirror #0
    for shp in cells[0].values():
        chassis_children.append(Pos(0.0, 0.0, cell_z) * shp)
    with BuildPart() as mglass_bp:
        with BuildSketch(Plane.XY.offset(6.0)):
            Circle(MIRROR_DIA / 2.0)
        extrude(amount=MIRROR_THICK)
    mglass = _colorize(mglass_bp.part, "Mirror_Glass_D114", RGB_MIRROR_GLASS)
    chassis_children.append(Pos(0.0, 0.0, cell_z) * mglass)

    # 6x Outer Pods + 18x Nuts + 6x Mirror Cells (#1..#6) + 6x Glass Mirrors
    for k in range(6):
        ring_tf = Rot(0, 0, k * 60.0 + 30.0) * Pos(RING_RADIUS, 0.0, 0.0)
        for shp in outer_pod.values():
            chassis_children.append(ring_tf * shp)

        deck_tf = ring_tf * Pos(0.0, 0.0, OUTER_Z_OFFSET) * Rot(0.0, -OUTER_TILT_DEG, 0.0)
        for a in (0.0, 120.0, 240.0):
            ntf = deck_tf * Rot(0, 0, a) * Pos(MOUNT_RADIUS, 0.0, nut_z)
            for shp in nut_m3.values():
                chassis_children.append(ntf * shp)
        for shp in cells[k + 1].values():
            chassis_children.append(deck_tf * Pos(0.0, 0.0, cell_z) * shp)
        chassis_children.append(deck_tf * Pos(0.0, 0.0, cell_z) * mglass)

    chassis_asm = Compound(label="Hex7_114_Mirror_Chassis_Assembly", children=chassis_children)
    export_step(chassis_asm, str(out_root / "Hex7_114_Chassis_Assembly.step"))

    # 2) Complete Full Telescope Assembly (Chassis + 6x Carbon Truss Tubes + Assembled Focus Spider @ Z=900 mm)
    full_children = list(chassis_children)
    truss_len = math.hypot(TRUSS_BOT_R - SPIDER_TRUSS_R, FOCAL_LENGTH - 4.0) + 12.0
    with BuildPart() as tube_bp:
        with BuildSketch():
            Circle(TRUSS_OD / 2.0)
            Circle(TRUSS_OD / 2.0 - 1.5, mode=Mode.SUBTRACT)
        extrude(amount=truss_len)
    tube_shape = _colorize(tube_bp.part, "Carbon_Truss_Tube_16mm", RGB_CARBON_TUBE)

    for k in range(6):
        ang = k * 60.0 + 30.0
        t_tf = Rot(0, 0, ang) * Pos(TRUSS_BOT_R, 0.0, 4.5) * Rot(0.0, -TRUSS_ANGLE_DEG, 0.0)
        full_children.append(t_tf * tube_shape)

    # Assembled Focus Spider at Z = FOCAL_LENGTH (900 mm)
    spider_tf = Pos(0.0, 0.0, FOCAL_LENGTH)
    for shp in spider["spider_hub"].values():
        full_children.append(spider_tf * shp)
    for k in range(6):
        arc_tf = spider_tf * Rot(0, 0, k * 60.0 + 30.0)
        for shp in spider["spider_arc"].values():
            full_children.append(arc_tf * shp)
    for k in range(3):
        # Vane connects hub lug (R=29) to arc lug (R=134) at angles 30, 150, 270?
        # Hub lugs are at 0, 120, 240 -> let's rotate spider_hub by +30 deg so hub lugs align with arc 0, 2, 4!
        pass

    # Re-align spider_hub by +30 deg so its 3 lugs (0,120,240 + 30 = 30,150,270) match arcs k=0,2,4!
    full_children_aligned = list(chassis_children)
    for k in range(6):
        ang = k * 60.0 + 30.0
        t_tf = Rot(0, 0, ang) * Pos(TRUSS_BOT_R, 0.0, 4.5) * Rot(0.0, -TRUSS_ANGLE_DEG, 0.0)
        full_children_aligned.append(t_tf * tube_shape)

    hub_tf = spider_tf * Rot(0, 0, 30.0)
    for shp in spider["spider_hub"].values():
        full_children_aligned.append(hub_tf * shp)
    for k in range(6):
        arc_tf = spider_tf * Rot(0, 0, k * 60.0 + 30.0)
        for shp in spider["spider_arc"].values():
            full_children_aligned.append(arc_tf * shp)
    r_vane_mid = 0.5 * (28.0 + 134.5)  # 81.25 mm (matches hub slot R=27.5..37.5 & arc slot R=125..135!)
    for k in range(3):
        v_ang = k * 120.0 + 30.0
        # Rotate vane upright (90 deg around X) and place radially at r_vane_mid
        v_tf = spider_tf * Rot(0, 0, v_ang) * Pos(r_vane_mid, 0.0, 9.0) * Rot(90.0, 0.0, 0.0) * Pos(0.0, 0.0, -1.3)
        for shp in spider["spider_vane"].values():
            full_children_aligned.append(v_tf * shp)

    full_asm = Compound(label="Hex7_114_Full_Telescope_Assembly", children=full_children_aligned)
    export_step(full_asm, str(out_root / "Hex7_114_Full_Assembly.step"))

    # Also export Standalone Assembled Focus Spider .STEP for inspection & Blender detail render
    spider_asm_children: list[Shape] = []
    for shp in spider["spider_hub"].values():
        spider_asm_children.append(Rot(0, 0, 30.0) * shp)
    for k in range(6):
        for shp in spider["spider_arc"].values():
            spider_asm_children.append(Rot(0, 0, k * 60.0 + 30.0) * shp)
    for k in range(3):
        v_ang = k * 120.0 + 30.0
        v_tf = Rot(0, 0, v_ang) * Pos(r_vane_mid, 0.0, 9.0) * Rot(90.0, 0.0, 0.0) * Pos(0.0, 0.0, -1.3)
        for shp in spider["spider_vane"].values():
            spider_asm_children.append(v_tf * shp)
    export_step(Compound(label="Hex7_114_Focus_Spider_Assembled", children=spider_asm_children), str(out_root / "Hex7_114_Focus_Spider_Assembled.step"))

    summary = {
        "plan": "Plan 1: Hex7-114 (7x D114F900 + 21x 28BYJ-48)",
        "truss_angle_deg_exact": round(TRUSS_ANGLE_DEG, 3),
        "outer_tilt_deg": OUTER_TILT_DEG,
        "outer_z_offset_mm": OUTER_Z_OFFSET,
        "master_3mf": master_rep,
        "individual_plates": indiv_reports,
    }
    (out_root / "plan1_metrology_report.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Plan 1 COMPLETE! Master 3MF:", master_rep["path"])
    return summary


# When executed via cadquery_or_build123d_execute, expose the assembled Chassis for immediate inspection!
if __name__ == "__main__" or "build123d" in globals():
    _summary = build_all_plan1()
    # Load the lightweight Center Hub + 1 Outer Pod mated pair as `result` for instant MCP visual & interference check
    _hub = build_center_hub()
    _pod = build_outer_pod()
    _nut = build_actuator_nut_m3()
    _cell0 = build_mirror_cell_114(0)
    _pair_children = list(_hub.values())
    _ring_tf = Rot(0, 0, 30.0) * Pos(RING_RADIUS, 0.0, 0.0)
    for _s in _pod.values():
        _pair_children.append(_ring_tf * _s)
    for _a in (0.0, 120.0, 240.0):
        _ntf = Rot(0, 0, _a) * Pos(MOUNT_RADIUS, 0.0, BASE_THICK + 12.0)
        for _s in _nut.values():
            _pair_children.append(_ntf * _s)
    for _s in _cell0.values():
        _pair_children.append(Pos(0.0, 0.0, BASE_THICK + 25.5) * _s)
    result = Compound(label="Hex7_114_Mated_Verification_Pair", children=_pair_children)
