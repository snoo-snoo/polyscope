# Hex7 DIY-Teleskop — JWST-inspiriertes 7-Spiegel-Array (Plan 1: D114 & Plan 2: D203)

Dieses Repository enthält **zwei vollständige Baupläne** für ein aktiv gesteuertes, segmentiertes 7-Spiegel-Teleskop (je 3 motorisierte Punkte pro Spiegel) inklusive Stücklisten (`BOM`), parametrischer `OpenSCAD`-Modelle, 3D-Raytracing-Skript (`Python`) und `ESP32`-Firmware:

| Plan | Spiegel (7×) | Äq. Öffnung | Größe / Gewicht | Chassis & Antriebe | Budget ca. | Details |
|---|---|---:|---|---|---:|---|
| **Plan 1: Hex7-114 (Kompakt)** | `D114F900` sphärisch (eBay `144600006726`, 29,99 €) | **302 mm (12")** | `37 cm × 0,92 m`, ~6 kg | 100 % 3D-Druck + `21× 28BYJ-48` *(opt. NEMA 17)* | **~484 €** | Unten + [`BOM.md`](BOM.md) |
| **Plan 2: Hex7-203 (Groß)** | `D203F1600` sphärisch (eBay `800420732685`, 139,00 €) | **537 mm (21")** | `68 cm × 1,65 m`, ~25 kg | 30×30 Alu-Rahmen + `21× NEMA 17` + M6 | **~1.530 €** | [`plans/plan_d203_f1600_nema17.md`](plans/plan_d203_f1600_nema17.md) + [`plans/BOM_d203_nema17.md`](plans/BOM_d203_nema17.md) |

---

## Plan 1 (`7× D114F900`): Machbarkeitsanalyse — Ist das möglich?

**Kurzantwort: Ja — als aktives Lichtsammler-, Photometrie-, Spektroskopie- und Selbst-Kollimations-Teleskop funktioniert es sehr gut.** Für scharfe Planeten-/Deep-Sky-Astrofotografie auf 12-Zoll-Niveau gibt es jedoch **zwei harte physikalische Grenzen**, die man vor dem Kauf kennen muss.

### Welche eBay-Variante wählen?
Im verlinkten Angebot `144600006726` gibt es zwei Varianten:
- **`D114F900` (sphärisch, f/7,9, inkl. 25×35 mm Fangspiegel) — UNBEDINGT DIESE NEHMEN!**
- **`D114F450` (parabolisch, f/3,95) — NICHT für das Direkt-Kipp-Array geeignet.** Durch die halbe Brennweite verdoppelt sich der Kippwinkel der äußeren Spiegel auf **8,27°**, wodurch Astigmatismus und Koma rund **4× schlimmer** werden (2,35 mm großer Unschärfefleck statt 0,60 mm).

### Exakte 3D-Raytracing-Ergebnisse (`scripts/optics_and_kinematics.py`)

Bei 7 Spiegeln im Wabenmuster (1 Mitte + 6 Ring, Mittenabstand `r = 128 mm`, Außendurchmesser `370 mm`, äquivalente Lichtsammelfläche wie ein **301,6 mm / ~12"-Einzelspiegel**):

| Konfiguration | Ring / Radius | Optimaler Kippwinkel | Piston-Vorversatz `z0` | RMS-Spotradius | Max. Spot-Durchmesser | Einzelspiegel Airy-Scheibchen |
|---|---|---:|---:|---:|---:|---:|
| **D114F900 sphärisch (empfohlen)** | Mitte (`r = 0 mm`) | `0,00°` | `0,0 mm` | `13,9 µm` (`3,2"`) | `57 µm` (`13,1"`) | `10,6 µm` (`2,43"`) |
| **D114F900 sphärisch (empfohlen)** | 6× Ring (`r = 128 mm`) | `4,09°` | `+9,4 mm` | `115,3 µm` (`26,4"`) | `595 µm` (`136"`) | `10,6 µm` (`2,43"`) |
| D114F450 parabolisch (Vergleich) | Mitte (`r = 0 mm`) | `0,00°` | `0,0 mm` | `0,0 µm` (`0,0"`) | `0 µm` (`0,0"`) | `5,3 µm` (`2,43"`) |
| D114F450 parabolisch (Vergleich) | 6× Ring (`r = 128 mm`) | `8,27°` | `+19,0 mm` | `482,2 µm` (`221"`) | `2350 µm` (`1077"`) | `5,3 µm` (`2,43"`) |

### Was funktioniert — und was nicht?
1. **Funktioniert sehr gut:**
   - **7× Lichtsammelfläche** (`714,5 cm²`, entspricht 302 mm Öffnung) auf einen gemeinsamen Empfänger bei `F = 900 mm`.
   - **Automatische Selbst-Ausrichtung** aller 7 Spiegel auf einen Zielpunkt per Kamera-Feedback (exakt wie beim Deployment des JWST).
   - **Praxistaugliche Anwendungen:** Photometrie (Helligkeitsmessungen, Exoplaneten-Transits, veränderliche Sterne), Faser-Spektroskopie, Cherenkov-/Lichtfluss-Messung, Bildungs-/Demonstrator-Projekt und Mond-/Übersichtsbeobachtung mit reduzierter Schärfe.
2. **Physikalische Grenzen:**
   - **Off-Axis-Astigmatismus:** Das echte JWST besteht aus 18 asymmetrisch geschliffenen Off-Axis-Paraboloid-Segmenten. Runde Standardspiegel, die um `4,09°` nach innen gekippt werden, erzeugen Astigmatismus/Koma (~0,6 mm Fleck pro äußerem Spiegel). Für hochauflösende Planetenfotografie ist das nicht scharf genug.
   - **Kein kohärentes Phasing:** Für die Beugungsauflösung eines 370-mm-Spiegels müssten alle 7 Spiegel auf **< 50 Nanometer** (`0,00005 mm`) stabilisiert werden. Im 3D-Druck (Wärmeausdehnung ~20–60 µm pro °C) ist das ausgeschlossen — die 7 Bilder addieren sich **inkohärent**.
   - **Warum 7 Spiegel statt 19?** Bei 19 Spiegeln steigt der äußere Kippwinkel auf `8,27°` (RMS `439 µm`, 1,8 mm Fleck), die Spiegelkosten auf ~570 € und der Motorbedarf auf **57 Motoren** (228 Spulenkanäle). **7 Spiegel sind der klare Sweetspot.**
   - **Alternative für echte Schärfe ("MMT-Prinzip"):** Wenn du irgendwann echte, scharfe Astrofotografie aus mehreren Einzelspiegeln willst, dürfen die 6 äußeren Spiegel **nicht gekippt** werden (0° Winkel). Jeder Spiegel schaut geradeaus und schickt sein Licht über den eigenen kleinen Fangspiegel (die im D114F900-Set bereits beiliegen!) auf einen zentralen 6-flächigen Pyramidenspiegel. Deutlich komplexer zu justieren, aber optisch frei von Off-Axis-Astigmatismus.

---

## 2. Empfänger vorne: Kamera direkt im Primärfokus statt Fangspiegel

Bei `370 mm` Außendurchmesser und `900 mm` Brennweite entsteht ein sehr steiler Lichtkegel (`f/2,43`).
- Ein seitlicher Newton-Fangspiegel bräuchte mindestens **85–90 mm kleine Achse** (der mitgelieferte 25-mm-Fangspiegel ist viel zu klein!) und würde fast den gesamten mittleren 114-mm-Spiegel abschatten.
- **Bessere Lösung:** Eine kompakte **Prime-Focus-Kamera** (z. B. *Raspberry Pi HQ Camera IMX477* oder eine USB-Astrokamera wie *SVBONY SV105 / IMX290*, Gehäuse-Durchmesser ~55 mm) direkt vorne in der 3-Arm-Spinne bei `Z = 900 mm`.
  - Schattet nur ca. `3,5 %` der Gesamtfläche ab.
  - Liefert direkt das Live-Bild für die automatische 7-Spiegel-Ausrichtung!

---

## 3. Antrieb: Kleine Schrittmotoren statt Hydraulik

| Kriterium | 21× Schrittmotor `28BYJ-48` + M3-Gewinde (Empfohlen) | Miniatur-Hydraulik (Spritzen / Schläuche) |
|---|---|---|
| **Auflösung** | **0,122 µm/Halbschritt** = `0,75"` Strahlversatz (`3,3 µm` im Fokus) | Schlecht reproduzierbar (Hysterese, Luftblasen) |
| **Thermische Drift** | Minimal (selbsthemmendes M3-Gewinde, Spulen stromlos!) | Hoch (Ausdehnung der Flüssigkeit drückt Spiegel weg) |
| **Optik-Sicherheit** | Trocken, sauber | Leckage-Risiko direkt unter den Aluminium-Spiegeln |
| **Kosten (21 Achsen)** | **~40–45 €** inkl. ULN2003-Treiber | ~120–250 € (Pumpen/Servos/Ventile/Schläuche) |

### Mechanik-Trick für hohe Präzision im 3D-Druck
1. **Vorgewinkelte Basisplatte:** In `cad/hex7_telescope.scad` sind die 6 äußeren Spiegel-Pods bereits um **`4,09°` vorgewinkelt** und um **`+9,5 mm` vorgezogen**. Die Aktuatoren brauchen dadurch nur noch ca. `±2°` Feinjustage + `±5 mm` Fokus-Hub (~15 mm Gesamthub).
2. **Maxwell-Kinematik (3-Punkt-Aufhängung auf `R = 45 mm`):**
   - Punkt 1: Kegelpfanne (fixiert X, Y, Z)
   - Punkt 2: Radiale V-Nut (fixiert Tangentialbewegung + Z)
   - Punkt 3: Ebene Stahlscheibe (fixiert nur Z)
   - Drei **Zugfedern** (versetzt bei 60°/180°/300°) ziehen die Spiegelzelle dauerhaft spielfrei auf die drei M3-Kugelspindeln — kein Klemmen, kein Spiel!
3. **Software-Backlash-Kompensation:** Das Getriebespiel des 28BYJ-48 (~4°) wird in `firmware/mirror_array_esp32/mirror_array_esp32.ino` eliminiert, indem jede Zielposition immer aus derselben Richtung (ziehend) angefahren wird. Nach jeder Fahrt werden alle Spulen abgeschaltet (kein Wärme-Flimmern).

---

## 4. Kurze Bauanleitung (6 Schritte)

1. **Teile drucken (`cad/hex7_telescope.scad`):**
   - Material: **PETG, ASA oder CF-PETG** (kein PLA — verzieht sich in der Sonne/Wärme!), 4 Perimeter, 30 % Gyroid-Infill.
   - Druckliste (passt auf jedes 220×220 mm Bett): `1× center_hub`, `6× outer_pod`, `7× mirror_cell`, `21× actuator_nut`, `1× focus_spider`.
2. **Aktuatoren & Basis montieren:**
   - `1× center_hub` mit `6× outer_pod` über M4×20-Schrauben und selbstsichernde Muttern zu einem starren Waben-Chassis verschrauben.
   - 21× `28BYJ-48` von unten anschrauben. M3-Gewindestangen (je ~50 mm lang) über 5→3 mm Wellenkupplungen verbinden, M3-Muttern in die `actuator_nut` einpressen und aufdrehen.
3. **Spiegel einkleben (spannungsfrei!):**
   - Jeden 114-mm-Spiegel **nicht festklemmen** (das verbiegt das Glas optisch!). Stattdessen mit **3 erbsengroßen Punkten neutralem Aquariensilikon** (auf 120°-Abstand, ~2 mm dick mit Zahnstocher-Abstandshaltern) in die `mirror_cell` kleben und 24 h aushärten lassen.
   - Spiegelzellen auf die 3 Kugelköpfe auflegen und mit den 3 Zugfedern einhängen.
4. **Truss-Rohre & Prime-Focus-Kamera montieren:**
   - 6× 16-mm-Alu- oder Carbonrohre (~920 mm lang) verbinden die 6 äußeren Pods mit dem `focus_spider`-Ring.
   - Kamera (ohne Objektiv!) zentral im `focus_spider` montieren, Sensorabstand zur Mitte von Spiegel #0 auf ca. `900 mm` justieren.
5. **Elektronik verdrahten & Firmware flashen:**
   - `6× MCP23017` an den I²C-Bus des ESP32 (`SDA=GPIO21`, `SCL=GPIO22`) hängen und über deren A0/A1/A2-Pins auf die Adressen `0x20` bis `0x25` codieren.
   - Je 4 `ULN2003`-Treiberplatinen an einen `MCP23017` anschließen (Motor 0..20 → Chip `m/4`, Pins `4*(m%4)` bis `+3`).
   - Gemeinsame `5V / 3A`-Versorgung an alle ULN2003-Boards (GND mit ESP32 verbinden!).
   - `firmware/mirror_array_esp32/mirror_array_esp32.ino` auf den ESP32 flashen.
6. **Automatische Ausrichtung (Closed-Loop wie beim JWST):**
   - Teleskop auf einen hellen Stern oder eine weiße LED hinter einer 0,1-mm-Lochblende in ≥ 25 m Entfernung richten.
   - **Identifikation (Wiggle-Test):** Skript/Benutzer fährt Spiegel `#m` um `TILT m 80 0` → Kamera erkennt, welcher der 7 Lichtpunkte wandert, und misst Richtung + Schrittfaktor.
   - **Überlagerung:** Jeden Spiegel per `TILT` nacheinander ins Fadenkreuz `(cx, cy)` fahren, bis alle 7 Punkte aufeinander liegen.
   - **Fokus-Sweep:** Pro Spiegel `PISTON m ±50` in kleinen Schritten verfahren, bis der Spot-Durchmesser (FWHM) minimal ist.

---

## 5. Dateien im Projekt

### Plan 1 — Kompakt (`7× D114F900`, 3D-Druck, `28BYJ-48`)
- `README.md` — Plan 1 (Machbarkeit, Optik-Werte, Bauanleitung)
- `BOM.md` & `bom.csv` — Stückliste Plan 1 (~484 €)
- `cad/hex7_telescope.scad` — Parametrisches OpenSCAD-Modell für `D114F900`
- `firmware/mirror_array_esp32/mirror_array_esp32.ino` — ESP32-Firmware für `21× 28BYJ-48` über `6× MCP23017`

### Plan 2 — Groß (`7× D203F1600`, 30×30 Alu-Rahmen, `21× NEMA 17`)
- `plans/plan_d203_f1600_nema17.md` — Vollständiger Plan 2 inkl. Direktvergleich & 6-Schritte-Anleitung
- `plans/BOM_d203_nema17.md` & `plans/bom_d203_nema17.csv` — Stückliste Plan 2 (~1.530 €)
- `cad/hex7_d203_nema17.scad` — Parametrisches OpenSCAD-Modell (`D203F1600`, `NEMA 17`, `3,99°`-Keile, 3-teilige Zelle)
- `firmware/nema17_shared_step_esp32/nema17_shared_step_esp32.ino` — ESP32-Firmware für `21× NEMA 17` (Shared `STEP`/`DIR` + `2× MCP23017`, auch optional für Plan 1 nutzbar)

### GoTo-Montierung mit automatischer Nachführung (`OnStepX` Alt-Az)
- `plans/goto_mount_onstepx.md` — Kompletter Bauplan & BOM für beide Pläne (~135 € für Plan 1 / ~215 € für Plan 2)
- `firmware/onstepx_goto/Config_Plan1_D114.h` & `Config_Plan2_D203.h` — Fertige `OnStepX`-Konfigurationen (`FYSETC E4` + WLAN + SkySafari/Stellarium)
- `cad/goto_gt2_drive_brackets.scad` — Parametrische OpenSCAD-Antriebshalter für GT2-Riemen & Planetengetriebe

### Gemeinsame Werkzeuge
- `scripts/optics_and_kinematics.py` — 3D-Raytracing- & Aktuator-Rechner (`--preset d114` oder `--preset d203`)
