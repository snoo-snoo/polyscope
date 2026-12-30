# Stückliste (BOM) — Hex7 DIY-Teleskop (7 × D114F900)

Geschätztes Gesamtbudget für einen funktionsfähigen 7-Spiegel-Aufbau inkl. Motorisierung, 3D-Druck-Material, Truss-Struktur und Prime-Focus-Kamera: **ca. 410–470 €** (ohne vorhandene Montierung/Stativ und 3D-Drucker).

> **Wichtig vor der Bestellung:** Beim eBay-Angebot `144600006726` unbedingt die Variante **`D114F900` (sphärisch)** auswählen — **nicht** `D114F450`.

## 1. Optik

| Pos. | Bauteil | Menge | Spezifikation / Hinweis | Einzelpreis ca. | Summe ca. |
|---:|---|---:|---|---:|---:|
| 1.1 | Hauptspiegel-Set `D114F900` | 7 | eBay `144600006726` (SKYOPTIKST), sphärisch, 114 mm, F=900 mm (inkl. Fangspiegel als Reserve) | 29,99 € | 209,93 € |
| 1.2 | Neutrales Aquarien-Silikon | 1 | Essigfrei/neutralvernetzend! (3 Klebepunkte pro Spiegel) | 8,00 € | 8,00 € |

## 2. Antriebe & 3-Punkt-Kinematik (21 Achsen)

| Pos. | Bauteil | Menge | Spezifikation / Hinweis | Einzelpreis ca. | Summe ca. |
|---:|---|---:|---|---:|---:|
| 2.1 | Schrittmotor `28BYJ-48` (5V) + `ULN2003` Treiber | 21 | Im 5er-Pack ca. 9–10 € (5 Packs = 25 Stk., 4 Ersatz!) | 2,00 € | 42,00 € |
| 2.2 | Wellenkupplung `3 mm → 5 mm` starr, Alu (`Ø 12 × 20 mm`, z. B. QUARKZMAN `B0D458F6SL`, 2× 12er-Pack) | 21 (24) | Verbindet 5-mm-Motorwelle mit M3-Spindel; Spindelbohrungen im CAD sind auf `Ø 13,6 mm` erweitert | 1,40 € | 30,00 € |
| 2.3 | Gewindestange `M3` (Edelstahl A2, 1 m) | 2 | Auf je 50 mm ablängen (21× 50 mm = 1,05 m) | 2,50 € | 5,00 € |
| 2.4 | Messing-Sechskantmuttern `M3` | 30 | Messing läuft auf Edelstahl-M3 deutlich geschmeidiger als Stahl-auf-Stahl | 0,15 € | 4,50 € |
| 2.5 | Zugfedern (ca. `0,6 × 6 × 25 mm`, Ösen) | 25 | 3 pro Spiegel (21 benötigt + Reserve) für spielfreie Vorspannung | 0,40 € | 10,00 € |
| 2.6 | Stahl-Unterlegscheiben `M4 / Ø 10 mm` (DIN 9021) | 10 | 1× pro Spiegel als harte Plan-Auflage der Maxwell-Kinematik | 0,10 € | 1,00 € |

## 3. Elektronik & Steuerung (Spiegel-Array + OnStepX GoTo)

| Pos. | Bauteil | Menge | Spezifikation / Hinweis | Einzelpreis ca. | Summe ca. |
|---:|---|---:|---|---:|---:|
| 3.1 | Mikrocontroller `Olimex ESP32-POE-ISO` *(oder Standard ESP32 DevKit)* | 1 | Steuert alle 21 Motoren über I²C (`GPIO13=SDA`, `GPIO32=SCL` bei POE-ISO!) + USB-Serial/TCP Port 7070 | 25,00 € | 25,00 € |
| 3.2 | I²C GPIO-Expander `MCP23017` (Breakout oder DIP-28) | 6 | 6× 16 = 96 GPIOs (Adressen `0x20`–`0x25`), 4 Motoren pro Chip, Logik auf 3,3 V | 2,50 € | 15,00 € |
| 3.3 | Netzteil `12 V / 5 A` + DC-DC Buck `12 V → 5 V / 3 A` | 1 Set | 12 V für GoTo (`FYSETC E4`), 5 V/3 A Buck für 21× `ULN2003` *(POE-ISO 5V-Pin max. 200 mA!)* | 18,00 € | 18,00 € |
| 3.4 | Lochrasterplatine, Jumperkabel, Dupont-Stecker | 1 Set | Verteilerplatine unter dem `center_hub`, 4,7 kΩ I²C Pull-Ups | 12,00 € | 12,00 € |

## 4. Struktur, 3D-Druck & Empfänger (Kamera)

| Pos. | Bauteil | Menge | Spezifikation / Hinweis | Einzelpreis ca. | Summe ca. |
|---:|---|---:|---|---:|---:|
| 4.1 | Filament `PETG` oder `ASA` (4-Farben U1: Mattschwarz, Gold, Grau, Orange) | ~1,5 kg | 1× `center_hub`, 6× `outer_pod`, 7× `mirror_cell`, 21× `actuator_nut`, 1× `focus_spider` + GoTo | 25,00 € | 40,00 € |
| 4.2 | Alu- oder Carbonrohre `Ø 16 mm`, Länge 1000 mm | 6 | 6 Truss-Streben zum Fokusring (Alu ~6 €/m, Carbon ~14 €/m) | 6,00 € | 36,00 € |
| 4.3 | M3-Einpresshülsen (`M3×5,7`, Ø 4,6 mm Bohrung) + M3/M4 Schrauben | 85 Stk. + Set | 42× Motorhalter, 21× Federanker, 12× Truss-Klemmen, 6× Ring-Stöße, 2× SV205-Klemme; 12× M4×20 Flansche | 14,00 € | 14,00 € |
| 4.4 | Prime-Focus-Kamera **Svbony SV205** (`B07KWPDHHM`, 1,25″, USB 3.0, UVC) *(alt. RPi HQ Cam IMX477)* | 1 | Direkter Nachfolger der eingestellten SV105; UVC Plug-and-Play direkt im Primärfokus (`F = 900 mm`) | 75,00 € | 75,00 € |

## 5. OnStepX Alt-Az GoTo-Montierung (Plan 1, Details in `plans/goto_mount_onstepx.md`)

| Pos. | Bauteil | Menge | Spezifikation / Hinweis | Einzelpreis ca. | Summe ca. |
|---:|---|---:|---|---:|---:|
| 5.1 | `FYSETC E4` Board (ESP32 + 4× TMC2209 + WLAN) | 1 | Offizielles OnStepX-Board (`Config_Plan1_D114.h`), unabhängig vom Spiegel-ESP32 | 26,00 € | 26,00 € |
| 5.2 | `NEMA 17` Schrittmotoren (z. B. STEPPERONLINE `17HS15-1504S-X1` 39 mm oder `17HE19-2004S` 48 mm) | 2 | 1,8°, Ø 5 mm D-Welle, 1 m Kabel (AZ + ALT) | 10,00 € | 20,00 € |
| 5.3 | GT2-Riemen & Scheiben (6 mm): 4 m offen, 2× 200 mm geschl., 2× 16Z Ø5, 2× 16Z Ø8, 2× 60Z Ø8 | 1 Set | 2-Stufen-Untersetzung `103,1 : 1` | 28,00 € | 28,00 € |
| 5.4 | Kugellager `608ZZ` (8 Stk.) + Alu-Drehkranz `Ø 250–300 mm` + 2× Endschalter | 1 Set | Zwischenwellen, Umlenkrollen, Azimut-Drehlager + `±180°`-Limit | 27,00 € | 27,00 € |
| 5.5 | Dobson-Rockerbox (15 mm Multiplex / HPL dunkelgrau-schwarz + 2× Höhenräder `Ø 280 mm`) | 1 Set | Lackiert in Anthrazit/Mattschwarz; sauber im Schwerpunkt ausbalanciert | 30,00 € | 30,00 € |

---

### Zusammenfassung Budget (Plan 1 + OnStepX GoTo)

- **Optik (7 Spiegel):** ~218 €
- **Antriebe & Kinematik (21 Achsen):** ~79 €
- **Elektronik (ESP32-POE-ISO + 6× MCP23017 + 12V/5V):** ~70 €
- **Struktur, 3D-Druck, M3-Einpresshülsen & SV205-Kamera:** ~165 €
- **OnStepX Alt-Az GoTo-Montierung (FYSETC E4 + 2× NEMA 17 + GT2 + Dobson):** ~131 €
- **Gesamt (komplett inkl. GoTo & Kamera):** **ca. 663 €** *(deutlich günstiger, wenn NEMA 17, ESP32-POE-ISO, M3-Einpresshülsen oder 608ZZ bereits im Bestand sind)*

### Sicherheitshinweis
- **Sonnenbeobachtung (Sicherheit!):** **Niemals** ohne geprüfte Filterfolie (7× Baader AstroSolar ND 5.0 vor jedem Spiegel, ~30 €) auf die Sonne richten — 714 cm² gebündeltes Sonnenlicht entzünden sofort die Kamera und führen zu sofortiger Erblindung!
