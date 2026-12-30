---
title: "Hex7: Ein JWST-inspiriertes 7-Spiegel-Teleskop aus dem 3D-Drucker – Optik, CAD-Audit & 4-Farben-Druck auf dem Snapmaker U1"
subtitle: "Wie aus 7 günstigen Kugelspiegeln, 21 Schrittmotoren, echter Maxwell-Kinematik und einem 4-Toolhead-Drucker ein aktiv kollimierendes 12\"-Äquivalent-Teleskop entsteht."
date: "2026-12-30"
author: "Michael Plöckinger"
tags: ["3D-Druck", "Snapmaker U1", "Astronomie", "JWST", "Teleskop", "Build123d", "ESP32", "OnStepX", "Open-Source-Hardware"]
license: "CC BY-SA 4.0"
---

# Hex7: Ein JWST-inspiriertes 7-Spiegel-Teleskop aus dem 3D-Drucker

![Hex7-114 7-Spiegel-Wabenarray im Blender Cycles Studio-Render](../renders/01_hex7_114_chassis_hero_hero.png)

Das **James-Webb-Weltraumteleskop (JWST)** hat eine ganze Generation von Makern und Amateurastronomen fasziniert: Statt eines einzigen tonnenschweren Monolith-Spiegels bündeln viele sechseckige Einzelsegmente das Licht — jedes einzelne motorisiert und per Kamera-Feedback exakt auf einen gemeinsamen Brennpunkt ausgerichtet.

Genau diese Idee steckt hinter **Hex7 (Polyscope)**: Kann man ein aktiv kollimierendes **7-Spiegel-Wabenteleskop** mit günstigen Standardspiegeln, einem **ESP32**, **21 kleinen Schrittmotoren** und einem modernen Mehrfarb-3D-Drucker wie dem **Snapmaker U1** tatsächlich bauen?

In diesem Beitrag zerlegen wir das gesamte Projekt sauber in **sechs verständliche Abschnitte** — von der ehrlichen physikalischen Machbarkeit über den radikalen CAD-Umbau (inkl. 8 gefundener Konstruktionsfehler!) bis hin zu den fertigen 4-Farben-Druckplatten, Blender-Renders und der optionalen **OnStepX-GoTo-Montierung**.

---

## Abschnitt 1: Optik & Physik – Was funktioniert wirklich (und wo sind die Grenzen)?

Bevor das erste Gramm Filament gedruckt wird, entscheidet das 3D-Raytracing (`scripts/optics_and_kinematics.py`). Das Projekt deckt **zwei Ausbaustufen** ab:

| Merkmal | Plan 1: **Hex7-114 (Kompakt)** | Plan 2: **Hex7-203 (Groß)** |
|---|---|---|
| **Spiegel (7×)** | `D114F900` sphärisch (~30 €/Stk.) | `D203F1600` sphärisch (~139 €/Stk.) |
| **Lichtsammelfläche** | **714,5 cm²** (äq. **302 mm / 12"**) | **2.265,6 cm²** (äq. **537 mm / 21,1"**) |
| **Baugröße / Gewicht** | Ø 37 cm × 0,92 m (~6 kg) | Ø 68 cm × 1,65 m (~25 kg) |
| **Kippwinkel Außenring / `z0`** | **`4,09°`** / **`+9,4 mm`** | **`3,99°`** / **`+16,2 mm`** |
| **Außenring RMS-Spot** | `115,3 µm` (`26,4"`) | `196,3 µm` (`25,3"`) |
| **Chassis & Antriebe** | 100 % 3D-Druck + `21× 28BYJ-48` (M3) | 30×30 Alu-Rahmen + `21× NEMA 17` (M6) |
| **Schrittauflösung am Himmel** | **`0,75"` / Halbschritt** (`3,26 µm` Fokus) | **`1,19"` / 1/16-Schritt** (`9,26 µm` Fokus) |
| **Gesamtbudget ca.** | **~484 €** | **~1.530 €** |

### Zwei goldene Optik-Regeln vor dem Einkauf
1. **Unbedingt die lange Brennweite (`F = 900 mm` bzw. `F = 1600 mm`) wählen:** Bei `D114F450` verdoppelt sich der Kippwinkel der äußeren 6 Spiegel von `4,09°` auf `8,27°`. Dadurch explodiert der Off-Axis-Astigmatismus auf das Vierfache (`2,35 mm` Unschärfefleck statt `0,60 mm`).
2. **Ehrliche Erwartungshaltung:** Weil Standard-Kugelspiegel um ~4° gekippt werden und ein 3D-Druck-Chassis thermisch im Mikrometer- statt Nanometer-Bereich arbeitet, addieren sich die 7 Lichtkegel **inkohärent**. Das bedeutet: **7× mehr Photonen** für Photometrie (Exoplaneten-Transits, veränderliche Sterne), Faser-Spektroskopie, Lichtfluss-Experimente und als spektakulärer JWST-Auto-Alignment-Demonstrator — *kein* hochauflösender Planeten-Astrograph.

> **Kamera direkt im Primärfokus statt Fangspiegel:** Bei einem effektiven Öffnungsverhältnis von `f/2,43` bräuchte ein Newton-Fangspiegel über 85 mm kleine Achse und würde fast den gesamten Mittelspiegel abschatten. Eine kompakte **Prime-Focus-Kamera** (z. B. *Raspberry Pi HQ Camera IMX477* oder *SVBONY SV105*) direkt vorne in der 3-Arm-Spinne blockiert nur **3,5 %** (Plan 1) bzw. **1,6 %** (Plan 2) der Gesamtfläche — und liefert gleichzeitig das Live-Bild für die automatische 7-Spiegel-Ausrichtung!

![Vollständiges Hex7-114 Teleskop mit 6 Carbon-Truss-Streben und Fokusspinne bei Z=900 mm](../renders/02_hex7_114_full_telescope_hero.png)

---

## Abschnitt 2: Engineering-Audit – 8 reale CAD-Fehler in den ersten Entwürfen gefunden & behoben

Für die Druckfreigabe auf dem **Snapmaker U1 (270 × 270 × 270 mm)** haben wir die ursprünglichen OpenSCAD-Entwürfe systematisch per B-Rep-Geometrie-Audit (`OpenCASCADE` / `gemcad_check_step`) geprüft. Das Ergebnis war ein Lehrstück dafür, warum echte Verifikation vor dem Drucken unbezahlbar ist — **8 konkrete Konstruktionsfehler** wurden aufgedeckt und in einer komplett neuen parametrischen **Build123d / OpenCASCADE B-Rep-Konstruktion** behoben:

| # | Bauteil | Gefundener Defekt im Erstentwurf | Gelöste B-Rep-Konstruktion (v2) |
|---:|---|---|---|
| 1 | `center_hub ↔ outer_pod` | **Massiv-Kollision:** Beide Verbindungsflansche belegten gleichzeitig `Z = 0..10 mm` im Bereich `X = 60..72 mm`. | **Abgestufter M4-Überlappungsstoß** (`center_hub` `Z = 0..5 mm`, `outer_pod` `Z = 5..10 mm`) mit eingesenkten Sechskant-Muttertaschen — **0,000 mm³ Überlappung**. |
| 2 | `outer_pod` | **Schwebender Körper:** Durch `+9,5 mm` Vorversatz & `-4,09°` Kippung schwebte der gesamte Pod 5–14 mm in der Luft. | **Solider Keilsockel plan auf `Z = 0,00 mm`** mit gewichtsoptimierter Motor-Aussparung darunter — mechanisch steif & sauber druckbar. |
| 3 | `actuator_pod` & `nut` | **Fehlende Verdrehsicherung:** Die Laufmutter hatte eine Nase, der Pod aber keine Führungsnut — die Mutter hätte sich einfach mitgedreht! | **Integrierte U-Führungstürme** direkt neben jeder der 21 Spindelbohrungen (`0,30 mm` Laufspiel pro Seite, `1,0 mm` Endfreiheit). |
| 4 | Truss-Aufnahmen | **Winkelfehler (`5,5°` statt `3,18°`):** Auf 900 mm Länge hätten die 6 Rohre den Fokusring um **36,6 mm verfehlt**! Außerdem fehlte eine Klemmung. | **Exakte Trigonometrie** an beiden Enden (`3,18°` für Plan 1 Ø 16 mm, `3,15°` für Plan 2 Ø 20 mm) + geschlitzte **M3/M4-Klemmschellen**. |
| 5 | `focus_spider` | **Zu groß fürs Druckbett:** Ø 296 mm (Plan 1) und Ø 460 mm (Plan 2) sprengten das 270×270-mm-Bett des Snapmaker U1. | **Modularer 6-Segment-Ring** aus identischen 60°-Überlappungsbögen + 3 dünnen Spinnenarmen + zentraler Kamera-Nabe. |
| 6 | `mirror_cell_203_third` | **Keine Schraublaschen:** Der 120°-Schnitt teilte den Ring nur durch, ohne jede Verbindungsmöglichkeit. | **Einteilige 203-mm-Zelle für den U1** (`Ø 230 mm` passt am Stück!) *plus* echte abgestufte M4-Überlappungsstöße für 220×220-mm-Drucker. |
| 7 | `outer_wedge_203` | **Luftspalt im Keil:** Zwischen 10-mm-Sockel und 16,2-mm-Deck klaffte auf der hohen Seite eine Lücke. | **Durchgehender massiver `3,99°`-Keilblock** bis `Z = 0,00 mm` mit 4× M6-Montagepunkten für 30×30-Aluprofile. |
| 8 | `goto_gt2_drive_brackets` | **Zu flache Lagertasche** (`8 mm` für 2× `7 mm` 608ZZ-Lager) & falsch orientierte Versteifungsrippen. | **Volle `16,5 mm`-Lagerbuchse** für zwei gestapelte 608ZZ-Lager + echte dreieckige Seiten-Knotenbleche. |

![Explosionsdarstellung von Center Hub, Outer Pod, Anti-Rotations-Führung, Maxwell-Laufmuttern und Spiegelzelle #0](../renders/04_hex7_114_mated_exploded_hero.png)

---

## Abschnitt 3: Funktionaler 4-Farben-Druck auf dem Snapmaker U1 (JWST-Ästhetik trifft Montagehilfe)

Mit den **4 unabhängigen SnapSwap-Toolheads (T1–T4)** des Snapmaker U1 lässt sich Mehrfarbdruck praktisch ohne Filament-Abfall („Poop“) nutzen — besonders wenn alle Farbakzente als **0,60 mm tiefe, bündige Inlays** (3 Layer bei 0,20 mm Schichthöhe, exakt `0,000 mm³` Überlappung) konstruiert werden.

Statt reiner Deko erfüllt jede der 4 Farben eine echte **optische oder mechanische Funktion**:

- **T1 — Mattschwarz (`#181A1E`, PETG/ASA):** Gesamtes Struktur-Chassis, Spiegelzellen & Fokusspinne. Das matte Schwarz schluckt Streulicht zuverlässig.
- **T2 — JWST-Gold (`#D4A017`, PETG/ASA):** Die charakteristischen sechseckigen Wabenrahmen um jede Spiegelzelle, die **Segmentnummern `#0` bis `#6`**, die Winkel-Badges (`4.09°` / `3.99°`) und die Typenschilder (`HEX7-114`, `GT2 AZ`, `PG5 AZ`).
- **T3 — Titan-Silber (`#A8B0BA`, PETG/ASA):** Alle 21 Aktuator-Laufmuttern (so erkennt man im Dunkeln mit Rotlicht sofort die Spindelhöhe!), Spindelkragen, Klemmring-Markierungen und die **3 runden Klebe-Zielringe** am Boden jeder Spiegelzelle für das neutrale Aquariensilikon.
- **T4 — Signal-Orange (`#E85D04`, PETG/ASA):** Ausrichtungs-Pfeile (`→ #0`) Richtung Mittelspiegel, die hochkontrastigen **Maxwell-Kugelkuppen** auf jeder Laufmutter, die Federanker-Ösen und der **Warnring rund um den Primärfokus** (*Niemals ohne Filter auf die Sonne!*).

![Modularer 6-Segment-Fokusring mit abgestuften Überlappungsstößen, Klemmschellen und 4-Farben-Codierung](../renders/03_hex7_114_focus_spider_detail_hero.png)

### Übersicht aller Snapmaker-U1-Druckplatten (Plan 1: Hex7-114)

Alle 8 Platten sind als fertige Einzel-`.3mf` und als kombiniertes Multi-Plate-Projekt (`Hex7_114_Snapmaker_U1_Complete_Multicolor.3mf`) mit `0,20 mm` Schichthöhe, `4` Wandlinien und `30 %` Gyroid-Infill in **PETG/ASA** (kein PLA!) validiert:

| Platte | Inhalt | Anzahl Drucke | Maße (X × Y × Z) | Geschätztes PETG |
|---:|---|---:|---|---:|
| **Platte 1** | `1× Center Hub` + `3× Actuator Nut M3` | **1×** | `136 × 172 × 25 mm` | `~94 g` |
| **Platte 2** | `2× Outer Pod (4,09°)` | **3×** *(ergibt 6 Pods)* | `156 × 233 × 38 mm` | `~227 g` *(×3 = 682 g)* |
| **Platte 3** | `Mirror Cell #0` + `Mirror Cell #1` | **1×** | `259 × 132 × 12 mm` | `~127 g` |
| **Platte 4** | `Mirror Cell #2` + `Mirror Cell #3` | **1×** | `259 × 132 × 12 mm` | `~127 g` |
| **Platte 5** | `Mirror Cell #4` + `Mirror Cell #5` | **1×** | `259 × 132 × 12 mm` | `~127 g` |
| **Platte 6** | `Mirror Cell #6` + `18× Actuator Nut M3` | **1×** | `234 × 190 × 13 mm` | `~79 g` |
| **Platte 7** | `Focus Spider Hub` + `3× Vanes` + `3× Arcs` | **1×** | `253 × 196 × 18 mm` | `~158 g` |
| **Platte 8** | `3× Focus Spider Arcs` (zweite Hälfte) | **1×** | `192 × 174 × 18 mm` | `~113 g` |

**Gesamtverbrauch Plan 1 (komplettes 7-Spiegel-Teleskop):** ca. **1,51 kg PETG** (davon ~1,45 kg T1 Mattschwarz + ~60 g zusammen für die Akzentfarben T2 Gold, T3 Silber, T4 Orange!).

---

## Abschnitt 4: Upgrade-Pfad – Plan 2 (`Hex7-203`, 537 mm Äquivalent) & OnStepX GoTo-Montierung

Wer mehr Licht will, findet im selben Repository das komplette **Plan-2-Paket (`Hex7-203`)**: Sieben **203-mm-Spiegel (`F = 1600 mm`)** auf einem starren 30×30-mm-Aluprofil-Rahmen mit `21× NEMA 17` und selbsthemmenden `M6`-Edelstahlspindeln (`Shared STEP/DIR` über nur 2× `MCP23017`). Dank des großen 270×270-mm-Betts druckt der **Snapmaker U1 sogar die kompletten 203-mm-Spiegelzellen in einem einzigen Stück!** Für kleinere 220×220-mm-Drucker liegt zusätzlich eine sauber verschraubbare `1/3`-Segment-Zelle bei.

![Plan 2 Hex7-203 7-Spiegel-Chassis mit 537 mm äquivalenter Öffnung](../renders/05_hex7_203_chassis_hero_hero.png)

### Spielfreie Alt-Az-Nachführung mit OnStepX
Damit alle 7 Spiegel entspannt auf einen ruhenden Stern ausgerichtet werden können, enthält das Projekt fertige **OnStepX-Antriebsblöcke** für ein günstiges `FYSETC E4` Board (ESP32 + 4× TMC2209 + WLAN für Stellarium & SkySafari):
- **Plan 1 (`GT2 2-Stufen`, `103,1:1`):** Nutzt normale 5-€-NEMA-17-Motoren mit `16Z → 60Z` Zwischenwelle (2× 608ZZ) auf ein `Ø 280 mm` Rad → **`1,96"`/Mikroschritt** (~135 € Zusatzbudget).
- **Plan 2 (`NEMA 17 PG5`, `203,4:1`):** Metall-Planetengetriebe (`5,18:1`) + 10-mm-GT2-Riemen auf `Ø 500 mm` Räder → **`1,00"`/Mikroschritt** (~215 € inkl. Multiplex-Rockerbox).

![OnStepX Alt-Az GoTo-Antriebsblöcke für Plan 1 (GT2 2-Stufen) und Plan 2 (PG5 Planetengetriebe)](../renders/06_onstepx_goto_drives_hero_hero.png)

---

## Abschnitt 5: Elektronik, Firmware & Closed-Loop Auto-Alignment

1. **Spiegel-Steuerung (Plan 1):** Ein einzelner `ESP32` steuert über seinen I²C-Bus (`GPIO 21/22`) sechs `MCP23017`-Expander (`0x20`–`0x25`, 96 GPIOs) und damit alle `21× ULN2003` + `28BYJ-48`. Alle Motoren werden **sequenziell** angesteuert und danach komplett **stromlos** geschaltet — das selbsthemmende M3-Gewinde hält die Position ohne Wärme-Flimmern („Tube Currents“), und ein einfaches `5V / 3A`-Netzteil genügt.
2. **Backlash-Kompensation:** Das Getriebespiel des 28BYJ-48 (~4°) wird per Firmware eliminiert, indem jede Zielposition nach einem kurzen Rücklauf immer aus derselben (ziehenden) Richtung angefahren wird.
3. **JWST-Deployment im Garten (3 Schritte):**
   - **Wiggle-Test:** Teleskop auf einen hellen Stern oder eine künstliche Punkt-LED (≥ 25 m) richten. `TILT m 80 0` kippt Spiegel `#m` gezielt → die Prime-Focus-Kamera identifiziert eindeutig, welcher der 7 Lichtpunkte wandert.
   - **Superposition:** Jeden Spiegel per `TILT` nacheinander ins Ziel-Fadenkreuz fahren, bis alle 7 Abbilder exakt übereinanderliegen.
   - **Piston-Fokus-Sweep:** Pro Spiegel `PISTON m ±50` fahren, bis der Spot-Durchmesser (FWHM) minimal ist.

---

## Abschnitt 6: Downloads, Open-Source-Dateien & Sicherheit

Alle geprüften 3D-Druckdateien (`.3mf` für Snapmaker U1 / OrcaSlicer, Single-Color-`.stl`s, editierbare `.step`-CAD-Modelle), Stücklisten (`BOM.md`), das Python-Raytracing-Skript und die ESP32-/OnStepX-Firmwares stehen frei unter **CC BY-SA 4.0** zur Verfügung:

- **Snapmaker Space:** Fertiges Multi-Plate-U1-4-Farben-Profil (`Hex7_114_Snapmaker_U1_Complete_Multicolor.3mf`) + Plan 2 & GoTo-Dateien
- **Printables & Thingiverse:** Strukturierte Einzelplatten, Single-Color-STLs, STEP-Quellen & komplette Druckprofile
- **GitHub (`polyscope`):** Komplette Build123d-CAD-Skripte (`cad_u1/`), Raytracing (`scripts/`), Firmware (`firmware/`) und BOMs

> **⚠️ Abschließender Sicherheitshinweis (Sonne):**
> Richte dieses Teleskop **niemals** ungeschützt in Richtung Sonne! Bereits die kompakte Plan-1-Variante sammelt über **714 cm²** Sonnenlicht (Plan 2: **2.266 cm²**, > 200 W im Fokus). Ohne zertifizierte **Baader AstroSolar ND 5.0**-Filterfolie vor *allen 7 Spiegeln* besteht sofortige Brand- und Erblindungsgefahr.

*Clear Skies & viel Spaß beim Drucken und Bauen!*
