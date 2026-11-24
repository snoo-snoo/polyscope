# Plan 2: Hex7-203 DIY-Teleskop (`7× D203F1600` + `21× NEMA 17`)

Vollständiger Bauplan für das große 7-Spiegel-Array auf Basis des **Skyoptikst `203 mm F/1600` Kugelspiegels** (eBay `800420732685`, 139 €/Stück) mit **21× NEMA-17-Schrittmotoren** (5er-Pack à 25 €), **M6-Edelstahlspindeln** und **30×30-mm-Aluprofil-Rahmen** + 3D-gedruckten Adaptern.

---

## 1. Direktvergleich: Plan 1 (`D114F900`) vs. Plan 2 (`D203F1600`)

| Merkmal | Plan 1: `7× D114F900` (`README.md`) | Plan 2: `7× D203F1600` *(dieser Plan)* |
|---|---|---|
| **Spiegel** | 7× `114 mm / F 900 mm` sphärisch (29,99 €) | 7× `203 mm / F 1600 mm` sphärisch (139,00 €) |
| **Äquivalente Öffnung** | **302 mm (12 Zoll)** (`715 cm²`) | **537 mm (21,1 Zoll)** (`2266 cm²`) |
| **Gesamtgröße (Ø × Länge)** | `37 cm × 0,92 m` | **`68 cm × 1,65 m`** |
| **Kippwinkel Außenring / `z0`** | `4,09°` / `+9,4 mm` | **`3,99°`** / **`+16,2 mm`** |
| **Außenring RMS-Spot** | `115 µm` (`26,4"`) | `196 µm` (`25,3"`) |
| **Außenring Max. Spot-Ø** | `0,60 mm` (`136"`) | `0,98 mm` (`127"`) |
| **Chassis-Bauweise** | 100 % 3D-Druck (PETG/ASA) | **30×30 Alu-Nutprofil** + 3D-Druck-Zellen/Keile |
| **Antrieb (21 Achsen)** | `28BYJ-48` + M3 *(oder NEMA 17)* | **`21× NEMA 17`** + M6-Edelstahlspindel |
| **Elektronik** | `ESP32` + `6× MCP23017` + `21× ULN2003` | **`ESP32` + `2× MCP23017`** + `21× A4988/TMC2209` |
| **Gesamtgewicht** | **~6 kg** *(~9 kg mit NEMA 17)* | **~24–27 kg** *(benötigt Dobson-Rockerbox)* |
| **Gesamtbudget ca.** | **~484 €** *(~600 € mit NEMA 17)* | **~1.530 €** *(inkl. Alu-Rahmen & Rockerbox)* |

---

## 2. Optik-Analyse (`7× D203F1600` sphärisch)

Exakte Ergebnisse aus `scripts/optics_and_kinematics.py --preset d203`:

- **Geometrie:** 1 Mittelspiegel (`r = 0 mm`) + 6 äußere Spiegel auf Ringradius **`r = 222 mm`** (19 mm Spalt für Spiegelzelle/Rand). Äußerer Spiegeldurchmesser `647 mm`, effektives Öffnungsverhältnis **`f/2,47`**.
- **Optimaler Außenring-Kippwinkel:** **`3,99°`** nach innen bei **`z0 = +16,2 mm`** Vorversatz.
- **Abbildungsleistung:**
  - Mittelspiegel (`r = 0 mm`): `24,9 µm` RMS (`3,2"`), Max-Spot `102 µm` (`13,2"`), Airy-Scheibchen `10,6 µm` (`1,36"`).
  - Außenring (`r = 222 mm`): `196,3 µm` RMS (`25,3"`), Max-Spot `982 µm` (`126,7"`).
- **Empfänger vorne (Prime-Focus bei `F = 1600 mm`):**
  - Eine zentrale Kamera-Nabe (`Ø 68 mm`) blockiert nur `11 %` des Mittelspiegels = **`1,6 %` der gesamten Spiegelfläche**!
  - Ein seitlicher Newton-Fangspiegel bräuchte bei `f/2,47` über `140 mm` kleine Achse — daher **zwingend Prime-Focus-Kamera direkt vorne** (z. B. IMX290 / IMX462 / RPi HQ Cam oder fasergekoppelter Spektrograf).
- **Wichtige Grenzen (identisch zu Plan 1):**
  - Inkohärente Überlagerung (kein Nanometer-Phasing → 7× mehr Licht, keine 537-mm-Beugungsauflösung) und Off-Axis-Astigmatismus (~1 mm Spot) → hervorragend für **Photometrie, Spektroskopie, Lichtsammlung und aktives JWST-Demonstrations-Teleskop**, nicht für hochauflösende Planetenfotografie.
  - **Sicherheit:** `2266 cm²` Spiegelfläche erzeugen bei direktem Sonnenlicht **> 200 W thermische Leistung** im Fokus → **niemals** ungeschützt in Richtung Sonne schwenken (nur mit 7× geprüfter Baader-AstroSolar-ND-5.0-Folie!).

---

## 3. Mechanik & Antrieb: `21× NEMA 17` + `M6` + Aluprofil-Rahmen

### Warum kein reines 3D-Druck-Chassis bei 203 mm?
- 7 Glasspiegel à ~1,9 kg wiegen allein **~13,5 kg**, dazu kommen **3–6 kg für 21× NEMA 17** (Pancake 23 mm: ~3,0 kg; Standard 40 mm: ~5,9 kg).
- Ein ~70 cm großer Kunststoffrahmen würde sich unter ~20 kg Eigengewicht beim Schwenken um mehrere Millimeter durchbiegen.
- **Lösung:** Ein starrer, verschraubter **Sechseck-Rahmen aus 30×30-mm-Alu-Nutprofilen (Nut 8)** trägt das gesamte Gewicht. 3D-gedruckte Teile (PETG/ASA) übernehmen nur noch die präzisen Adapter:
  - **6× `outer_wedge_mount`** (vorgewinkelt auf exakt `3,99°` und `+16,2 mm` Piston, direkt auf die Alu-Profile geschraubt)
  - **7× `mirror_cell_203`** (in 3 verschraubbaren Segmenten gedruckt → passt auf jedes 220×220-mm-Druckbett!)
  - **21× `m6_actuator_nut`** (mit eingepresster M6-Messingmutter und Kugelkuppe)

### 3-Punkt-Kinematik & Spindelwahl (wichtig!)
- **Aufhängungsradius `R_mount = 72 mm`** (`0,71 × R_Spiegel` → optimaler Bessel-Stützkreis gegen Glasdurchbiegung; Abstand zwischen den 3 NEMA-17-Motoren beträgt komfortable `124,7 mm`).
- **Gewinde: `M6` Edelstahl (Steigung `1,0 mm`) — KEINE `TR8×8`!**
  - `TR8×8` (8 mm Steigung) ist **nicht selbsthemmend** → beim Abschalten rutschen die 2-kg-Spiegel durch Eigengewicht + Federkraft ab!
  - `M6` (1,0 mm Steigung) mit Messingmutter ist **100 % selbsthemmend**: Motoren werden nach jeder Fahrt stromlos geschaltet (`ENABLE = HIGH`).
  - **Auflösung (1/16 Mikroschritt, 3200 Schritte/U):** **`0,3125 µm/Schritt`** → **`1,19"` Strahlversatz** (`9,3 µm` in der Brennebene bei 1600 mm). Selbst der maximale Vollschritt-Rastsprung beim Abschalten (`±2,5 µm`) beträgt nur `±9,5"` (< 1/13 des optischen Spots).

### Clevere Elektronik für 21× NEMA 17 (Shared `STEP`/`DIR`)
Statt 63 Pins am Mikrocontroller braucht die Schaltung nur **4 Pins am ESP32**:
- Alle 21 Treiber (`A4988` / `DRV8825` / `TMC2209`) teilen sich **1 gemeinsames `STEP`-Signal** (`GPIO 18`) und **1 gemeinsames `DIR`-Signal** (`GPIO 19`).
- Die 21 **`ENABLE`-Pins** (active-LOW) hängen an **`2× MCP23017`** über I²C (`GPIO 21/22`, Adressen `0x20` und `0x21`, 32 GPIOs).
- Es wird immer **genau 1 Motor gleichzeitig** aktiviert (`ENABLE = LOW`), verfahren und sofort wieder deaktiviert → ein einfaches **`12V / 3A`-Netzteil** genügt völlig (Stromspitze < 1,5 A)!
- Firmware liegt fertig in `firmware/nema17_shared_step_esp32/nema17_shared_step_esp32.ino`.

---

## 4. Kurze Bauanleitung (6 Schritte)

1. **Alu-Sechseckrahmen bauen:**
   - 30×30-mm-Aluprofile (Nut 8) zu einem zentralen Kreuz + äußerem Sechseckring (~680 mm Ø) mit 60°-/90°-Winkeln und Nutensteinen M6 starr verschrauben.
   - Direkt eine einfache **Dobson-Rockerbox** aus 18-mm-Birkenmultiplex darunter planen (~25 kg lassen sich damit butterweich von Hand schwenken).
2. **3D-Teile aus PETG/ASA drucken (`cad/hex7_d203_nema17.scad`):**
   - `1× center_plate_203` (0° Neigung) und `6× outer_wedge_203` (konstruktiv um **3,99° vorgewinkelt** und **+16,2 mm vorgezogen**).
   - `7× mirror_cell_203` (als einteiliger Ring auf ≥ 240-mm-Bett oder als `mirror_cell_203_third` 21× drucken und zu 7 stabilen Ringen mit M4 verschrauben).
   - `21× actuator_nut_m6` (M6-Messingmutter einpressen) + `1× focus_spider_203` (für 20-mm-Carbonrohre).
3. **21× NEMA 17 + M6-Spindeln montieren:**
   - Motoren (empfohlen: 23-mm-Pancake-NEMA-17 zur Gewichtseinsparung) von unten an die 7 Basisplatten schrauben.
   - `5 → 6 mm` Alu-Wellenkupplungen + je `70 mm` lange M6-Edelstahl-Gewindestangen montieren, `actuator_nut_m6` aufdrehen.
4. **Spiegel spannungsfrei einkleben & vorspannen:**
   - Jeden 203-mm-Spiegel auf **3 Punkten neutralem Aquariensilikon** (je ~12 mm Ø, 2–3 mm dick, bei 120° auf Radius ~70 mm) in die `mirror_cell_203` kleben, 24–48 h liegend aushärten lassen. Zusätzlich 3 lose Sicherungsclips mit 1 mm Luft über dem Glasrand anbringen (Fallsicherung bei Horizontschwenk!).
   - Zelle auf die 3 M6-Kugelspindeln (Maxwell-Kinematik: Kegel, V-Nut, M6-Stahlscheibe) setzen und mit **3 kräftigen Zugfedern** (~10–15 N je Feder) vorspannen.
5. **Carbon-Truss (1,62 m) & Prime-Focus-Kamera:**
   - 6× `20×18 mm` Carbonrohre (je ~1620 mm) verbinden die 6 Ecken des Alu-Rahmens mit dem vorderen `focus_spider_203`.
   - Kamera ohne Objektiv in die zentrale Nabe setzen, Sensorabstand zu Spiegel #0 auf ca. `1600 mm` justieren.
6. **Elektronik verdrahten, `Vref` einstellen & Auto-Alignment:**
   - `2× MCP23017` (`0x20`, `0x21`) an ESP32-I²C, gemeinsames `STEP`/`DIR` an alle 21 Treiber, `MS1/MS2/MS3` fest auf `1/16` Mikroschritt brücken, **Strombegrenzung (`Vref`)** an jedem Treiber auf ~0,7–0,9 A stellen.
   - `firmware/nema17_shared_step_esp32/nema17_shared_step_esp32.ino` flashen.
   - Auf einen hellen Stern oder Punkt-LED (≥ 40 m Abstand) richten → per `TILT`-Wiggle-Test alle 7 Spots zuordnen → ins Zentrum überlagern → per `PISTON` jeden Spiegel individuell fokussieren.
