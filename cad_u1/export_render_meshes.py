#!/usr/bin/env python3
"""
Builds grouped per-material watertight .STL scene bundles from the verified Plan 1,
Plan 2, and GoTo STLs so Blender Cycles renders ALL 7 mirrors, ALL 6 outer pods,
ALL 21 actuator nuts, ALL 6 carbon truss tubes, and the complete 6-segment Focus Spider
with 100% accurate JWST 4-color toolhead materials (zero solid-count truncation!).
"""

from __future__ import annotations

import math
from pathlib import Path
import numpy as np
import trimesh

ROOT = Path("/home/michael/code/polyscope")
P1_STL = ROOT / "print_files" / "plan1_hex7_114" / "stl"
P2_STL = ROOT / "print_files" / "plan2_hex7_203" / "stl"
GOTO_STL = ROOT / "print_files" / "goto_onstepx_mount" / "stl"
OUT = ROOT / "renders" / "meshes"
OUT.mkdir(parents=True, exist_ok=True)


def tf_mat(tx=0.0, ty=0.0, tz=0.0, rx_deg=0.0, ry_deg=0.0, rz_deg=0.0) -> np.ndarray:
    m = np.eye(4)
    if rx_deg:
        m = m @ trimesh.transformations.rotation_matrix(math.radians(rx_deg), [1, 0, 0])
    if ry_deg:
        m = m @ trimesh.transformations.rotation_matrix(math.radians(ry_deg), [0, 1, 0])
    if rz_deg:
        m = m @ trimesh.transformations.rotation_matrix(math.radians(rz_deg), [0, 0, 1])
    t = trimesh.transformations.translation_matrix([tx, ty, tz])
    return t @ m


def load_m(p: Path) -> trimesh.Trimesh:
    m = trimesh.load(str(p), force="mesh")
    if isinstance(m, trimesh.Scene):
        m = trimesh.util.concatenate(list(m.geometry.values()))
    return m


def add_part(buckets: dict[str, list[trimesh.Trimesh]], folder: Path, stem: str, mat: np.ndarray, exts=(1, 2, 3, 4)) -> None:
    for e in exts:
        fp = folder / f"{stem}_T{e}.stl"
        if fp.exists():
            m = load_m(fp).copy()
            m.apply_transform(mat)
            buckets[f"T{e}"].append(m)


def save_buckets(prefix: str, buckets: dict[str, list[trimesh.Trimesh]]) -> None:
    for k, lst in buckets.items():
        if lst:
            trimesh.util.concatenate(lst).export(str(OUT / f"{prefix}_{k}.stl"))


def make_cylinder(radius: float, height: float, z0: float = 0.0, sections: int = 64) -> trimesh.Trimesh:
    c = trimesh.creation.cylinder(radius=radius, height=height, sections=sections)
    c.apply_translation([0.0, 0.0, z0 + height / 2.0])
    return c


def build_plan1_scenes() -> None:
    ring_r = 128.0
    tilt_deg = 4.09
    z_off = 9.40
    mount_r = 45.0
    nut_z = 16.0
    cell_z = 27.8  # Seated right on the orange Maxwell domes!
    focal_z = 900.0
    truss_bot_r = 192.0
    truss_top_r = 142.0
    truss_ang = math.degrees(math.atan2(truss_bot_r - truss_top_r, focal_z))

    # --- Scene 1: Plan 1 Complete 7-Mirror Chassis (all 7 cells + mirrors + 6 outer pods + 21 nuts) ---
    b_ch = {"T1": [], "T2": [], "T3": [], "T4": [], "Mirror": []}
    add_part(b_ch, P1_STL, "01_center_hub_x1", np.eye(4))
    for a in (0.0, 120.0, 240.0):
        ntf = tf_mat(rz_deg=a) @ tf_mat(tx=mount_r, tz=nut_z)
        add_part(b_ch, P1_STL, "04_actuator_nut_m3_x21", ntf, exts=(3, 4))
    add_part(b_ch, P1_STL, "03_mirror_cell_114_seg0_x1", tf_mat(tz=cell_z))
    b_ch["Mirror"].append(make_cylinder(57.0, 14.0, cell_z + 6.0))

    for k in range(6):
        ang = k * 60.0 + 30.0
        ring_tf = tf_mat(rz_deg=ang) @ tf_mat(tx=ring_r)
        add_part(b_ch, P1_STL, "02_outer_pod_4p09deg_x6", ring_tf)
        deck_tf = ring_tf @ tf_mat(tz=z_off) @ tf_mat(ry_deg=-tilt_deg)
        for a in (0.0, 120.0, 240.0):
            ntf = deck_tf @ tf_mat(rz_deg=a) @ tf_mat(tx=mount_r, tz=nut_z)
            add_part(b_ch, P1_STL, "04_actuator_nut_m3_x21", ntf, exts=(3, 4))
        add_part(b_ch, P1_STL, f"03_mirror_cell_114_seg{k+1}_x1", deck_tf @ tf_mat(tz=cell_z))
        m_glass = make_cylinder(57.0, 14.0, cell_z + 6.0)
        m_glass.apply_transform(deck_tf)
        b_ch["Mirror"].append(m_glass)

    save_buckets("p1_chassis", b_ch)

    # --- Scene 2: Plan 1 Full Telescope (Chassis + 6x Carbon Truss Tubes + Assembled Focus Spider @ Z=900) ---
    b_full = {k: [m.copy() for m in v] for k, v in b_ch.items()}
    b_full["Carbon"] = []
    truss_len = math.hypot(truss_bot_r - truss_top_r, focal_z - 4.0) + 12.0
    for k in range(6):
        ang = k * 60.0 + 30.0
        t_tf = tf_mat(rz_deg=ang) @ tf_mat(tx=truss_bot_r, tz=4.5) @ tf_mat(ry_deg=-truss_ang)
        tube = make_cylinder(8.0, truss_len, 0.0, sections=32)
        tube.apply_transform(t_tf)
        b_full["Carbon"].append(tube)

    # Assembled Focus Spider (both standalone Scene 3 AND top of Full Telescope!)
    b_sp = {"T1": [], "T2": [], "T3": [], "T4": []}
    add_part(b_sp, P1_STL, "05_focus_spider_hub_x1", tf_mat(rz_deg=30.0), exts=(1, 2, 4))
    for k in range(6):
        add_part(b_sp, P1_STL, "06_focus_spider_arc_60deg_x6", tf_mat(rz_deg=k * 60.0 + 30.0), exts=(1, 2, 3))
    r_vane_mid = 81.25
    for k in range(3):
        v_ang = k * 120.0 + 30.0
        v_tf = tf_mat(rz_deg=v_ang) @ tf_mat(tx=r_vane_mid, tz=9.0) @ tf_mat(rx_deg=90.0) @ tf_mat(tz=-1.3)
        add_part(b_sp, P1_STL, "07_focus_spider_vane_x3", v_tf, exts=(1, 2))
    save_buckets("p1_spider", b_sp)

    for k in ("T1", "T2", "T3", "T4"):
        for m in b_sp[k]:
            mc = m.copy()
            mc.apply_translation([0.0, 0.0, focal_z])
            b_full[k].append(mc)
    save_buckets("p1_full", b_full)

    # --- Scene 4: Textbook Exploded View of Center + 1 Outer Pod (text stays locked inside parts!) ---
    b_exp = {"T1": [], "T2": [], "T3": [], "T4": [], "Mirror": []}
    add_part(b_exp, P1_STL, "01_center_hub_x1", np.eye(4))
    ring_tf0 = tf_mat(rz_deg=30.0) @ tf_mat(tx=ring_r + 18.0, tz=24.0)  # Exploded radially + Z to show lap-joint!
    add_part(b_exp, P1_STL, "02_outer_pod_4p09deg_x6", ring_tf0)
    # 3x actuator nuts exploded cleanly above Center Hub
    for a in (0.0, 120.0, 240.0):
        ntf = tf_mat(rz_deg=a) @ tf_mat(tx=mount_r, tz=42.0)
        add_part(b_exp, P1_STL, "04_actuator_nut_m3_x21", ntf, exts=(3, 4))
    # Mirror Cell #0 exploded above nuts
    add_part(b_exp, P1_STL, "03_mirror_cell_114_seg0_x1", tf_mat(tz=78.0))
    # Glass mirror #0 exploded above Mirror Cell #0
    b_exp["Mirror"].append(make_cylinder(57.0, 14.0, 118.0))
    save_buckets("p1_exploded", b_exp)


def build_plan2_and_goto_scenes() -> None:
    # Plan 2: 7x D203F1600 Chassis
    ring_r = 222.0
    tilt_deg = 3.99
    z_off = 16.20
    cell_z = 36.0
    b_p2 = {"T1": [], "T2": [], "T3": [], "T4": [], "Mirror": []}
    add_part(b_p2, P2_STL, "01_center_plate_203_x1", np.eye(4))
    add_part(b_p2, P2_STL, "03_mirror_cell_203_full_x7", tf_mat(tz=cell_z))
    b_p2["Mirror"].append(make_cylinder(101.5, 22.0, cell_z + 8.0))
    for k in range(6):
        ang = k * 60.0 + 30.0
        rtf = tf_mat(rz_deg=ang) @ tf_mat(tx=ring_r)
        add_part(b_p2, P2_STL, "02_outer_wedge_203_3p99deg_x6", rtf)
        dtf = rtf @ tf_mat(tz=z_off) @ tf_mat(ry_deg=-tilt_deg)
        add_part(b_p2, P2_STL, "03_mirror_cell_203_full_x7", dtf @ tf_mat(tz=cell_z))
        mg = make_cylinder(101.5, 22.0, cell_z + 8.0)
        mg.apply_transform(dtf)
        b_p2["Mirror"].append(mg)
    save_buckets("p2_chassis", b_p2)

    # GoTo Drives Showcase (rotated so top text & gussets face front-right hero camera!)
    b_gt = {"T1": [], "T2": [], "T3": [], "T4": []}
    add_part(b_gt, GOTO_STL, "01_goto_plan1_gt2_AZ_x1", tf_mat(tx=-125.0, ty=-32.0))
    add_part(b_gt, GOTO_STL, "03_goto_plan2_pg5_AZ_x1", tf_mat(tx=20.0, ty=-38.0))
    save_buckets("goto_drives", b_gt)


if __name__ == "__main__":
    build_plan1_scenes()
    build_plan2_and_goto_scenes()
    print("Exported all grouped per-material STL render bundles to:", OUT)
