# Hex7 (Polyscope) — JWST-Inspired 7-Mirror DIY Telescope

[![License: MIT / CC BY-SA 4.0](https://img.shields.io/badge/License-MIT%20%2F%20CC%20BY--SA%204.0-blue.svg)](LICENSE)
[![3D Print: Snapmaker U1 4-Color PETG](https://img.shields.io/badge/3D%20Print-Snapmaker%20U1%204--Color%20PETG-orange.svg)](#snapmaker-u1-4-color-print-plates-plan-1)
[![Blog Post](https://img.shields.io/badge/Blog-snoo.at-2ea44f.svg)](https://snoo.at/posts/hex7-jwst-diy-teleskop.html)

An open-source, actively collimating **7-mirror honeycomb telescope** inspired by the James Webb Space Telescope (JWST) — designed from first-principles 3D raytracing (`Python`) to collision-free parametric **Build123d / OpenCASCADE B-Rep CAD**, **4-color Snapmaker U1 `.3mf` print plates**, **ESP32 / Olimex ESP32-POE-ISO** 21-axis actuator firmware, and an **OnStepX Alt-Az Dobson GoTo mount**.

> **Full German build & engineering write-up:** [snoo.at/posts/hex7-jwst-diy-teleskop.html](https://snoo.at/posts/hex7-jwst-diy-teleskop.html)

<p align="center">
  <img src="docs/images/07-dobson-goto-dark.jpg" alt="Hex7-114 on Aerospace Gray/Black Alt-Az Dobson GoTo Mount" width="88%">
</p>

> ⚠️ **CRITICAL SOLAR SAFETY WARNING:** **NEVER** point this telescope at or near the Sun without certified **Baader AstroSolar ND 5.0** filters securely mounted over **all 7 mirrors**. Focused sunlight from 714 cm² (Plan 1) to 2,266 cm² (Plan 2, >200 W at focus) will instantly destroy the camera and cause immediate, permanent blindness.

---

## Overview: Plan 1 (`Hex7-114`) vs. Plan 2 (`Hex7-203`)

This repository contains **two complete, verified builds** plus an **OnStepX Alt-Az GoTo mount**:

| Feature | Plan 1: `Hex7-114` (Compact — Recommended) | Plan 2: `Hex7-203` (Large) |
|---|---|---|
| **Mirrors (7×)** | `D114F900` spherical (`Ø 114 mm, F = 900 mm`) | `D203F1600` spherical (`Ø 203 mm, F = 1600 mm`) |
| **Collecting Area** | **714.5 cm²** (equiv. **302 mm / 12"**) | **2,265.6 cm²** (equiv. **537 mm / 21.1"**) |
| **Size / Weight** | `Ø 37 cm × 0.92 m`, ~6 kg | `Ø 68 cm × 1.65 m`, ~25 kg |
| **Outer Ring Tilt / `z0`** | `4.09°` / `+9.40 mm` | `3.99°` / `+16.20 mm` |
| **Outer Ring RMS Spot** | `115.3 µm` (`26.4"`) | `196.3 µm` (`25.3"`) |
| **Chassis & Actuators** | 100% 3D-printed PETG + `21× 28BYJ-48` (M3) | 30×30 Alu frame + `21× NEMA 17` (M6) |
| **Angular Step Resolution** | `0.75"` / half-step (`3.26 µm` focus) | `1.19"` / 1/16-step (`9.26 µm` focus) |
| **OnStepX GoTo Drive** | 2-stage GT2 `103.1:1` (`2× NEMA 17`) | `NEMA 17 PG5` `203.4:1` (`10 mm` GT2) |
| **Approx. Budget** | **~663 €** incl. GoTo & SV205 *(~484 € OTA only)* | **~1,530 €** *(+~215 € GoTo)* |
| **BOM & Docs** | [`BOM.md`](BOM.md) · [`bom.csv`](bom.csv) | [`plans/plan_d203_f1600_nema17.md`](plans/plan_d203_f1600_nema17.md) · [`plans/BOM_d203_nema17.md`](plans/BOM_d203_nema17.md) |

---

## Gallery (Blender Cycles Renders from Verified B-Rep CAD)

| 7-Mirror Honeycomb Chassis | Complete `Hex7-114` OTA (`F = 900 mm`) |
|---|---|
| ![Hex7-114 Chassis](docs/images/01-chassis-hero.jpg) | ![Hex7-114 Full Telescope](docs/images/02-full-telescope.jpg) |

| Exploded Maxwell Kinematics & Stepped Lap-Joint | Modular 6-Segment Focus Spider (`Ø 296 mm`) |
|---|---|
| ![Exploded View](docs/images/03-exploded-maxwell.jpg) | ![Focus Spider](docs/images/04-focus-spider.jpg) |

| Plan 2 (`Hex7-203`, 21" Equivalent) | OnStepX Alt-Az GoTo Drive Blocks |
|---|---|
| ![Plan 2 Hex7-203](docs/images/05-plan2-hex7-203.jpg) | ![OnStepX GoTo Drives](docs/images/06-onstepx-goto.jpg) |

---

## 1. Optics & Physics: What Works (and Honest Limits)

All optical geometry is computed directly in [`scripts/optics_and_kinematics.py`](scripts/optics_and_kinematics.py):

- **Use `D114F900` (spherical, `f/7.9`) — NOT `D114F450`:** Halving the focal length doubles the outer mirror tilt from `4.09°` to `8.27°` and makes off-axis astigmatism/coma ~4× worse (`2.35 mm` spot vs. `0.60 mm`).
- **Incoherent Light Bucket (not a planetary astrograph):** Tilted off-the-shelf spherical mirrors and thermally expanding 3D-printed plastics combine the 7 images **incoherently** (coherent phasing would require `< 50 nm` stability). Hex7 excels at **photometry (exoplanet transits, variable stars), fiber spectroscopy, light-flux collection, and JWST-style closed-loop auto-collimation**.
- **Prime-Focus Camera (3.5% obstruction):** At `f/2.43` effective focal ratio, a Newtonian secondary would block most of the center mirror. Mounting a compact 1.25″ USB camera (**Svbony SV205** USB 3.0 UVC, or **Raspberry Pi HQ Camera IMX477**) directly at `Z = 900 mm` blocks only `3.5%` (Plan 1) / `1.6%` (Plan 2) and provides live closed-loop feedback for aligning all 7 spots.

---

## 2. Parametric B-Rep CAD (`v2`) — Verified Collision-Free

The original OpenSCAD concept drafts (`cad/*.scad`) were audited and completely re-engineered in parametric **Build123d / OpenCASCADE** (`cad_u1/`) with **0.000 mm³ interference** across all mated parts:

1. **Stepped M4 Lap-Joint Flanges** (`Z = 0..5 mm` + `Z = 5..10 mm`) with captive hex nut pockets (zero collision between `center_hub` and `outer_pod`).
2. **Solid Tapered `4.09°` / `3.99°` Wedge Pedestals** sitting 100% flat on `Z = 0.00 mm` (no floating pods, ample motor clearance underneath).
3. **Integrated Anti-Rotation U-Guide Towers** next to all 21 leadscrew bores (`0.30 mm` side clearance, `1.0 mm` radial clearance).
4. **Exact Trigonometric Truss Sockets** (`3.18°` Plan 1 / `3.15°` Plan 2) at both chassis and spider with split pinch clamps.
5. **Modular 6-Segment Interlocking Focus Spider** (`Ø 296 mm` / `Ø 460 mm`) printing flat on a `270 × 270 mm` bed (and `220 × 220 mm`).
6. **83× M3 Heat-Set Insert Bores (`Ø 4.60 × 6.5 mm`, Plan 1 v2):** Built into all 42 `28BYJ-48` motor mounts, 21 pull-through spring anchors, 12 truss pinch clamps, 6 spider ring lap splices, and **2× radial M3 camera lock screws** on the 1.25″ Svbony SV205 hub.
7. **Full-Depth Twin `608ZZ` GoTo Bearing Bosses** (`16.5 mm`) and true triangular YZ structural gussets on the OnStepX drive blocks.

---

## 3. Snapmaker U1 4-Color Print Plates (Plan 1)

All color accents are modeled as **0.60 mm flush inlays** (3 layers @ 0.20 mm, mutually exclusive `0.000 mm³` overlap) for clean, low-waste printing on 4-toolhead printers like the **Snapmaker U1** (`270 × 270 × 270 mm`) — or single-color on any `220 × 220 mm` printer:

- **T1 Matte Black (`#181A1E`):** Structural chassis & stray-light suppression
- **T2 JWST Gold (`#D4A017`):** Hexagonal mirror bezels, segment IDs (`#0–#6`), tilt angle badges
- **T3 Titanium Silver (`#A8B0BA`):** 21 actuator nuts, spindle collars, silicone glue target rings
- **T4 Signal Orange (`#E85D04`):** `→ #0` alignment arrows, Maxwell domes, spring highlight rings, solar warning collar

**Material & Slicer Settings:** **PETG, ASA, or CF-PETG only** *(never PLA — warps in heat!)* · `0.20 mm` layer height · `4` perimeters · `30%` Gyroid infill · `0.4 mm` nozzle · total Plan 1 usage **~1.51 kg PETG**.

| Plate | Contents | Prints | Footprint | File |
|---|---|---:|---|---|
| **Master** | All 8 Plan 1 plates bundled | — | `270 × 270 mm` | [`Hex7_114_Snapmaker_U1_Complete_Multicolor.3mf`](print_files/plan1_hex7_114/Hex7_114_Snapmaker_U1_Complete_Multicolor.3mf) |
| **P1** | `1× Center Hub` + `3× Actuator Nut M3` | `1×` | `136 × 172 × 25 mm` | [`P1_CenterHub_and_3xNuts.3mf`](print_files/plan1_hex7_114/snapmaker_u1_plates/P1_CenterHub_and_3xNuts.3mf) |
| **P2** | `2× Outer Pod (4.09°)` | **`3×`** *(6 pods)* | `156 × 233 × 38 mm` | [`P2_OuterPods_Pair_Print3x.3mf`](print_files/plan1_hex7_114/snapmaker_u1_plates/P2_OuterPods_Pair_Print3x.3mf) |
| **P3–P5** | `Mirror Cells #0/#1`, `#2/#3`, `#4/#5` | `1×` each | `259 × 132 × 12 mm` | `print_files/plan1_hex7_114/snapmaker_u1_plates/P3..P5*.3mf` |
| **P6** | `Mirror Cell #6` + `18× Actuator Nut M3` | `1×` | `234 × 190 × 13 mm` | [`P6_MirrorCell_6_and_18xNuts.3mf`](print_files/plan1_hex7_114/snapmaker_u1_plates/P6_MirrorCell_6_and_18xNuts.3mf) |
| **P7–P8** | `Focus Spider Hub` + `3× Vanes` + `6× 60° Arcs` | `1×` each | `253 × 196 × 18 mm` | `print_files/plan1_hex7_114/snapmaker_u1_plates/P7..P8*.3mf` |
| **GoTo** | Plan 1 GT2 + Plan 2 PG5 OnStepX Drives | `1×` | `270 × 270 mm` | [`OnStepX_GoTo_Drives_Snapmaker_U1_Multicolor.3mf`](print_files/goto_onstepx_mount/OnStepX_GoTo_Drives_Snapmaker_U1_Multicolor.3mf) |
| **Plan 2** | All 6 `Hex7-203` plates bundled | — | `270 × 270 mm` | [`Hex7_203_Snapmaker_U1_Complete_Multicolor.3mf`](print_files/plan2_hex7_203/Hex7_203_Snapmaker_U1_Complete_Multicolor.3mf) |

---

## 4. Electronics, Firmware & Auto-Alignment

### Mirror Array Controller ([`firmware/mirror_array_esp32/mirror_array_esp32.ino`](firmware/mirror_array_esp32/mirror_array_esp32.ino))
- Drives **21× `28BYJ-48`** sequentially via **6× `MCP23017`** I²C GPIO expanders (`0x20–0x25`, 96 GPIOs) and `ULN2003` drivers.
- **Olimex `ESP32-POE-ISO` ready** (`#define USE_OLIMEX_ESP32_POE_ISO 1`): maps I²C to **`GPIO13` (SDA) / `GPIO32` (SCL)** (Ethernet-PHY and WROVER safe) and exposes both **USB-Serial (`115200` baud)** and **Ethernet TCP (`port 7070`)**.
- **Power architecture:** A single `12 V / 5 A` supply powers the GoTo board (`FYSETC E4`) and feeds a `5 V / 3 A` buck converter for the 21× `ULN2003` boards (common GND). *Do not power motors from the `ESP32-POE-ISO` isolated 5 V rail (200 mA max).*
- **Zero tube-seeing & backlash compensation:** Coils power off immediately after each move (self-locking M3 leadscrews); every move approaches from the tensioned pulling direction.

### OnStepX Alt-Az GoTo Mount ([`plans/goto_mount_onstepx.md`](plans/goto_mount_onstepx.md))
- Runs independently on a **`FYSETC E4`** (`ESP32` + `4× TMC2209` + Wi-Fi for Stellarium, SkySafari, N.I.N.A., ASCOM, INDI) with ready-to-flash configs:
  - [`firmware/onstepx_goto/Config_Plan1_D114.h`](firmware/onstepx_goto/Config_Plan1_D114.h) (`103.1:1` 2-stage GT2, `STEPS_PER_DEGREE = 1832.60`, `2× NEMA 17` e.g. STEPPERONLINE `17HS15-1504S-X1` / `17HE19-2004S`)
  - [`firmware/onstepx_goto/Config_Plan2_D203.h`](firmware/onstepx_goto/Config_Plan2_D203.h) (`203.4:1` PG5 + 10 mm GT2, `STEPS_PER_DEGREE = 3616.32`)

### Closed-Loop 7-Mirror Alignment Protocol
```text
MOVE   <mirror 0..6> <motor 0..2> <rel_steps>
TILT   <mirror 0..6> <dx_steps> <dy_steps>
PISTON <mirror 0..6> <rel_steps>
POS
ZERO
```
1. Point at a bright star (tracked by OnStepX) or a distant artificial star (white LED behind a 0.1 mm pinhole at ≥ 25 m).
2. **Wiggle test:** Send `TILT m 80 0` for each segment `m = 0..6` so the camera identifies which spot belongs to which mirror.
3. **Stacking:** Move all 7 spots to the center crosshair `(cx, cy)` via `TILT`.
4. **Focus sweep:** Sweep `PISTON m ±50` per mirror until spot FWHM is minimized.

---

## 5. Repository Layout

```text
polyscope/
├── README.md                              # Project overview & build guide
├── LICENSE                                # Dual license: MIT (code) + CC BY-SA 4.0 (CAD/docs)
├── BOM.md / bom.csv                       # Plan 1 + GoTo bill of materials
├── plans/
│   ├── plan_d203_f1600_nema17.md          # Plan 2 (7× D203F1600, 21" equiv.) full guide
│   ├── BOM_d203_nema17.md / .csv          # Plan 2 bill of materials
│   └── goto_mount_onstepx.md              # OnStepX Alt-Az GoTo mount design & BOM
├── cad_u1/                                # Parametric Build123d v2 CAD & U1 3MF pipeline
│   ├── build_plan1_hex7_114.py            # Plan 1 B-Rep generator (83× M3 inserts, 8 U1 plates)
│   ├── build_plan2_and_goto.py            # Plan 2 + OnStepX GoTo B-Rep generator
│   ├── u1_multiplate_3mf.py               # Multi-plate Snapmaker U1 .3mf exporter
│   ├── export_render_meshes.py            # Per-material watertight STL exporter for Blender
│   ├── build_release_packages.py          # Generates Snapmaker Space / Printables / Thingiverse packs
│   └── build_instagram_pack.py            # Social carousel/story generator
├── cad/                                   # Legacy OpenSCAD concept drafts
├── print_files/                           # Ready-to-print .3mf, .stl, and editable .step files
│   ├── plan1_hex7_114/                    # Plan 1 master 8-plate .3mf, single plates, STLs, STEPs
│   ├── plan2_hex7_203/                    # Plan 2 master 6-plate .3mf, single plates, STLs, STEPs
│   └── goto_onstepx_mount/                # GoTo 2-plate .3mf, STLs, STEPs
├── firmware/
│   ├── mirror_array_esp32/                # Plan 1: ESP32 / ESP32-POE-ISO + 6× MCP23017 (21× 28BYJ-48)
│   ├── nema17_shared_step_esp32/          # Plan 2: ESP32 + 2× MCP23017 shared STEP/DIR (21× NEMA 17)
│   └── onstepx_goto/                      # OnStepX Config_Plan1_D114.h & Config_Plan2_D203.h
├── scripts/
│   └── optics_and_kinematics.py           # 3D raytracer & actuator kinematics (`--preset d114|d203`)
├── docs/images/                           # Web-optimized Blender Cycles renders for README
└── blog/
    └── hex7-jwst-diy-teleskop-blog.md     # Accompanying German blog article source
```

---

## License

- **Code, Firmware & Scripts** (`firmware/`, `scripts/`, `cad_u1/`): **MIT License**
- **Hardware, CAD, 3D-Print Files & Documentation** (`cad/`, `print_files/`, `plans/`, `docs/`, `blog/`, `BOM*`): **CC BY-SA 4.0**

See [`LICENSE`](LICENSE) for full terms.
