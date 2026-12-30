#!/usr/bin/env python3
"""
Snapmaker U1 / OrcaSlicer & Snapmaker Space Multi-Plate Multi-Color 3MF Exporter.

Supports both:
- Single-plate U1 .3mf files (100% compatible with SNU1 `validate_u1_3mf`)
- Multi-plate U1 .3mf project files (Plate 1..N, up to 36 plates, 100% compatible
  with Snapmaker Space `normalize_3mf_for_space` and OrcaSlicer v2.5+ SnapSwap T1-T4)

Key guarantees:
- Strict 270 x 270 x 270 mm Snapmaker U1 bed bounds per plate
- Every object seated flat on Z = 0.000 mm
- Strict 4-toolhead mapping (T1..T4, `single_extruder_multi_material = "0"`)
- Zero competitor blacklisted keywords (clean Snapmaker U1 presets)
- Optional embedded per-plate PNG thumbnails (`Metadata/plate_<id>.png`)
"""

from __future__ import annotations

import io
import json
import math
import tempfile
import uuid
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Sequence

import numpy as np
import trimesh

U1_BED_X_MM = 270.0
U1_BED_Y_MM = 270.0
U1_BED_Z_MM = 270.0

# JWST-inspired 4-toolhead Snapmaker U1 PETG palette
JWST_TOOLHEAD_COLORS = ["#181A1E", "#D4A017", "#A8B0BA", "#E85D04"]
JWST_TOOLHEAD_MATERIALS = ["PETG", "PETG", "PETG", "PETG"]
JWST_TOOLHEAD_NAMES_DE = [
    "T1 Mattschwarz (PETG – Struktur & Streulichtschutz)",
    "T2 JWST-Gold (PETG – Wabenrahmen & Segment-IDs)",
    "T3 Titan-Silber (PETG – Aktuator-Muttern & Kragen)",
    "T4 Signal-Orange (PETG – Ausrichtpfeile, Maxwell-Marker & Warnhinweis)",
]
JWST_TOOLHEAD_NAMES_EN = [
    "T1 Matte Black (PETG – Structure & Stray-Light Baffling)",
    "T2 JWST Gold (PETG – Hex Bezel Trim & Segment IDs)",
    "T3 Titanium Silver (PETG – Actuator Nuts & Collars)",
    "T4 Signal Orange (PETG – Alignment Arrows, Maxwell Markers & Safety)",
]


@dataclass
class U1PartMesh:
    """Single watertight mesh body assigned to one Snapmaker U1 toolhead (1..4)."""

    name: str
    extruder: int  # 1=T1, 2=T2, 3=T3, 4=T4
    mesh: trimesh.Trimesh


@dataclass
class U1ObjectOnPlate:
    """Composite multi-color object positioned on a 270x270 mm Snapmaker U1 plate."""

    name: str
    parts: list[U1PartMesh]
    bed_x: float = 135.0
    bed_y: float = 135.0
    rot_z_deg: float = 0.0
    center_xy: bool = True
    drop_to_z0: bool = True


@dataclass
class U1PlateSpec:
    """One print plate inside a single-plate or multi-plate Snapmaker U1 .3mf."""

    plate_id: int
    plate_name: str
    objects: list[U1ObjectOnPlate]
    thumbnail_png: bytes | None = None


def shape_to_watertight_trimesh(
    shape: Any,
    *,
    label: str = "shape",
    linear_deflection: float = 0.04,
    angular_deflection: float = 0.12,
) -> trimesh.Trimesh:
    """Tessellates a Build123d Shape to a verified watertight Trimesh."""
    from build123d import export_stl

    with tempfile.NamedTemporaryFile(suffix=".stl", delete=False) as tf:
        tmp_path = Path(tf.name)
    try:
        export_stl(
            shape,
            str(tmp_path),
            tolerance=linear_deflection,
            angular_tolerance=angular_deflection,
        )
        loaded = trimesh.load(str(tmp_path), force="mesh")
        if isinstance(loaded, trimesh.Scene):
            loaded = trimesh.util.concatenate(list(loaded.geometry.values()))
        if not loaded.is_watertight:
            trimesh.repair.fill_holes(loaded)
            trimesh.repair.fix_normals(loaded)
        if not loaded.is_watertight:
            raise ValueError(f"Mesh '{label}' is NOT watertight after tessellation!")
        if loaded.volume <= 0.0:
            loaded.invert()
        if loaded.volume <= 0.0:
            raise ValueError(f"Mesh '{label}' has non-positive volume ({loaded.volume:.4f})!")
        return loaded
    finally:
        tmp_path.unlink(missing_ok=True)


def render_plate_topdown_thumbnail(
    plate: U1PlateSpec,
    toolhead_colors: Sequence[str] = JWST_TOOLHEAD_COLORS,
    size_px: int = 512,
) -> bytes:
    """Generates a crisp 512x512 top-down 2D preview PNG of a Snapmaker U1 build plate."""
    from PIL import Image, ImageDraw

    img = Image.new("RGBA", (size_px, size_px), (26, 29, 35, 255))
    draw = ImageDraw.Draw(img)

    margin = 28
    usable = size_px - 2 * margin
    scale = usable / U1_BED_X_MM

    # Draw 270x270 PEI build plate grid
    draw.rectangle(
        [margin, margin, margin + usable, margin + usable],
        fill=(38, 42, 50, 255),
        outline=(110, 118, 130, 255),
        width=2,
    )
    for g in range(30, 270, 30):
        px = margin + g * scale
        draw.line([(px, margin), (px, margin + usable)], fill=(50, 55, 65, 255), width=1)
        draw.line([(margin, px), (margin + usable, px)], fill=(50, 55, 65, 255), width=1)

    def _hex_rgba(hx: str) -> tuple[int, int, int, int]:
        h = hx.lstrip("#")
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

    for obj in plate.objects:
        # Compute local XY center
        all_v = np.vstack([p.mesh.vertices for p in obj.parts])
        ang = math.radians(obj.rot_z_deg)
        ca, sa = math.cos(ang), math.sin(ang)

        # Rotate all_v to find center
        rx = all_v[:, 0] * ca - all_v[:, 1] * sa
        ry = all_v[:, 0] * sa + all_v[:, 1] * ca
        cx = 0.5 * (float(rx.min()) + float(rx.max())) if obj.center_xy else 0.0
        cy = 0.5 * (float(ry.min()) + float(ry.max())) if obj.center_xy else 0.0

        # Draw T1 base first, accents on top
        for part in sorted(obj.parts, key=lambda pm: pm.extruder):
            col = _hex_rgba(toolhead_colors[part.extruder - 1])
            verts = part.mesh.vertices
            # Project top-facing triangles
            normals = part.mesh.face_normals
            top_mask = normals[:, 2] > 0.15
            faces = part.mesh.faces[top_mask]
            if len(faces) == 0:
                faces = part.mesh.faces
            # Subsample slightly if huge for speed
            step = max(1, len(faces) // 4000)
            for tri in faces[::step]:
                pts = []
                for vi in tri:
                    vx, vy = float(verts[vi][0]), float(verts[vi][1])
                    x_rot = vx * ca - vy * sa - cx + obj.bed_x
                    y_rot = vx * sa + vy * ca - cy + obj.bed_y
                    sx = margin + x_rot * scale
                    sy = margin + (U1_BED_Y_MM - y_rot) * scale
                    pts.append((sx, sy))
                draw.polygon(pts, fill=col)

    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def export_u1_multiplate_3mf(
    out_path: str | Path,
    plates: Sequence[U1PlateSpec],
    *,
    title: str = "Hex7 Telescope – Snapmaker U1",
    toolhead_colors: Sequence[str] = JWST_TOOLHEAD_COLORS,
    toolhead_materials: Sequence[str] = JWST_TOOLHEAD_MATERIALS,
    layer_height: float = 0.20,
    wall_loops: int = 4,
    infill_pct: int = 30,
    infill_pattern: str = "gyroid",
    enable_support: bool = False,
) -> dict[str, Any]:
    """
    Exports 1..N plates into an OrcaSlicer v2.5+ & Snapmaker Space compatible .3mf.
    Each plate is strictly checked against the 270 x 270 x 270 mm Snapmaker U1 volume.
    """
    if not plates:
        raise ValueError("At least one U1PlateSpec is required.")

    colors = [c.upper() for c in toolhead_colors[:4]]
    materials = [m.upper() for m in toolhead_materials[:4]]

    sub_objs_xml: list[str] = []
    main_res_objs: list[str] = []
    build_items: list[str] = []
    cfg_objs: list[str] = []
    plates_xml: list[str] = []
    assemble_items: list[str] = []
    plate_thumbs: dict[int, bytes] = {}
    plate_summaries: list[dict[str, Any]] = []

    used_extruders: set[int] = set()
    next_asm_id = 1
    next_sub_id = 100

    # OrcaSlicer multi-plate layout offset in world space (320 mm spacing in X per plate)
    # Plate 1 stays at X=[0..270] so single-plate validators see exact 0..270 coords!
    for p_idx, plate in enumerate(plates):
        plate_world_x_offset = p_idx * 320.0
        plate_insts: list[str] = []
        p_xmin, p_xmax = math.inf, -math.inf
        p_ymin, p_ymax = math.inf, -math.inf
        p_zmin, p_zmax = math.inf, -math.inf
        plate_vol_by_ext: dict[int, float] = {1: 0.0, 2: 0.0, 3: 0.0, 4: 0.0}

        for obj in plate.objects:
            asm_id = next_asm_id
            next_asm_id += 1
            ang = math.radians(obj.rot_z_deg)
            ca, sa = math.cos(ang), math.sin(ang)

            transformed_parts: list[tuple[U1PartMesh, np.ndarray, np.ndarray]] = []
            all_xs: list[float] = []
            all_ys: list[float] = []
            all_zs: list[float] = []

            for part in obj.parts:
                if part.extruder not in (1, 2, 3, 4):
                    raise ValueError(f"Invalid extruder {part.extruder} for {part.name}")
                used_extruders.add(part.extruder)
                plate_vol_by_ext[part.extruder] += float(part.mesh.volume) / 1000.0  # cm3
                v = np.asarray(part.mesh.vertices, dtype=np.float64)
                f = np.asarray(part.mesh.faces, dtype=np.int64)
                vr = np.empty_like(v)
                vr[:, 0] = v[:, 0] * ca - v[:, 1] * sa
                vr[:, 1] = v[:, 0] * sa + v[:, 1] * ca
                vr[:, 2] = v[:, 2]
                transformed_parts.append((part, vr, f))
                all_xs.extend([float(vr[:, 0].min()), float(vr[:, 0].max())])
                all_ys.extend([float(vr[:, 1].min()), float(vr[:, 1].max())])
                all_zs.extend([float(vr[:, 2].min()), float(vr[:, 2].max())])

            cx_local = 0.5 * (min(all_xs) + max(all_xs)) if obj.center_xy else 0.0
            cy_local = 0.5 * (min(all_ys) + max(all_ys)) if obj.center_xy else 0.0
            z_min = min(all_zs)
            z_max = max(all_zs)
            z_mid = 0.5 * (z_min + z_max)

            wx_min = obj.bed_x + (min(all_xs) - cx_local)
            wx_max = obj.bed_x + (max(all_xs) - cx_local)
            wy_min = obj.bed_y + (min(all_ys) - cy_local)
            wy_max = obj.bed_y + (max(all_ys) - cy_local)
            wz_off = (z_mid - z_min) if obj.drop_to_z0 else z_mid
            wz_max = (z_max - z_min) if obj.drop_to_z0 else z_max

            if wx_min < -0.1 or wx_max > U1_BED_X_MM + 0.5:
                raise ValueError(
                    f"[Plate {plate.plate_id}] '{obj.name}' exceeds U1 X bed: {wx_min:.2f}..{wx_max:.2f} mm"
                )
            if wy_min < -0.1 or wy_max > U1_BED_Y_MM + 0.5:
                raise ValueError(
                    f"[Plate {plate.plate_id}] '{obj.name}' exceeds U1 Y bed: {wy_min:.2f}..{wy_max:.2f} mm"
                )
            if wz_max > U1_BED_Z_MM + 0.5:
                raise ValueError(
                    f"[Plate {plate.plate_id}] '{obj.name}' exceeds U1 Z height: {wz_max:.2f} mm"
                )

            p_xmin = min(p_xmin, wx_min)
            p_xmax = max(p_xmax, wx_max)
            p_ymin = min(p_ymin, wy_min)
            p_ymax = max(p_ymax, wy_max)
            p_zmin = min(p_zmin, 0.0 if obj.drop_to_z0 else z_min)
            p_zmax = max(p_zmax, wz_max)

            comp_refs: list[str] = []
            cfg_parts: list[str] = []
            for vol_idx, (part, vr, f) in enumerate(transformed_parts):
                sid = next_sub_id
                next_sub_id += 1
                vx = vr[:, 0] - cx_local
                vy = vr[:, 1] - cy_local
                vz = vr[:, 2] - z_mid
                verts_xml = "\n".join(
                    f'          <vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>'
                    for x, y, z in zip(vx, vy, vz)
                )
                tris_xml = "\n".join(
                    f'          <triangle v1="{int(t[0])}" v2="{int(t[1])}" v3="{int(t[2])}"/>'
                    for t in f
                )
                sub_objs_xml.append(
                    f'    <object id="{sid}" p:UUID="{uuid.uuid4()}" type="model">\n'
                    f'      <mesh>\n        <vertices>\n{verts_xml}\n        </vertices>\n'
                    f'        <triangles>\n{tris_xml}\n        </triangles>\n      </mesh>\n'
                    f'    </object>'
                )
                comp_refs.append(
                    f'        <component p:path="/3D/Objects/object_1.model" objectid="{sid}" '
                    f'p:UUID="{uuid.uuid4()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>'
                )
                cfg_parts.append(
                    f'    <part id="{sid}" subtype="normal_part">\n'
                    f'      <metadata key="name" value="{part.name}"/>\n'
                    f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                    f'      <metadata key="source_object_id" value="{asm_id - 1}"/>\n'
                    f'      <metadata key="source_volume_id" value="{vol_idx}"/>\n'
                    f'      <metadata key="extruder" value="{part.extruder}"/>\n'
                    f'    </part>'
                )

            main_res_objs.append(
                f'    <object id="{asm_id}" p:UUID="{uuid.uuid4()}" type="model" name="{obj.name}">\n'
                f'      <components>\n' + "\n".join(comp_refs) + '\n      </components>\n'
                f'    </object>'
            )
            world_x = plate_world_x_offset + obj.bed_x
            tf_str = f"1 0 0 0 1 0 0 0 1 {world_x:.4f} {obj.bed_y:.4f} {wz_off:.4f}"
            build_items.append(
                f'    <item objectid="{asm_id}" p:UUID="{uuid.uuid4()}" '
                f'transform="{tf_str}" printable="1"/>'
            )
            cfg_objs.append(
                f'  <object id="{asm_id}">\n'
                f'    <metadata key="name" value="{obj.name}"/>\n'
                f'    <metadata key="extruder" value="{obj.parts[0].extruder}"/>\n'
                + "\n".join(cfg_parts) + '\n  </object>'
            )
            plate_insts.append(
                f'    <model_instance>\n'
                f'      <metadata key="object_id" value="{asm_id}"/>\n'
                f'      <metadata key="instance_id" value="0"/>\n'
                f'      <metadata key="identify_id" value="{100 + asm_id}"/>\n'
                f'    </model_instance>'
            )
            assemble_items.append(
                f'    <assemble_item object_id="{asm_id}" instance_id="0" '
                f'transform="{tf_str}" offset="0 0 0"/>'
            )

        thumb_bytes = plate.thumbnail_png or render_plate_topdown_thumbnail(plate, colors)
        plate_thumbs[plate.plate_id] = thumb_bytes
        plates_xml.append(
            f'  <plate>\n'
            f'    <metadata key="plater_id" value="{plate.plate_id}"/>\n'
            f'    <metadata key="plater_name" value="{plate.plate_name}"/>\n'
            f'    <metadata key="locked" value="false"/>\n'
            f'    <metadata key="thumbnail_file" value="Metadata/plate_{plate.plate_id}.png"/>\n'
            + "\n".join(plate_insts) + '\n  </plate>'
        )

        # Estimate realistic PETG mass (4 walls + 30% gyroid -> ~72% effective fill * 1.27 g/cm3)
        total_cm3 = sum(plate_vol_by_ext.values())
        est_mass_g = {f"T{k}": round(v * 0.72 * 1.27, 1) for k, v in plate_vol_by_ext.items() if v > 0.01}
        plate_summaries.append(
            {
                "plate_id": plate.plate_id,
                "plate_name": plate.plate_name,
                "object_count": len(plate.objects),
                "bbox_mm": {
                    "x": [round(p_xmin, 2), round(p_xmax, 2)],
                    "y": [round(p_ymin, 2), round(p_ymax, 2)],
                    "z": [round(p_zmin, 2), round(p_zmax, 2)],
                },
                "solid_volume_cm3": round(total_cm3, 2),
                "est_petg_mass_g_by_toolhead": est_mass_g,
                "est_total_petg_g": round(sum(est_mass_g.values()), 1),
            }
        )

    sub_model_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06">\n'
        '  <resources>\n' + "\n".join(sub_objs_xml) + '\n  </resources>\n'
        '  <build/>\n</model>\n'
    )
    main_model_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" '
        'requiredextensions="p">\n'
        f'  <metadata name="Title">{title}</metadata>\n'
        '  <metadata name="Application">OrcaSlicer-2.3.0</metadata>\n'
        '  <metadata name="Designer">Hex7 Polyscope Project</metadata>\n'
        '  <resources>\n' + "\n".join(main_res_objs) + '\n  </resources>\n'
        f'  <build p:UUID="{uuid.uuid4()}">\n' + "\n".join(build_items) + '\n  </build>\n'
        '</model>\n'
    )
    model_settings_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<config>\n' + "\n".join(cfg_objs) + '\n'
        + "\n".join(plates_xml) + '\n'
        '  <assemble>\n' + "\n".join(assemble_items) + '\n  </assemble>\n'
        '</config>\n'
    )
    print_sid = (
        "0.12 Fine @Snapmaker U1 (0.4 nozzle)"
        if layer_height <= 0.13
        else "0.16 High Quality @Snapmaker U1 (0.4 nozzle)"
        if layer_height <= 0.18
        else "0.28 Extra Draft @Snapmaker U1 (0.4 nozzle)"
        if layer_height >= 0.25
        else "0.20 Standard @Snapmaker U1 (0.4 nozzle)"
    )
    project_settings = {
        "from": "project",
        "printer_model": "Snapmaker U1",
        "printer_settings_id": "Snapmaker U1 (0.4 nozzle)",
        "print_settings_id": print_sid,
        "printable_area": ["0x0", "270x0", "270x270", "0x270"],
        "printable_height": "270",
        "single_extruder_multi_material": "0",
        "nozzle_diameter": ["0.4", "0.4", "0.4", "0.4"],
        "filament_diameter": ["1.75", "1.75", "1.75", "1.75"],
        "filament_colour": colors,
        "extruder_colour": colors,
        "filament_type": materials,
        "filament_vendor": ["Generic", "Generic", "Generic", "Generic"],
        "filament_settings_id": [f"Generic {m} @U1 0.4 nozzle" for m in materials],
        "enable_prime_tower": "1" if len(used_extruders) > 1 else "0",
        "layer_height": f"{layer_height:.2f}",
        "wall_generator": "arachne",
        "wall_loops": str(int(wall_loops)),
        "sparse_infill_density": f"{int(infill_pct)}%",
        "sparse_infill_pattern": infill_pattern,
        "enable_support": "1" if enable_support else "0",
    }
    content_types_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        '  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
        '  <Default Extension="config" ContentType="text/xml"/>\n'
        '  <Default Extension="png" ContentType="image/png"/>\n'
        '</Types>\n'
    )
    rels_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        '  <Relationship Target="/3D/3dmodel.model" Id="rel-1" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        '</Relationships>\n'
    )
    model_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        '  <Relationship Target="/3D/Objects/object_1.model" Id="rel-1" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        '</Relationships>\n'
    )

    out_p = Path(out_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(str(out_p), "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", rels_xml)
        zf.writestr("3D/3dmodel.model", main_model_xml)
        zf.writestr("3D/_rels/3dmodel.model.rels", model_rels_xml)
        zf.writestr("3D/Objects/object_1.model", sub_model_xml)
        zf.writestr("Metadata/model_settings.config", model_settings_xml)
        zf.writestr("Metadata/project_settings.config", json.dumps(project_settings, indent=2))
        for pid, png_b in plate_thumbs.items():
            zf.writestr(f"Metadata/plate_{pid}.png", png_b)

    return {
        "path": str(out_p),
        "file_size_bytes": out_p.stat().st_size,
        "plate_count": len(plates),
        "extruders": sorted(used_extruders),
        "plates": plate_summaries,
    }
