#!/usr/bin/env python3
"""
Builds clean, upload-ready release packages for:
  1. Snapmaker Space (`releases/snapmaker_space/`)
  2. Printables.com  (`releases/printables/`)
  3. Thingiverse.com (`releases/thingiverse/` + flat ZIP bundle)

Copies verified .3mf, .stl, .step files, curated 4:3 Cycles renders, and generates
clean, idiomatic DE + EN platform listings, print settings, BOMs, and assembly guides.
"""

from __future__ import annotations

import json
import shutil
import zipfile
from pathlib import Path

ROOT = Path("/home/michael/code/polyscope")
PRINT_FILES = ROOT / "print_files"
RENDERS = ROOT / "renders"
RELEASES = ROOT / "releases"

GALLERY_SOURCES = [
    ("01_Hero_Hex7_114_Mirror_Array.png", RENDERS / "01_hex7_114_chassis_hero_hero.png"),
    ("02_Full_Telescope_Assembly_900mm.png", RENDERS / "02_hex7_114_full_telescope_hero.png"),
    ("03_Exploded_Maxwell_Kinematics_and_LapJoint.png", RENDERS / "04_hex7_114_mated_exploded_hero.png"),
    ("04_Modular_Focus_Spider_6Segment.png", RENDERS / "03_hex7_114_focus_spider_detail_hero.png"),
    ("05_TopView_JWST_Honeycomb_7Mirrors.png", RENDERS / "01_hex7_114_chassis_hero_top.png"),
    ("06_Plan2_Hex7_203_537mm_Equivalent.png", RENDERS / "05_hex7_203_chassis_hero_hero.png"),
    ("07_OnStepX_AltAz_GoTo_Drive_Blocks.png", RENDERS / "06_onstepx_goto_drives_hero_hero.png"),
]

# ==============================================================================
# Bilingual Listing Texts (Clean Markdown & Snapmaker Space HTML)
# ==============================================================================
SPACE_TITLE = "Hex7 JWST DIY 7-Mirror Telescope (U1 4-Color)"

SPACE_DESCRIPTION_HTML = """
<h3>Hex7-114 &amp; Hex7-203 — JWST-Inspired Active 7-Mirror DIY Telescope (Snapmaker U1 4-Color)</h3>
<p><strong>🇬🇧 English</strong></p>
<p><strong>Hex7 (Polyscope)</strong> is an open-source, actively collimated 7-mirror honeycomb telescope inspired by the James Webb Space Telescope (JWST). Seven affordable spherical primary mirrors (<strong>Plan 1:</strong> 7× <code>D114F900</code> = <strong>302 mm / 12"</strong> equivalent light-gathering aperture; <strong>Plan 2:</strong> 7× <code>D203F1600</code> = <strong>537 mm / 21"</strong> equivalent) are individually steered in Tip, Tilt, and Piston by <strong>21 motorized stepper actuators</strong> using true 3-point Maxwell kinematics and closed-loop ESP32 camera alignment.</p>

<h4>✨ Engineered Specifically for Snapmaker U1 (4-Toolhead SnapSwap Multicolor)</h4>
<ul>
  <li><strong>Zero Supports &amp; 270×270 mm Bed Optimized:</strong> Every outer pod sits 100% flat on <code>Z = 0.00 mm</code> with a solid tapered wedge pedestal pre-angled to the exact raytracing optimum (<code>4.09° / +9.4 mm</code> for Plan 1; <code>3.99° / +16.2 mm</code> for Plan 2).</li>
  <li><strong>Modular Interlocking Focus Spider:</strong> The Ø 296 mm (Plan 1) and Ø 460 mm (Plan 2) Prime-Focus rings split cleanly into 6 stepped lap-joint 60° arc segments + central camera hub — printing effortlessly on the Snapmaker U1 build plate with exact trigonometric truss sockets (<code>3.18°</code> / <code>3.15°</code>) and split M3 pinch clamps.</li>
  <li><strong>Functional 4-Color Coding (0.60 mm Flush Inlays, Zero Overlap):</strong>
    <ul>
      <li><strong>T1 Matte Black (PETG / ASA):</strong> Structural chassis &amp; anti-stray-light optical housing</li>
      <li><strong>T2 JWST Gold (PETG / ASA):</strong> Iconic hexagonal mirror bezels, segment IDs (<code>#0–#6</code>), angle badges (<code>4.09°</code>)</li>
      <li><strong>T3 Titanium Silver (PETG / ASA):</strong> M3/M6 actuator nuts, spindle collars &amp; silicone glue target rings</li>
      <li><strong>T4 Signal Orange (PETG / ASA):</strong> Inward alignment arrows (<code>→ #0</code>), Maxwell ball domes, spring anchor rings &amp; Prime-Focus solar safety collar</li>
    </ul>
  </li>
  <li><strong>True Mechanical Precision:</strong> Stepped interlocking M4 lap-joints (zero collision), integrated anti-rotation guide towers for all 21 actuator nuts, Maxwell 3-point seats (Cone / Radial V-Groove / Steel Washer Flat), and optional <strong>OnStepX Alt-Az GoTo</strong> GT2/PG5 drive blocks included!</li>
</ul>

<h4>🖨️ Recommended Print Settings (Snapmaker U1 — 0.4 mm Nozzle)</h4>
<ul>
  <li><strong>Material:</strong> <strong>PETG, ASA, or CF-PETG</strong> (avoid PLA — outdoor heat / sunlight will warp mirror alignment!)</li>
  <li><strong>Layer Height:</strong> 0.20 mm (<code>0.20 Standard @Snapmaker U1</code>)</li>
  <li><strong>Walls / Infill:</strong> 4 Wall Loops, 30% Gyroid Infill (5 Walls / 35–40% for Plan 2 &amp; GoTo Drives)</li>
  <li><strong>Supports:</strong> None on Mirror Cells, Center Hub, Actuator Nuts, Focus Spider &amp; GoTo Drives. Optional light Tree Support under the Outer Pod hollow motor cavity &amp; upper lap tongue.</li>
  <li><strong>Plan 1 Filament Estimate (Complete Telescope):</strong> ~1.35 kg T1 Black PETG + ~25 g T2 Gold + ~25 g T3 Silver + ~10 g T4 Orange (8 Plates; print Plate 2 3× for all 6 outer pods).</li>
</ul>

<h4>⚠️ Solar Safety Warning</h4>
<p><strong>NEVER</strong> point this telescope toward the Sun without certified Baader AstroSolar ND 5.0 filters over all 7 mirrors! 714 cm² (Plan 1) to 2,266 cm² (Plan 2) of focused sunlight will instantly ignite the camera and cause permanent blindness.</p>

<hr/>

<p><strong>🇩🇪 Deutsch</strong></p>
<h3>Hex7-114 &amp; Hex7-203 — JWST-inspiriertes aktives 7-Spiegel-DIY-Teleskop (Snapmaker U1 4-Farben)</h3>
<p><strong>Hex7 (Polyscope)</strong> ist ein Open-Source-Spiegelteleskop im Wabenmuster nach dem Vorbild des James-Webb-Weltraumteleskops (JWST). Sieben günstige sphärische Hauptspiegel (<strong>Plan 1:</strong> 7× <code>D114F900</code> = <strong>302 mm / 12"</strong> äquivalente Öffnung; <strong>Plan 2:</strong> 7× <code>D203F1600</code> = <strong>537 mm / 21"</strong> äquivalent) werden über <strong>21 motorisierte Schrittmotor-Aktuatoren</strong>, echte 3-Punkt-Maxwell-Kinematik und ESP32-Kamera-Feedback automatisch ausgerichtet.</p>

<h4>✨ Optimiert für den Snapmaker U1 (4 Toolheads, 270×270 mm)</h4>
<ul>
  <li><strong>Konstruktiv vorgewinkelt &amp; flach druckbar:</strong> Die 6 äußeren Spiegel-Pods sitzen über einen soliden Keilsockel plan auf <code>Z = 0,00 mm</code> und sind exakt auf den Raytracing-Optimalwinkel vorgekippt (<code>4,09° / +9,4 mm</code> bei Plan 1; <code>3,99° / +16,2 mm</code> bei Plan 2).</li>
  <li><strong>Modularer 6-Segment-Fokusring:</strong> Der Ø 296 mm (Plan 1) bzw. Ø 460 mm (Plan 2) Fokusring ist über präzise abgestufte Überlappungsstöße in 6 Segmente + zentrale Kamera-Nabe zerlegt — passt perfekt auf das 270×270 mm Druckbett inkl. exakt gewinkelter Truss-Klemmfassungen (<code>3,18°</code> / <code>3,15°</code>).</li>
  <li><strong>Funktionale 4-Farben-Codierung (0,60 mm bündige Inlays, 0,00 mm³ Überlappung):</strong>
    <ul>
      <li><strong>T1 Mattschwarz (PETG / ASA):</strong> Struktur-Chassis &amp; Streulicht-Abschirmung</li>
      <li><strong>T2 JWST-Gold (PETG / ASA):</strong> Sechseckige Wabenrahmen, Segmentnummern (<code>#0–#6</code>), Winkel-Badges</li>
      <li><strong>T3 Titan-Silber (PETG / ASA):</strong> M3/M6-Laufmuttern, Spindelkragen &amp; Silikon-Klebemarkierungen</li>
      <li><strong>T4 Signal-Orange (PETG / ASA):</strong> Ausrichtpfeile zum Zentrum (<code>→ #0</code>), Maxwell-Kugelkuppen, Federanker &amp; Sonnen-Warnring</li>
    </ul>
  </li>
  <li><strong>Komplettpaket:</strong> Enthält die vollständigen Multi-Plate-3MFs für <strong>Plan 1 (Hex7-114)</strong>, <strong>Plan 2 (Hex7-203)</strong> sowie die passenden <strong>OnStepX Alt-Az GoTo-Antriebsblöcke</strong> (GT2 2-Stufen &amp; PG5 Planetengetriebe), alle Einzel-STLs und B-Rep-STEP-Quelldateien.</li>
</ul>

<h4>🖨️ Empfohlene Druckeinstellungen (Snapmaker U1 — 0,4 mm Düse)</h4>
<ul>
  <li><strong>Material:</strong> <strong>PETG, ASA oder CF-PETG</strong> (kein PLA verwenden — verzieht sich bei Wärme/Sonne!)</li>
  <li><strong>Schichthöhe:</strong> 0,20 mm · <strong>Wände:</strong> 4 Perimeter (Plan 2 / GoTo: 5) · <strong>Infill:</strong> 30 % Gyroid (Plan 2 / GoTo: 35–40 %)</li>
  <li><strong>Stützen:</strong> Alle Spiegelzellen, Center Hub, Laufmuttern, Fokusspinne &amp; GoTo-Blöcke komplett stützenfrei. Bei den Outer Pods optional leichte Auto-Tree-Stützen unter der Motor-Aussparung &amp; Überlappungslasche.</li>
</ul>

<h4>⚠️ Sicherheitshinweis Sonne</h4>
<p><strong>NIEMALS</strong> ohne geprüfte Baader-AstroSolar-ND-5.0-Filterfolie vor allen 7 Spiegeln auf die Sonne richten! Sofortige Brand- und Erblindungsgefahr.</p>
""".strip()

SPACE_PROFILE_DESC_HTML = (
    "<p><strong>EN:</strong> Complete 8-plate Snapmaker U1 4-toolhead PETG multicolor profile for Hex7-114 "
    "(0.20 mm layer height, 4 walls, 30% Gyroid infill, 0.4 mm nozzle). Print Plate 2 (Outer Pods Pair) 3× for all 6 outer pods.</p>"
    "<p><strong>DE:</strong> Vollständiges 8-Platten Snapmaker U1 4-Toolhead PETG Mehrfarb-Profil für Hex7-114 "
    "(0,20 mm Schichthöhe, 4 Wände, 30 % Gyroid Infill, 0,4 mm Düse). Platte 2 (Outer Pods Paar) 3× für alle 6 äußeren Pods drucken.</p>"
)

PRINTABLES_LISTING_DE = """# Hex7 DIY-Teleskop (Plan 1: D114 & Plan 2: D203) — JWST-inspiriertes 7-Spiegel-Array + OnStepX GoTo (4-Farben Multicolor)

**Kategorie:** Gadgets / Wissenschaft & Astronomie (`Science & Engineering` / `Astronomy`)
**Lizenz:** Creative Commons — Attribution — ShareAlike 4.0 (`CC BY-SA 4.0`)
**Tags:** `telescope`, `astronomy`, `jwst`, `hex7`, `diy-telescope`, `multicolor`, `snapmaker-u1`, `esp32`, `onstepx`, `goto`, `maxwell-kinematics`, `petg`, `asa`, `open-source-hardware`, `optics`

---

## Überblick

**Hex7 (Polyscope)** ist ein vollständig parametrisches, aktiv gesteuertes **7-Spiegel-Wabenteleskop** nach dem Vorbild des **James-Webb-Weltraumteleskops (JWST)**. Sieben günstige sphärische Standardspiegel werden über **21 motorisierte 3-Punkt-Aktuatoren** (Maxwell-Kinematik) und ein ESP32-Kamera-Feedback automatisch auf einen gemeinsamen Primärfokus ausgerichtet.

Dieses Release enthält **alle 3 mechanischen Baugruppen**, komplett neu in **Build123d / OpenCASCADE B-Rep** konstruiert, auf **0,000 mm³ Kollisionsfreiheit** geprüft und als **4-Farben-Multicolor-Druckplatten** (für Snapmaker U1, Prusa XL / MMU, Bambu AMS) sowie klassische **Single-Color-STLs + STEP-Dateien** aufbereitet:

| Abschnitt / Baugruppe | Spiegel / Antrieb | Äq. Öffnung | Druckbett-Kompatibilität | Enthaltene Dateien |
|---|---|---:|---|---|
| **Plan 1: Hex7-114 (Kompakt)** | 7× `D114F900` + 21× `28BYJ-48` | **302 mm (12")** | 220×220 mm & **270×270 mm (Snapmaker U1)** | 8× U1-Platten (`.3mf`), 13× Einzel-STLs, `.step` |
| **Plan 2: Hex7-203 (Groß)** | 7× `D203F1600` + 21× `NEMA 17` + 30×30 Alu | **537 mm (21")** | **270×270 mm (einteilige Zellen!)** & 220×220 mm (`1/3`-Zelle) | 6× U1-Platten (`.3mf`), 8× Einzel-STLs, `.step` |
| **OnStepX Alt-Az GoTo-Antrieb** | GT2 2-Stufen (`103,1:1`) & PG5 (`203,4:1`) | Passend für Plan 1 & 2 | Alle Drucker ≥ 150×150 mm | 2× U1-Platten (`.3mf`), 4× Einzel-STLs, `.step` |

---

## Mechanische Highlights (verifiziert gegen B-Rep & DFM)

1. **Stufen-Überlappungsflansche (`Center Hub ↔ Outer Pod`):** Abgestufte M4-Überlappungsstöße (`Z = 0..5 mm` + `Z = 5..10 mm`) mit integrierten Sechskant-Muttertaschen — absolut kollisionsfrei und biegesteif verschraubbar.
2. **Konstruktiv vorgewinkelte Pods (flach auf `Z = 0,00 mm`):** Alle 6 äußeren Pods sind über einen soliden Keilsockel direkt auf den exakten Raytracing-Winkel vorgekippt (`4,09° / +9,4 mm` bei Plan 1; `3,99° / +16,2 mm` bei Plan 2) — die Aktuatoren übernehmen nur noch die präzise Feinjustage.
3. **Integrierte Anti-Rotations-Führungstürme:** Jede der 21 Spindelbohrungen besitzt eine direkt gedruckte U-Führungsschiene (0,30 mm Laufspiel pro Seite), damit sich die M3/M6-Laufmuttern beim Verfahren nicht mitdrehen.
4. **Exakter Truss-Winkel + Klemmfassungen:** Die 6 Streben-Aufnahmen an den Pods und am Fokusring sind trigonometrisch exakt gewinkelt (`3,18°` bei Plan 1 für Ø 16 mm Rohre; `3,15°` bei Plan 2 für Ø 20 mm Rohre) und mit geschlitzten M3/M4-Klemmschellen ausgestattet.
5. **Modularer 6-Segment-Fokusring:** Der Ø 296 mm (Plan 1) bzw. Ø 460 mm (Plan 2) Empfängerring besteht aus 6 identischen 60°-Überlappungssegmenten + 3 dünnen Spinnenarmen + zentraler Kamera-Nabe (`1,25"` & `RPi HQ Cam` bei Plan 1; `2"` bei Plan 2).
6. **Echte 3-Punkt-Maxwell-Kinematik:** Kegelpfanne (3 DOF) + radiale V-Nut (2 DOF) + eingesenkte Stahl-Unterlegscheibe (1 DOF) + 3 Zugfedern = absolut spielfreie, klemmfreie Lagerung.

---

## 4-Farben-Belegung (Snapmaker U1 / Multicolor)

Alle Farbakzente sind **0,60 mm tief bündig eingelassen** (3 Layer bei 0,20 mm Schichthöhe → minimale Werkzeugwechsel, 0,000 mm³ Überlappung!):

| Toolhead | Farbe (Hex) | Material | Funktion |
|---|---|---|---|
| **T1** | Mattschwarz (`#181A1E`) | PETG / ASA | Struktur-Chassis & Streulicht-Unterdrückung |
| **T2** | JWST-Gold (`#D4A017`) | PETG / ASA | Sechseckige Wabenrahmen, Segment-IDs (`#0–#6`), Winkel-Badges |
| **T3** | Titan-Silber (`#A8B0BA`) | PETG / ASA | M3/M6-Laufmuttern, Spindelkragen, Silikon-Klebemarkierungen |
| **T4** | Signal-Orange (`#E85D04`) | PETG / ASA | Ausrichtpfeile (`→ #0`), Maxwell-Kugelkuppen, Federanker & Sonnen-Warnring |

*(Single-Color-Druck: Einfach die `*_singlecolor.stl`-Dateien verwenden — alle funktionalen Geometrien sind identisch!)*

---

## Druckeinstellungen

| Parameter | Plan 1 (`Hex7-114`) | Plan 2 (`Hex7-203`) & GoTo |
|---|---|---|
| **Material** | **PETG, ASA oder CF-PETG** *(kein PLA!)* | **PETG, ASA oder CF-PETG** |
| **Düse / Schichthöhe** | `0,4 mm` / `0,20 mm` | `0,4 mm` / `0,20 mm` |
| **Wandlinien (Perimeter)** | `4` | `5` |
| **Infill** | `30 % Gyroid` | `35–40 % Gyroid` |
| **Stützen** | Keine *(nur bei Outer Pods optional leichte Auto-Tree-Stützen unter Motor-Tasche & Flansch)* | Keine *(nur bei Outer Wedge optional leichte Auto-Tree-Stützen)* |
| **Filamentbedarf (Plan 1 komplett)** | ca. `1.350 g` T1 Schwarz + `25 g` T2 Gold + `25 g` T3 Silber + `10 g` T4 Orange | ca. `4,5 kg` PETG komplett |

---

## Stückliste (Kurz-BOM Plan 1 — ca. 484 €)

- **7× Hauptspiegel `D114F900` sphärisch** (wichtig: *nicht* `D114F450`!) + neutrales Aquariensilikon (essigfrei!)
- **21× Schrittmotor `28BYJ-48` (5V) + `ULN2003`** + **21× Wellenkupplung 5→3 mm** + **2 m M3 Edelstahl-Gewindestange** + **30× M3 Messingmuttern** + **25× Zugfedern (0,6×6×25 mm)** + **7× M4 DIN 9021 Stahlscheiben**
- **1× ESP32 DevKit** + **6× MCP23017** (I²C `0x20–0x25`) + **5V/3A Netzteil**
- **6× Ø 16 mm Alu- oder Carbonrohre** (je ~920 mm) + M3/M4-Schrauben & Stoppmuttern
- **1× Prime-Focus-Kamera** (z. B. *Raspberry Pi HQ Camera IMX477* oder *SVBONY SV105 / IMX290*)

Vollständige Stücklisten (`BOM.md`), 3D-Raytracing-Skript (`scripts/optics_and_kinematics.py`) und fertige ESP32- & OnStepX-Firmwares befinden sich im zugehörigen GitHub-Repository.

---

## ⚠️ Wichtiger Sicherheitshinweis

**Niemals** ohne geprüfte **Baader AstroSolar ND 5.0** Filterfolie vor allen 7 Spiegeln in Richtung Sonne schwenken! `714 cm²` bis `2.266 cm²` gebündeltes Sonnenlicht entzünden sofort die Kamera und führen zu bleibender Erblindung.
"""

PRINTABLES_LISTING_EN = """# Hex7 DIY Telescope (Plan 1: D114 & Plan 2: D203) — JWST-Inspired Active 7-Mirror Array + OnStepX GoTo (4-Color Multicolor)

**Category:** Gadgets / Science & Engineering (`Astronomy`)
**License:** Creative Commons — Attribution — ShareAlike 4.0 (`CC BY-SA 4.0`)
**Tags:** `telescope`, `astronomy`, `jwst`, `hex7`, `diy-telescope`, `multicolor`, `snapmaker-u1`, `esp32`, `onstepx`, `goto`, `maxwell-kinematics`, `petg`, `asa`, `open-source-hardware`, `optics`

---

## Overview

**Hex7 (Polyscope)** is an open-source, actively aligned **7-mirror honeycomb telescope** inspired by the **James Webb Space Telescope (JWST)**. Seven affordable spherical mirrors are individually adjusted in Tip, Tilt, and Piston by **21 motorized stepper actuators** with true 3-point Maxwell kinematics and closed-loop ESP32 camera alignment.

All parts have been precision-engineered in **Build123d / OpenCASCADE B-Rep**, verified for **zero solid interference**, and packaged as ready-to-print **4-color Snapmaker U1 `.3mf` plates** (compatible with OrcaSlicer, Prusa XL/MMU, Bambu Studio) alongside single-color `.stl` and editable `.step` source files.

| Module | Mirrors & Actuators | Eq. Aperture | Build Plate Compatibility | Included Files |
|---|---|---:|---|---|
| **Plan 1: Hex7-114 (Compact)** | 7× `D114F900` + 21× `28BYJ-48` | **302 mm (12")** | 220×220 mm & **270×270 mm (Snapmaker U1)** | 8× U1 `.3mf` plates + Master Multi-Plate `.3mf`, STLs, STEPs |
| **Plan 2: Hex7-203 (Large)** | 7× `D203F1600` + 21× `NEMA 17` + 30×30 Alu | **537 mm (21")** | **270×270 mm (1-piece cells!)** & 220×220 mm (`1/3` bolted cell) | 6× U1 `.3mf` plates + Master Multi-Plate `.3mf`, STLs, STEPs |
| **OnStepX Alt-Az GoTo Drives** | 2-Stage GT2 (`103.1:1`) & PG5 (`203.4:1`) | Plan 1 & Plan 2 | Any ≥ 150×150 mm printer | 2× U1 `.3mf` plates, STLs, STEPs |

---

## Key Mechanical Engineering Highlights

1. **Zero-Collision Stepped M4 Lap-Joints (`Center Hub ↔ Outer Pod`):** Interlocking stepped flanges (`Z = 0..5 mm` + `Z = 5..10 mm`) with underside captive M4 hex nut pockets.
2. **Pre-Angled Flat-Bottom Wedge Pods:** All 6 outer pods sit 100% flat on `Z = 0.00 mm` and are pre-tilted to the exact 3D-raytraced optimum (`4.09° / +9.4 mm` for Plan 1; `3.99° / +16.2 mm` for Plan 2).
3. **Integrated Anti-Rotation Guide Towers:** Every spindle bore has a built-in U-channel guide rail (0.30 mm clearance per side) locking the traveling nut against rotation.
4. **Exact Trigonometric Truss Sockets + Pinch Clamps:** Bottom pods and top focus spider share the exact converging tube angle (`3.18°` for Plan 1 Ø 16 mm tubes; `3.15°` for Plan 2 Ø 20 mm tubes) with split M3/M4 pinch clamps.
5. **Modular 6-Segment Focus Spider Ring:** Fits on a standard 270×270 mm bed (assembled OD 296 mm for Plan 1 / 460 mm for Plan 2) using interlocking 60° bolted lap arcs + 3 thin rigid vanes + central camera hub (`1.25"` & RPi HQ Cam / `2"`).
6. **True 3-Point Maxwell Kinematics:** Cone socket (3 DOF) + radial V-groove (2 DOF) + recessed steel washer flat (1 DOF) preloaded by 3 tension springs = zero backlash, zero binding.

---

## 4-Color Toolhead Mapping (0.60 mm Flush Inlays)

| Toolhead | Color (Hex) | Material | Purpose |
|---|---|---|---|
| **T1** | Matte Black (`#181A1E`) | PETG / ASA | Structural chassis & stray-light suppression |
| **T2** | JWST Gold (`#D4A017`) | PETG / ASA | Hexagonal mirror bezels, segment IDs (`#0–#6`), tilt badges |
| **T3** | Titanium Silver (`#A8B0BA`) | PETG / ASA | M3/M6 actuator nuts, spindle collars, silicone glue target rings |
| **T4** | Signal Orange (`#E85D04`) | PETG / ASA | Center alignment arrows (`→ #0`), Maxwell ball domes, spring rings & solar warning collar |

*(Prefer single-color printing? Simply slice the `*_singlecolor.stl` files!)*

---

## Print Settings

- **Filament:** **PETG, ASA, or CF-PETG** *(do NOT use PLA — outdoor sunlight/heat will warp mirror collimation!)*
- **Nozzle / Layer Height:** `0.4 mm` / `0.20 mm`
- **Walls / Infill:** `4 walls` / `30% Gyroid` (Plan 1); `5 walls` / `35–40% Gyroid` (Plan 2 & GoTo Drives)
- **Supports:** Support-free for Center Hub, Mirror Cells, Actuator Nuts, Focus Spider & GoTo Drives; optional light Auto Tree support under the Outer Pod motor recess & lap tongue.

## ⚠️ Solar Safety Warning

**NEVER** point this telescope at the Sun without certified Baader AstroSolar ND 5.0 filters over all 7 mirrors! Focusing 714–2,266 cm² of sunlight will immediately ignite the camera and cause permanent eye injury.
"""

THINGIVERSE_PRINT_SETTINGS = """Printer Brand: Snapmaker
Printer: Snapmaker U1 (4-Toolhead SnapSwap, 270x270x270 mm) — also fits standard 220x220 mm printers!
Rafts: No
Supports: No (Optional light Tree Support only on Outer Pod underside motor cavity)
Resolution: 0.20 mm (0.4 mm nozzle)
Infill: 30% Gyroid (Plan 1) / 35-40% Gyroid (Plan 2 & GoTo Drives)
Walls / Perimeters: 4 (Plan 1) / 5 (Plan 2 & GoTo Drives)
Filament Material: PETG, ASA, or CF-PETG (DO NOT use PLA due to outdoor thermal warp!)
Filament Colors (4-Toolhead Multicolor):
  - T1: Matte Black (#181A1E) — Structure & anti-stray-light housing
  - T2: JWST Gold (#D4A017) — Hex bezels, segment IDs (#0-#6), tilt badges
  - T3: Titanium Silver (#A8B0BA) — Actuator nuts, spindle collars, silicone target rings
  - T4: Signal Orange (#E85D04) — Alignment arrows, Maxwell domes, spring rings, solar warning
"""

THINGIVERSE_TAGS = "telescope, astronomy, jwst, diy_telescope, hex7, mirror_array, active_optics, esp32, onstepx, goto_mount, multicolor, snapmaker_u1, petg, asa, maxwell_kinematics, open_source_hardware"


def build_releases() -> None:
    if RELEASES.exists():
        shutil.rmtree(RELEASES)

    space_dir = RELEASES / "snapmaker_space"
    printables_dir = RELEASES / "printables"
    thingi_dir = RELEASES / "thingiverse"
    for d in (
        space_dir / "gallery",
        space_dir / "model_files",
        printables_dir / "01_Plan1_Hex7_114_3MF_and_STL",
        printables_dir / "02_Plan2_Hex7_203_3MF_and_STL",
        printables_dir / "03_OnStepX_GoTo_Drives_3MF_and_STL",
        printables_dir / "04_Editable_STEP_CAD",
        printables_dir / "05_Gallery_Renders",
        thingi_dir / "files",
        thingi_dir / "images",
    ):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Copy gallery renders to all 3 platforms
    for dst_name, src_path in GALLERY_SOURCES:
        if not src_path.exists():
            raise FileNotFoundError(f"Missing render: {src_path}")
        shutil.copy2(src_path, space_dir / "gallery" / dst_name)
        shutil.copy2(src_path, printables_dir / "05_Gallery_Renders" / dst_name)
        shutil.copy2(src_path, thingi_dir / "images" / dst_name)

    # 2. Snapmaker Space Package
    shutil.copy2(
        PRINT_FILES / "plan1_hex7_114" / "Hex7_114_Snapmaker_U1_Complete_Multicolor.3mf",
        space_dir / "Hex7_114_Snapmaker_U1_Complete_Multicolor.3mf",
    )
    shutil.copy2(
        PRINT_FILES / "plan2_hex7_203" / "Hex7_203_Snapmaker_U1_Complete_Multicolor.3mf",
        space_dir / "model_files" / "Hex7_203_Snapmaker_U1_Complete_Multicolor.3mf",
    )
    shutil.copy2(
        PRINT_FILES / "goto_onstepx_mount" / "OnStepX_GoTo_Drives_Snapmaker_U1_Multicolor.3mf",
        space_dir / "model_files" / "OnStepX_GoTo_Drives_Snapmaker_U1_Multicolor.3mf",
    )
    # Also bundle Plan 1 single-color STLs + STEPs + Firmware/BOM into a clean zip for Space Raw Model Files!
    with zipfile.ZipFile(space_dir / "model_files" / "Hex7_Plan1_Plan2_GoTo_STL_and_STEP_Pack.zip", "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(PRINT_FILES.glob("**/*_singlecolor.stl")):
            zf.write(p, arcname=f"stl/{p.parent.parent.name}/{p.name}")
        for p in sorted(PRINT_FILES.glob("**/step/*.step")):
            zf.write(p, arcname=f"step/{p.parent.parent.name}/{p.name}")
        for extra in ("README.md", "BOM.md", "bom.csv", "scripts/optics_and_kinematics.py"):
            ep = ROOT / extra
            if ep.exists():
                zf.write(ep, arcname=f"docs/{ep.name}")

    space_meta = {
        "title": SPACE_TITLE,
        "category_id": 131,  # Education -> Astronomy
        "license_id": 3,     # CC BY-SA 4.0
        "language": "bilingual",
        "tags": [
            "snapmaker-u1", "multicolor", "telescope", "astronomy", "jwst",
            "hex7", "petg", "esp32", "onstepx", "goto", "diy", "optics",
        ],
        "profile_3mf": str(space_dir / "Hex7_114_Snapmaker_U1_Complete_Multicolor.3mf"),
        "profile_name": "Hex7-114_U1_4Color_PETG_8Plates",
        "profile_description_html": SPACE_PROFILE_DESC_HTML,
        "description_html": SPACE_DESCRIPTION_HTML,
        "cover_image": str(space_dir / "gallery" / GALLERY_SOURCES[0][0]),
        "gallery_images": [str(space_dir / "gallery" / name) for name, _ in GALLERY_SOURCES],
        "model_files": [
            str(space_dir / "model_files" / "Hex7_203_Snapmaker_U1_Complete_Multicolor.3mf"),
            str(space_dir / "model_files" / "OnStepX_GoTo_Drives_Snapmaker_U1_Multicolor.3mf"),
            str(space_dir / "model_files" / "Hex7_Plan1_Plan2_GoTo_STL_and_STEP_Pack.zip"),
        ],
    }
    (space_dir / "space_publish_manifest.json").write_text(
        json.dumps(space_meta, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (space_dir / "DESCRIPTION_BILINGUAL.html").write_text(SPACE_DESCRIPTION_HTML, encoding="utf-8")

    # 3. Printables Package
    for p in sorted((PRINT_FILES / "plan1_hex7_114" / "snapmaker_u1_plates").glob("*.3mf")):
        shutil.copy2(p, printables_dir / "01_Plan1_Hex7_114_3MF_and_STL" / p.name)
    shutil.copy2(
        PRINT_FILES / "plan1_hex7_114" / "Hex7_114_Snapmaker_U1_Complete_Multicolor.3mf",
        printables_dir / "01_Plan1_Hex7_114_3MF_and_STL" / "00_Hex7_114_All_8_Plates_Multicolor.3mf",
    )
    for p in sorted((PRINT_FILES / "plan1_hex7_114" / "stl").glob("*_singlecolor.stl")):
        shutil.copy2(p, printables_dir / "01_Plan1_Hex7_114_3MF_and_STL" / p.name)

    for p in sorted((PRINT_FILES / "plan2_hex7_203" / "snapmaker_u1_plates").glob("*.3mf")):
        shutil.copy2(p, printables_dir / "02_Plan2_Hex7_203_3MF_and_STL" / p.name)
    shutil.copy2(
        PRINT_FILES / "plan2_hex7_203" / "Hex7_203_Snapmaker_U1_Complete_Multicolor.3mf",
        printables_dir / "02_Plan2_Hex7_203_3MF_and_STL" / "00_Hex7_203_All_6_Plates_Multicolor.3mf",
    )
    for p in sorted((PRINT_FILES / "plan2_hex7_203" / "stl").glob("*_singlecolor.stl")):
        shutil.copy2(p, printables_dir / "02_Plan2_Hex7_203_3MF_and_STL" / p.name)

    for p in sorted((PRINT_FILES / "goto_onstepx_mount" / "snapmaker_u1_plates").glob("*.3mf")):
        shutil.copy2(p, printables_dir / "03_OnStepX_GoTo_Drives_3MF_and_STL" / p.name)
    shutil.copy2(
        PRINT_FILES / "goto_onstepx_mount" / "OnStepX_GoTo_Drives_Snapmaker_U1_Multicolor.3mf",
        printables_dir / "03_OnStepX_GoTo_Drives_3MF_and_STL" / "00_OnStepX_GoTo_All_2_Plates_Multicolor.3mf",
    )
    for p in sorted((PRINT_FILES / "goto_onstepx_mount" / "stl").glob("*_singlecolor.stl")):
        shutil.copy2(p, printables_dir / "03_OnStepX_GoTo_Drives_3MF_and_STL" / p.name)

    for p in sorted(PRINT_FILES.glob("**/step/*.step")):
        prefix = p.parent.parent.name
        shutil.copy2(p, printables_dir / "04_Editable_STEP_CAD" / f"{prefix}_{p.name}")

    (printables_dir / "PRINTABLES_LISTING_DE.md").write_text(PRINTABLES_LISTING_DE.strip() + "\n", encoding="utf-8")
    (printables_dir / "PRINTABLES_LISTING_EN.md").write_text(PRINTABLES_LISTING_EN.strip() + "\n", encoding="utf-8")
    shutil.copy2(ROOT / "BOM.md", printables_dir / "BOM_Plan1_D114.md")
    shutil.copy2(ROOT / "plans" / "BOM_d203_nema17.md", printables_dir / "BOM_Plan2_D203.md")
    shutil.copy2(ROOT / "plans" / "goto_mount_onstepx.md", printables_dir / "BOM_GoTo_OnStepX.md")

    # 4. Thingiverse Package (flat files/ folder + ready-to-upload ZIP!)
    for p in sorted(PRINT_FILES.glob("*/*.3mf")):
        shutil.copy2(p, thingi_dir / "files" / p.name)
    for p in sorted(PRINT_FILES.glob("**/stl/*_singlecolor.stl")):
        prefix = p.parent.parent.name
        shutil.copy2(p, thingi_dir / "files" / f"{prefix}_{p.name}")

    (thingi_dir / "THINGIVERSE_SUMMARY.md").write_text(PRINTABLES_LISTING_EN.strip() + "\n", encoding="utf-8")
    (thingi_dir / "THINGIVERSE_SUMMARY_DE.md").write_text(PRINTABLES_LISTING_DE.strip() + "\n", encoding="utf-8")
    (thingi_dir / "PRINT_SETTINGS.txt").write_text(THINGIVERSE_PRINT_SETTINGS.strip() + "\n", encoding="utf-8")
    (thingi_dir / "TAGS.txt").write_text(THINGIVERSE_TAGS + "\n", encoding="utf-8")

    # Create flat Thingiverse ZIP bundle
    t_zip = thingi_dir / "Hex7_JWST_DIY_Telescope_Thingiverse_Bundle.zip"
    with zipfile.ZipFile(t_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(thingi_dir.rglob("*")):
            if p.is_file() and p != t_zip:
                zf.write(p, arcname=str(p.relative_to(thingi_dir)))

    print("ALL 3 RELEASE PACKAGES BUILT:")
    print(f"  - Snapmaker Space : {space_dir}")
    print(f"  - Printables      : {printables_dir}")
    print(f"  - Thingiverse     : {thingi_dir} (ZIP: {t_zip.stat().st_size / (1024*1024):.1f} MB)")


if __name__ == "__main__":
    build_releases()
