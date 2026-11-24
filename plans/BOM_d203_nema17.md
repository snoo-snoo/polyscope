# Stückliste (BOM) — Plan 2: Hex7-203 (`7× D203F1600` + `21× NEMA 17`)

Geschätztes Gesamtbudget für das große 21-Zoll-Äquivalent-Array inkl. 7× 203-mm-Spiegeln, 21× NEMA-17-Aktuatoren, Aluprofil-Rahmen, Carbon-Truss, Kamera und einfacher Dobson-Rockerbox: **ca. 1.530 €**.

> **Spartipp für den Einstieg:** Da das eBay-Angebot `800420732685` aktuell 3 Stück auf Lager hat, lässt sich exakt dieser Plan auch erst als **3-Spiegel-Dreieck** (`3× 139 € = 417 €`, 9× NEMA 17, äq. 352 mm / 14") bauen und später auf 7 Spiegel erweitern.

## 1. Optik

| Pos. | Bauteil | Menge | Spezifikation / Hinweis | Einzelpreis ca. | Summe ca. |
|---:|---|---:|---|---:|---:|
| 1.1 | Hauptspiegel-Set `D203F1600` | 7 | eBay `800420732685` (Skyoptikst DE), sphärisch 1/10 λ, 203 mm, F=1600 mm | 139,00 € | 973,00 € |
| 1.2 | Neutrales Aquarien-Silikon (Kartusche) | 1 | Essigfrei/neutralvernetzend (3 Klebepunkte à Ø 12 mm pro Spiegel) | 10,00 € | 10,00 € |

## 2. Antriebe & 3-Punkt-Kinematik (21× NEMA 17 + M6)

| Pos. | Bauteil | Menge | Spezifikation / Hinweis | Einzelpreis ca. | Summe ca. |
|---:|---|---:|---|---:|---:|
| 2.1 | Schrittmotor `NEMA 17` (5er-Pack à 25 €) | 25 | 21 benötigt + 4 Reserve (bevorzugt 23 mm Pancake wegen Gewicht!) | 5,00 € | 125,00 € |
| 2.2 | Schrittmotor-Treiber `A4988` / `DRV8825` (oder `TMC2209`) | 21 | 1/16 Mikroschritt; `A4988` ~1,50 €/Stk., `TMC2209` ~2,50 €/Stk. | 1,60 € | 33,60 € |
| 2.3 | Wellenkupplung `5 mm -> 6 mm` (Alu, starr) | 21 | Verbindet 5-mm-NEMA-Welle mit M6-Gewindestange | 1,00 € | 21,00 € |
| 2.4 | Gewindestange `M6` Edelstahl A2 (1 m) | 2 | Auf 21× 70 mm ablängen (Steigung 1,0 mm, 100 % selbsthemmend!) | 3,50 € | 7,00 € |
| 2.5 | Messing-Sechskantmuttern `M6` | 30 | Reibungsarm auf Edelstahl-M6, eingepresst in `actuator_nut_m6` | 0,25 € | 7,50 € |
| 2.6 | Zugfedern (ca. `1,0 × 8 × 35 mm`, ~12–15 N) | 25 | 3 pro Spiegel (21 benötigt + Reserve) für spielfreie Maxwell-Kinematik | 0,80 € | 20,00 € |
| 2.7 | Stahl-Unterlegscheiben `M6 / Ø 18 mm` (DIN 9021) | 10 | Harte Plan-Auflage für den 3. Maxwell-Kinematikpunkt | 0,15 € | 1,50 € |

## 3. Elektronik & Steuerung (Shared `STEP`/`DIR`)

| Pos. | Bauteil | Menge | Spezifikation / Hinweis | Einzelpreis ca. | Summe ca. |
|---:|---|---:|---|---:|---:|
| 3.1 | Mikrocontroller `ESP32 DevKit` | 1 | Liefert gemeinsames `STEP`/`DIR` + I²C zu den Expander-Chips | 7,00 € | 7,00 € |
| 3.2 | I²C GPIO-Expander `MCP23017` | 2 | Adressen `0x20` & `0x21` = 32 GPIOs → steuern die 21 `ENABLE`-Pins | 2,50 € | 5,00 € |
| 3.3 | Schaltnetzteil `12V / 3A` (oder `24V / 2A`) | 1 | Genügt locker, da immer nur 1 Motor gleichzeitig aktiviert wird | 14,00 € | 14,00 € |
| 3.4 | Treiber-Trägerplatinen / Lochraster, 100 µF Elkos, Kabel | 1 Set | 21× 100 µF Stütz-Elko direkt an VMOT, Buchsenleisten, 4,7 kΩ Pull-Ups | 25,00 € | 25,00 € |

## 4. Alu-Rahmen, Carbon-Truss, 3D-Druck & Kamera

| Pos. | Bauteil | Menge | Spezifikation / Hinweis | Einzelpreis ca. | Summe ca. |
|---:|---|---:|---|---:|---:|
| 4.1 | Alu-Nutprofil `30×30 mm` (Nut 8, inkl. Zuschnitt) | 6 m | Sechseck-Außenring + Zentralkreuz (~680 mm Ø), Nutensteine M6 & Winkel | 12,00 € | 72,00 € |
| 4.2 | Carbonrohr `Ø 20 × 18 mm` (Länge ~1650 mm) | 6 | 6 steife Truss-Streben zum Fokusring (Alu `20×1,5 mm` spart ~45 €, +1,5 kg) | 14,00 € | 84,00 € |
| 4.3 | Filament `PETG` / `ASA` schwarz matt (1 kg) | 2 | 7× segmentierte Spiegelzellen, 6× 3,99°-Keile, 21× Muttern, Fokusspinne | 20,00 € | 40,00 € |
| 4.4 | Schrauben-Sortiment `M3`/`M4`/`M6` + Nutensteine | 1 Set | 84× M3×8 (NEMA 17), M4-Zellenverbinder, M6-Profilbefestigung | 18,00 € | 18,00 € |
| 4.5 | Prime-Focus-Kamera (z. B. *SVBONY SV105* / *IMX290* / *RPi HQ Cam*) | 1 | Direkt bei `F = 1600 mm` (nur 1,6 % Abschattung) | 55,00 € | 55,00 € |
| 4.6 | Dobson-Rockerbox (Birkenmultiplex 18 mm + Teflon/Ebony) | 1 | Für ~25 kg Gesamtgewicht (optional, falls keine Schwerlast-Montierung da) | 65,00 € | 65,00 € |

---

### Zusammenfassung Budget (Plan 2)

- **Optik (7× D203F1600):** ~983 €
- **Antriebe & Kinematik (21× NEMA 17 + M6):** ~216 €
- **Elektronik (ESP32 + 2× MCP23017 + 12V):** ~51 €
- **Alu-Rahmen, Carbon-Truss, Filament & Kamera:** ~269 €
- **Dobson-Rockerbox (optional):** ~65 €
- **Gesamt (ohne / mit Rockerbox):** **~1.519 € / ~1.584 €**
