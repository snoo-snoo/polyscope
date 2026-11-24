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
| 2.2 | Wellenkupplung `5 mm -> 3 mm` (starr, Alu) | 21 | Verbindet 5-mm-Motorwelle (abgeflacht) mit M3-Spindel | 0,80 € | 16,80 € |
| 2.3 | Gewindestange `M3` (Edelstahl A2, 1 m) | 2 | Auf je 50 mm ablängen (21× 50 mm = 1,05 m) | 2,50 € | 5,00 € |
| 2.4 | Messing-Sechskantmuttern `M3` | 30 | Messing läuft auf Edelstahl-M3 deutlich geschmeidiger als Stahl-auf-Stahl | 0,15 € | 4,50 € |
| 2.5 | Zugfedern (ca. `0,6 × 6 × 25 mm`, Ösen) | 25 | 3 pro Spiegel (21 benötigt + Reserve) für spielfreie Vorspannung | 0,40 € | 10,00 € |
| 2.6 | Stahl-Unterlegscheiben `M4 / Ø 10 mm` (DIN 9021) | 10 | 1× pro Spiegel als harte Plan-Auflage der Maxwell-Kinematik | 0,10 € | 1,00 € |

## 3. Elektronik & Steuerung

| Pos. | Bauteil | Menge | Spezifikation / Hinweis | Einzelpreis ca. | Summe ca. |
|---:|---|---:|---|---:|---:|
| 3.1 | Mikrocontroller `ESP32 DevKit` | 1 | Steuert alle 21 Motoren über I²C + USB-Serial zu PC/Pi | 7,00 € | 7,00 € |
| 3.2 | I²C GPIO-Expander `MCP23017` (Breakout oder DIP-28) | 6 | 6× 16 = 96 GPIOs (Adressen `0x20`–`0x25`), 4 Motoren pro Chip | 2,50 € | 15,00 € |
| 3.3 | Netzteil `5V / 3A` (DC-Hohlstecker + Schraubklemme) | 1 | Genügt locker bei sequenzieller Motoransteuerung | 10,00 € | 10,00 € |
| 3.4 | Lochrasterplatine, Jumperkabel, Dupont-Stecker | 1 Set | Verteilerplatine unter dem `center_hub`, 4,7 kΩ I²C Pull-Ups | 12,00 € | 12,00 € |

## 4. Struktur, 3D-Druck & Empfänger (Kamera)

| Pos. | Bauteil | Menge | Spezifikation / Hinweis | Einzelpreis ca. | Summe ca. |
|---:|---|---:|---|---:|---:|
| 4.1 | Filament `PETG` oder `ASA` (schwarz matt) | 2 kg | 1× `center_hub`, 6× `outer_pod`, 7× `mirror_cell`, 21× `actuator_nut`, 1× `focus_spider` | 20,00 € | 40,00 € |
| 4.2 | Alu- oder Carbonrohre `Ø 16 mm`, Länge 1000 mm | 6 | 6 Truss-Streben zum Fokusring (Alu ~5 €/m, Carbon ~14 €/m) | 6,00 € | 36,00 € |
| 4.3 | Schrauben-Sortiment `M3` & `M4` + Stoppmuttern | 1 Set | Motorbefestigung (42× M3×10), Chassis-Flansche (12× M4×20), Klemmen | 12,00 € | 12,00 € |
| 4.4 | Prime-Focus-Kamera (Option A: *SVBONY SV105* USB / Option B: *RPi HQ Cam IMX477*) | 1 | Ohne Objektiv direkt im Primärfokus (`F = 900 mm`) | 55,00 € | 55,00 € |

---

### Zusammenfassung Budget

- **Optik (7 Spiegel):** ~218 €
- **Antriebe & Kinematik (21 Achsen):** ~79 €
- **Elektronik (ESP32 + 6× MCP23017 + 5V):** ~44 €
- **Struktur, 3D-Druck & Kamera:** ~143 € (mit Alu-Rohren)
- **Gesamt (komplett):** **ca. 484 €** *(bzw. ~429 €, falls bereits eine USB-/Astro-Kamera oder ein Raspberry Pi vorhanden ist)*

### Optionale Erweiterungen (nicht im Grundbudget)
- **Dobson-Rockerbox (Holz / 3D-Druck):** ~35 € (einfachste, stabile Montierung für das ~5–6 kg schwere 370-mm-Array).
- **Sonnenbeobachtung (Sicherheit!):** **Niemals** ohne geprüfte Filterfolie (7× Baader AstroSolar ND 5.0 vor jedem Spiegel, ~30 €) auf die Sonne richten — 714 cm² gebündeltes Sonnenlicht entzünden sofort die Kamera und führen zu sofortiger Erblindung!
