# DIY GoTo-Montierung mit automatischer Nachführung (`OnStepX` Alt-Az)

Passend für **Plan 1 (`7× D114F900`, ~6–9 kg)** und **Plan 2 (`7× D203F1600`, ~25 kg)**.

---

## 1. Warum Alt-Az-Dobson + `OnStepX` (statt kaufbarer EQ-Montierung)?

- **Kosten:** Eine kommerzielle parallaktische Montierung für 8–9 kg kostet 800–1.200 € (EQ5/HEQ5), für 25 kg über 4.500 € (EQ8-Klasse). Eine motorisierte **Alt-Az-Dobson-Gabelmontierung** mit GT2-Riemenantrieb kostet im Eigenbau nur **~135 € (Plan 1)** bzw. **~215 € (Plan 2)** — komplett ohne Gegengewichte!
- **Steuerung (`OnStepX` auf `FYSETC E4`, ~25 €):**
  - Das `FYSETC E4` Board bringt einen **ESP32 + 4× integrierte `TMC2209` (UART) + WLAN/Bluetooth + 12/24V-Eingang** fertig verlötet mit.
  - Sofort steuerbar per **Stellarium, SkySafari (Handy/Tablet per WLAN), N.I.N.A., ASCOM und INDI/KStars**.
  - **2 Achsen für GoTo & Tracking (Azimut + Höhe)**, plus **2 freie Treiber** auf demselben Board für einen **motorisierten Fokussierer** und optional einen **Kamera-Bildfeld-Derotator** (falls du später Langzeitbelichtungen > 30 s ohne Bildfeldrotation machen willst!).
  - **Saubere Trennung:** Das `FYSETC E4` (GoTo/Tracking) läuft unabhängig vom Spiegel-Aktuator-ESP32, damit die Spiegel-Ausrichtung den Echtzeit-Nachführtakt niemals stört.

---

## 2. Exakte Antriebsauslegung (Plan 1 vs. Plan 2)

Kein Schneckengetriebe mit Getriebespiel, sondern **spielfreier GT2-Zahnriemen-Direktantrieb** auf große Höhenräder und die runde Azimut-Bodenplatte:

| Parameter | Plan 1 (`D114F900`, ~6–9 kg) | Plan 2 (`D203F1600`, ~25 kg) |
|---|---|---|
| **Antriebskonzept (je Achse)** | **2-Stufen-GT2** (nutzt 5-€-NEMA-17 direkt!) | **`5,18:1` Planetengetriebe** (`NEMA 17 PG5`) + GT2 |
| **Stufe 1** | `16Z → 60Z` GT2-Riemen (`3,75:1`) | `5,18:1` Planetengetriebe (Metall) |
| **Stufe 2 (Riemen um Rad/Scheibe)** | `16Z → Ø 280 mm` (`27,49:1`, 6 mm GT2) | `20Z → Ø 500 mm` (`39,27:1`, **10 mm GT2**) |
| **Gesamtuntersetzung** | **`103,1 : 1`** | **`203,4 : 1`** |
| **OnStepX `STEPS_PER_DEGREE` (1/32)** | **`1832.60`** (`Config_Plan1_D114.h`) | **`3616.32`** (`Config_Plan2_D203.h`) |
| **Tracking-Auflösung (1/32)** | **`1,96"` / Mikroschritt** | **`1,00"` / Mikroschritt** |
| **GoTo-Schwenkgeschwindigkeit** | **~6–8 °/s** (< 30 s für 180°) | **~4,0–4,5 °/s** |
| **Ausgangs-Drehmoment / Sicherheit** | ~31 Nm (**10×** Sicherheitsfaktor) | ~69 Nm (**5,4×** Sicherheitsfaktor) |
| **Zusatzkosten GoTo komplett** | **ca. 135 €** | **ca. 215 €** *(inkl. Rockerbox)* |

*(Option für Plan 2 bei starkem Wind: `NEMA 17 PG19` mit `19,2:1` Planetengetriebe → `723,8:1`, `217 Nm`, `0,56"`/Schritt bei 1/16, ~1,2 °/s Schwenk.)*

---

## 3. Stückliste (BOM) — GoTo-Montierung

### Plan 1 (`D114F900`, Zusatzbudget ca. 135 €)

| Pos. | Bauteil | Menge | Spezifikation / Hinweis | ca. Summe |
|---:|---|---:|---|---:|
| G1.1 | `FYSETC E4` Board (ESP32 + 4× TMC2209) | 1 | Offizielles OnStepX Plug-and-Play-Board mit WLAN | 26,00 € |
| G1.2 | `NEMA 17` Schrittmotoren (0,4 Nm) | 2 | 5 €/Stk. aus dem 5er-Pack (AZ + ALT) | 10,00 € |
| G1.3 | GT2-Riemenscheiben `16Z` (4×) + `60Z` (2×) + 2× geschl. Riemen 200 mm | 1 Set | Für 2-Stufen-Untersetzung (6 mm Breite) | 18,00 € |
| G1.4 | GT2-Meterware `6 mm` (offen, fiberglasverstärkt) | 3 m | Um Azimut-Scheibe (`Ø 280 mm`) und Höhenrad (`Ø 280 mm`) geklebt | 9,00 € |
| G1.5 | Kugellager `608ZZ` (10er-Pack) + Alu-Drehkranz `Ø 250–300 mm` | 1 Set | Zwischenwellen + leichtgängige Azimut-Lagerung | 22,00 € |
| G1.6 | Birkenmultiplex `15 mm` (Rockerbox + Höhenräder Ø 280 mm) | 1 Zuschnitt | Oder komplett aus PETG/Aluprofil gebaut | 30,00 € |
| G1.7 | Netzteil `12V / 5A` (versorgt FYSETC E4 + über Buck auch 5V) | 1 | Reicht für GoTo + Tracking (TMC2209 im SpreadCycle/StealthChop) | 15,00 € |
| G1.8 | 2× Endschalter / Hall-Sensoren (Home/Limits) | 2 | Schutz vor Kabelaufwicklung in Azimut (`±180°`) | 5,00 € |
| | **Summe GoTo-Montierung Plan 1** | | | **~135,00 €** |

### Plan 2 (`D203F1600`, Zusatzbudget ca. 215 € — ersetzt die einfache Rockerbox)

| Pos. | Bauteil | Menge | Spezifikation / Hinweis | ca. Summe |
|---:|---|---:|---|---:|
| G2.1 | `FYSETC E4` Board (ESP32 + 4× TMC2209) | 1 | OnStepX + WLAN + 2 freie Achsen (Fokus / Derotator) | 26,00 € |
| G2.2 | `NEMA 17` mit **5,18:1 Planetengetriebe** (`PG5`) | 2 | Spielfreies Metallgetriebe (~22 €/Stk.) für 25-kg-Last | 44,00 € |
| G2.3 | GT2-Riemenscheiben `20Z` (10 mm breit, Ø 8 mm Bohrung!) | 2 | Passend für 8-mm-Ausgangswelle des PG5-Getriebes | 8,00 € |
| G2.4 | GT2-Meterware **`10 mm` breit** (stahl- oder glasfaserverstärkt) | 4 m | Um Azimut-Scheibe (`Ø 500 mm`) und Höhenräder (`Ø 500 mm`) | 16,00 € |
| G2.5 | Schwerlast-Drehkranz `Ø 400–500 mm` (Alu/Stahl, ≥ 80 kg) + 608ZZ Rollen | 1 Set | Spielfreie Azimut-Lagerung + 4 Höhenrad-Laufrollen | 35,00 € |
| G2.6 | Birkenmultiplex `18 mm` (Rockerbox + 2× Höhenräder Ø 500 mm) | 1 Zuschnitt | Stabile Gabel für das ~25-kg-Teleskop | 60,00 € |
| G2.7 | Netzteil `24V / 5A` (besseres Drehmoment bei schnellem GoTo) | 1 | Direkt an `FYSETC E4` (verträgt 12–24 V) | 20,00 € |
| G2.8 | 2× Hall-Sensoren / Endschalter (`±180°` Azimut-Schutz) | 2 | Verhindert Kabelabriss zum Spiegel-Array | 6,00 € |
| | **Summe GoTo-Montierung Plan 2** *(ersetzt die 65 € manuelle Box)* | | *(Aufpreis ggü. manueller Box nur ~150 €!)* | **~215,00 €** |

---

## 4. Kurze Bau- & Einrichtungsanleitung (5 Schritte)

1. **Rockerbox & Höhenräder fertigen:**
   - Zwei runde Höhenräder (`Ø 280 mm` für Plan 1, `Ø 500 mm` für Plan 2) exakt im **Schwerpunkt** des komplett bestückten Teleskops (inkl. Kamera!) seitlich am Chassis befestigen.
   - Ein gutes Ausbalancieren (Teleskop bleibt in jedem Winkel von 0°–90° ohne Motor stehen) halbiert die Motorlast und macht das Tracking butterweich.
2. **GT2-Riemen & Antriebshalter montieren (`cad/goto_gt2_drive_brackets.scad`):**
   - Offenen GT2-Riemen mit den **Zähnen nach außen** straff um den Umfang der Azimut-Bodenplatte und eines Höhenrads kleben/klemmen (wie eine große Riemenscheibe!).
   - Den Motorblock (`gt2_two_stage_mount` für Plan 1 bzw. `pg5_tension_mount` für Plan 2) federbelastet oder über Langlöcher mit 2 Umlenkrollen (608ZZ) von außen an den Zahnriemen drücken — das ergibt eine große Umschlingung ohne Spiel.
3. **OnStepX auf das `FYSETC E4` flashen:**
   - [OnStepX](https://github.com/hjd1964/OnStepX) laden, je nach Plan `firmware/onstepx_goto/Config_Plan1_D114.h` oder `Config_Plan2_D203.h` als `Config.h` kopieren und per Arduino IDE / PlatformIO auf das `FYSETC E4` flashen.
   - Motoren anschließen: Azimut an **X (Axis 1)**, Höhe an **Y (Axis 2)** — optional Fokussierer an **Z** und Kamera-Derotator an **E0**.
4. **WLAN verbinden & 2-Stern-Alignment durchführen:**
   - Mit dem WLAN `ONSTEP` verbinden (Webinterface `http://192.168.0.1`) oder direkt über **SkySafari / Stellarium** (IP `192.168.0.1`, Port `9999`).
   - Teleskop waagerecht nach Norden ausrichten (**Home**), Datum/Uhrzeit/Standort über die App synchronisieren und ein **2- oder 3-Stern-Alignment** durchführen — ab jetzt fährt die Montierung jedes Objekt automatisch an und führt exakt nach!
5. **Zusammenspiel mit dem 7-Spiegel-Auto-Alignment:**
   - Zuerst mit `OnStepX` einen hellen Referenzstern (z. B. Wega, Deneb, Kapella) anfahren und **Tracking aktivieren**.
   - Weil `OnStepX` den Stern ruhig im Kamerabild hält, kann der Spiegel-ESP32 nun ganz entspannt den 7-Punkt-Wiggle-Test, die Überlagerung und den Piston-Fokus-Sweep durchführen!
   - Danach per GoTo auf das eigentliche Zielobjekt schwenken — fertig!
