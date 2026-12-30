#!/usr/bin/env python3
"""
Builds the native snoo.at HTML blog post (matching snoo.at's exact template, CSS,
OpenGraph tags, post-summary, RSS feed.xml, sitemap.xml, and tag pages),
optimizes the 6 Blender Cycles renders to crisp web JPEGs, and deploys everything
cleanly to snoo.at via SSH/SCP (configured via SNOO_SSH_HOST and SNOO_REMOTE_ROOT env vars).
"""

from __future__ import annotations

import html
import os
import shutil
import subprocess
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RENDERS = ROOT / "renders"
SOCIAL_IG = ROOT / "social" / "instagram"
STAGE = ROOT / "blog" / "snoo_at_deploy"

SSH_HOST = os.environ.get("SNOO_SSH_HOST", "")
REMOTE_ROOT = os.environ.get("SNOO_REMOTE_ROOT", "")

SLUG = "hex7-jwst-diy-teleskop"
POST_DATE_DE = "30.12.2026"
POST_DATE_RFC2822 = "Wed, 30 Dec 2026 11:20:00 +0100"
READING_TIME = "7 min"
TITLE = "Hex7: Ein JWST-inspiriertes 7-Spiegel-Teleskop aus dem 3D-Drucker"
EXCERPT = (
    "Vom 3D-Raytracing über den B-Rep-CAD-Audit (8 behobene Konstruktionsfehler!) bis zum "
    "funktionalen 4-Farben-PETG-Druck auf dem Snapmaker U1 – inkl. Plan 2 (21\"-Äquivalent) "
    "und OnStepX Alt-Az GoTo-Montierung."
)
TAGS = ["3d-druck", "snapmaker-u1", "astronomie", "open-source", "esp32", "cad"]

IMAGE_MAP = [
    ("01-chassis-hero.jpg", RENDERS / "01_hex7_114_chassis_hero_hero.png"),
    ("02-full-telescope.jpg", RENDERS / "02_hex7_114_full_telescope_hero.png"),
    ("03-exploded-maxwell.jpg", RENDERS / "04_hex7_114_mated_exploded_hero.png"),
    ("04-focus-spider.jpg", RENDERS / "03_hex7_114_focus_spider_detail_hero.png"),
    ("05-plan2-hex7-203.jpg", RENDERS / "05_hex7_203_chassis_hero_hero.png"),
    ("06-onstepx-goto.jpg", RENDERS / "06_onstepx_goto_drives_hero_hero.png"),
    ("07-dobson-goto-dark.jpg", RENDERS / "09_hex7_114_dobson_v2_hero.png"),
]


def build_post_html() -> str:
    tag_links = "\n      ".join(f'<a class="tag" href="../tags/{t}.html">{t}</a>' for t in TAGS)
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(TITLE)} | snoo.at</title>
  <meta name="description" content="{html.escape(EXCERPT)}">
  <link rel="canonical" href="{SLUG}.html">
  <meta property="og:site_name" content="snoo.at">
  <meta property="og:title" content="{html.escape(TITLE)}">
  <meta property="og:description" content="{html.escape(EXCERPT)}">
  <meta property="og:url" content="https://snoo.at/posts/{SLUG}.html">
  <meta property="og:type" content="article">
  <meta property="og:image" content="https://snoo.at/static/posts/{SLUG}/01-chassis-hero.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(TITLE)}">
  <meta name="twitter:description" content="{html.escape(EXCERPT)}">
  <meta name="twitter:image" content="https://snoo.at/static/posts/{SLUG}/01-chassis-hero.jpg">
  <link rel="stylesheet" href="../static/style.css">
  <link rel="stylesheet" href="../static/pygments.css">
  <link rel="alternate" type="application/rss+xml" title="snoo.at" href="../feed.xml">
  <style>
    .post-content figure {{ margin: 1.8rem 0; }}
    .post-content figure img {{ width: 100%; height: auto; border-radius: 10px; display: block; }}
    .post-content figcaption {{ font-size: 0.88rem; opacity: 0.78; margin-top: 0.55rem; }}
    .post-content table {{ width: 100%; border-collapse: collapse; margin: 1.4rem 0; font-size: 0.92rem; }}
    .post-content th, .post-content td {{ padding: 0.6rem 0.75rem; border-bottom: 1px solid rgba(128,128,128,0.28); text-align: left; vertical-align: top; }}
    .post-content .swatch-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 0.8rem; margin: 1.2rem 0; }}
    .post-content .swatch-card {{ padding: 0.85rem 1rem; border-radius: 10px; border: 1px solid rgba(128,128,128,0.28); }}
    .post-content .swatch-dot {{ display: inline-block; width: 14px; height: 14px; border-radius: 50%; vertical-align: middle; margin-right: 8px; border: 1px solid rgba(128,128,128,0.5); }}
    .post-content .safety-callout {{ padding: 1rem 1.2rem; border-left: 4px solid #e85d04; background: rgba(232,93,4,0.08); border-radius: 0 8px 8px 0; margin: 1.5rem 0; }}
  </style>
</head>
<body>
  <header class="site-header">
    <div class="container">
      <a href="../index.html" class="site-name">snoo.at</a>
      <nav>
        <a href="../index.html">Artikel</a>
        <a href="../about.html">Über mich</a>
        <a href="../feed.xml" title="RSS Feed">RSS</a>
      </nav>
    </div>
  </header>

  <main class="container">
    <article class="post">
      <header class="post-header">
        <div class="post-meta">
          <time datetime="{POST_DATE_DE}">{POST_DATE_DE}</time>
          <span class="reading-time">{READING_TIME}</span>
        </div>
        <h1 class="post-title">{html.escape(TITLE)}</h1>
        <div class="post-tags">
      {tag_links}
        </div>
      </header>

      <section class="post-summary">
        <div>
          <strong>Worum geht's?</strong>
          <p>Wie aus 7 günstigen Kugelspiegeln, 21 Schrittmotoren, echter 3-Punkt-Maxwell-Kinematik und einem 4-Toolhead-3D-Drucker (Snapmaker U1) ein aktiv kollimierendes 12&quot;-Äquivalent-Teleskop entsteht – inklusive ehrlicher Optik-Grenzen und 8 vorab per B-Rep-Audit behobener CAD-Fehler.</p>
        </div>
        <div>
          <strong>Für wen?</strong>
          <p>Maker, 3D-Druck-Enthusiasten (Snapmaker U1, Prusa, Bambu), Amateurastronomen und alle, die Open-Source-Hardware von der Physik-Simulation bis zur fertigen Multi-Plate-3MF nachvollziehen möchten.</p>
        </div>
        <div>
          <strong>Voraussetzungen</strong>
          <p>3D-Drucker (ideal 270×270 mm, alle Teile passen auch auf 220×220 mm), ca. 1,5 kg PETG/ASA (kein PLA!), 7× D114F900 Spiegel, ESP32 + 21× 28BYJ-48 – Gesamtbudget Plan 1 ca. 484 €.</p>
        </div>
      </section>

      <div class="post-content">
        <figure>
          <img src="../static/posts/{SLUG}/01-chassis-hero.jpg" alt="Hex7-114 7-Spiegel-Wabenarray im Blender Cycles Studio-Render">
          <figcaption>Hex7-114: Sieben 114-mm-Spiegel im JWST-Wabenmuster mit goldenen Rahmen, 4,09° vorgewinkelten Pods und 21 Schrittmotor-Aktuatoren (Blender Cycles Render).</figcaption>
        </figure>

        <p><strong>Die Idee:</strong> Das James-Webb-Weltraumteleskop (JWST) hat gezeigt, wie man mit vielen kleinen, aktiv motorisierten Spiegelsegmenten eine riesige Öffnung ersetzt. Lässt sich genau dieses Prinzip als <strong>Open-Source-DIY-Projekt aus dem 3D-Drucker</strong> umsetzen – mit günstigen Standardspiegeln, einem ESP32, 21 kleinen Schrittmotoren und 4-Farben-PETG auf dem <strong>Snapmaker U1</strong>?</p>

        <p>In diesem Beitrag zerlege ich das Projekt <strong>Hex7 (Polyscope)</strong> in sechs kompakte Abschnitte: von der ehrlichen physikalischen Machbarkeit über den radikalen CAD-Umbau (inklusive 8 gefundener Konstruktionsfehler!) bis hin zu den fertigen Druckplatten, der optionalen <strong>OnStepX-GoTo-Montierung</strong> und den freien Downloads auf Snapmaker Space, Printables &amp; Thingiverse.</p>

        <h2 id="abschnitt-1-optik-und-physik">1. Optik &amp; Physik: Was funktioniert wirklich (und wo liegen die Grenzen)?</h2>
        <p>Bevor das erste Gramm Filament durch die Düse läuft, entscheidet das 3D-Raytracing (<code>scripts/optics_and_kinematics.py</code>). Das Projekt existiert in zwei vollständig durchkonstruierten Ausbaustufen:</p>

        <table>
          <thead>
            <tr>
              <th>Merkmal</th>
              <th>Plan 1: Hex7-114 (Kompakt)</th>
              <th>Plan 2: Hex7-203 (Groß)</th>
            </tr>
          </thead>
          <tbody>
            <tr><td><strong>Spiegel (7×)</strong></td><td><code>D114F900</code> sphärisch (~30 €/Stk.)</td><td><code>D203F1600</code> sphärisch (~139 €/Stk.)</td></tr>
            <tr><td><strong>Lichtsammelfläche</strong></td><td><strong>714,5 cm²</strong> (äq. <strong>302 mm / 12&quot;</strong>)</td><td><strong>2.265,6 cm²</strong> (äq. <strong>537 mm / 21,1&quot;</strong>)</td></tr>
            <tr><td><strong>Baugröße / Gewicht</strong></td><td>Ø 37 cm × 0,92 m (~6 kg)</td><td>Ø 68 cm × 1,65 m (~25 kg)</td></tr>
            <tr><td><strong>Außenring-Kippwinkel / z0</strong></td><td><code>4,09°</code> / <code>+9,4 mm</code></td><td><code>3,99°</code> / <code>+16,2 mm</code></td></tr>
            <tr><td><strong>Außenring RMS-Spot</strong></td><td><code>115,3 µm</code> (<code>26,4&quot;</code>)</td><td><code>196,3 µm</code> (<code>25,3&quot;</code>)</td></tr>
            <tr><td><strong>Chassis &amp; Antriebe</strong></td><td>100 % 3D-Druck + 21× <code>28BYJ-48</code> (M3)</td><td>30×30 Alu-Rahmen + 21× <code>NEMA 17</code> (M6)</td></tr>
            <tr><td><strong>Auflösung am Himmel</strong></td><td><strong>0,75&quot;</strong> / Halbschritt (<code>3,26 µm</code> Fokus)</td><td><strong>1,19&quot;</strong> / 1/16-Schritt (<code>9,26 µm</code> Fokus)</td></tr>
            <tr><td><strong>Budget ca.</strong></td><td><strong>~484 €</strong></td><td><strong>~1.530 €</strong></td></tr>
          </tbody>
        </table>

        <h3>Zwei ehrliche Physik-Regeln vor dem Einkauf</h3>
        <ol>
          <li><strong>Unbedingt die lange Brennweite nehmen (<code>D114F900</code> statt <code>D114F450</code>):</strong> Bei halber Brennweite verdoppelt sich der Kippwinkel der äußeren 6 Spiegel von <code>4,09°</code> auf <code>8,27°</code>. Dadurch verschlechtert sich der Off-Axis-Astigmatismus um rund Faktor 4 (<code>2,35 mm</code> Unschärfefleck statt <code>0,60 mm</code>).</li>
          <li><strong>Inkohärente Lichtsammlung statt Planeten-Astrograph:</strong> Da runde Standard-Kugelspiegel um ~4° gekippt werden und 3D-Druck-Kunststoff thermisch im Mikrometer- statt Nanometer-Bereich arbeitet, addieren sich die 7 Bilder inkohärent. Das macht Hex7 ideal für <strong>Photometrie (Exoplaneten-Transits, veränderliche Sterne), Faser-Spektroskopie, Lichtfluss-Messung und als spektakuläres JWST-Auto-Alignment-Demonstrationsgerät</strong> – aber ausdrücklich nicht für knackscharfe Planetenfotografie.</li>
        </ol>

        <p><strong>Kamera direkt im Primärfokus:</strong> Bei einem Öffnungsverhältnis von <code>f/2,43</code> bräuchte ein seitlicher Newton-Fangspiegel über 85 mm kleine Achse und würde fast den gesamten Mittelspiegel abschatten. Eine kompakte Prime-Focus-Kamera (z.&nbsp;B. <em>Svbony SV205</em> USB 3.0 UVC als Nachfolger der eingestellten SV105, oder <em>Raspberry Pi HQ Camera IMX477</em>) vorne in der 3-Arm-Spinne blockiert dagegen nur <strong>3,5 %</strong> (Plan 1) bzw. <strong>1,6 %</strong> (Plan 2) der Gesamtfläche – und liefert direkt das Live-Bild für die automatische 7-Spiegel-Ausrichtung.</p>

        <figure>
          <img src="../static/posts/{SLUG}/02-full-telescope.jpg" alt="Vollständiges Hex7-114 Teleskop mit Carbon-Truss-Streben und Fokusspinne">
          <figcaption>Komplettaufbau Hex7-114 (0,92 m Gesamthöhe): Sechs 16-mm-Carbonrohre laufen exakt im Winkel von 3,18° von den unteren Klemmfassungen zum modularen 6-Segment-Fokusring bei F = 900 mm.</figcaption>
        </figure>

        <h2 id="abschnitt-2-cad-audit">2. Engineering-Audit: 8 reale CAD-Fehler vor dem Drucken gefunden &amp; behoben</h2>
        <p>Für die Druckfreigabe auf dem <strong>Snapmaker U1 (270 × 270 × 270 mm)</strong> wurden die ursprünglichen OpenSCAD-Entwürfe systematisch per OpenCASCADE B-Rep-Audit geprüft. Dabei tauchten <strong>acht echte mechanische Fehler</strong> auf, die in der neuen parametrischen <strong>Build123d-Konstruktion</strong> alle auf <strong>0,000 mm³ Kollisionsfreiheit</strong> korrigiert wurden:</p>

        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Bauteil</th>
              <th>Defekt im Erstentwurf</th>
              <th>Lösung in der B-Rep-v2-Konstruktion</th>
            </tr>
          </thead>
          <tbody>
            <tr><td>1</td><td><code>center_hub ↔ outer_pod</code></td><td>Massiv-Kollision beider Flansche auf <code>Z = 0..10 mm</code>.</td><td><strong>Abgestufter M4-Überlappungsstoß</strong> (<code>Z=0..5</code> + <code>Z=5..10 mm</code>) mit eingesenkten Muttertaschen.</td></tr>
            <tr><td>2</td><td><code>outer_pod</code></td><td>Pod schwebte durch <code>+9,4 mm / 4,09°</code> 5–14 mm in der Luft.</td><td><strong>Massiver Keilsockel plan auf <code>Z = 0,00 mm</code></strong> inkl. Motor-Aussparung darunter.</td></tr>
            <tr><td>3</td><td><code>actuator_pod</code> &amp; <code>nut</code></td><td>Laufmutter hatte eine Nase, aber der Pod keine Führungsnut.</td><td><strong>Integrierte U-Führungstürme</strong> neben allen 21 Spindelbohrungen (0,30 mm Laufspiel).</td></tr>
            <tr><td>4</td><td>Truss-Fassungen</td><td><code>5,5°</code> statt realer <code>3,18°</code> → 36,6 mm Abweichung am Fokusring!</td><td>Exakte Trigonometrie an beiden Enden (<code>3,18°</code> / <code>3,15°</code>) + <strong>geschlitzte M3/M4-Klemmschellen</strong>.</td></tr>
            <tr><td>5</td><td><code>focus_spider</code></td><td>Ø 296 mm bzw. Ø 460 mm passten nicht auf 270×270 mm.</td><td><strong>Modularer 6-Segment-Ring</strong> (60°-Überlappungsbögen + 3 Spinnenarme + Kamera-Nabe).</td></tr>
            <tr><td>6</td><td><code>mirror_cell_203_third</code></td><td>Reiner 120°-Schnitt ohne Schraublaschen.</td><td>Einteilige 203-mm-Zelle für den U1 <em>plus</em> echte abgestufte M4-Laschen für 220×220-Drucker.</td></tr>
            <tr><td>7</td><td><code>outer_wedge_203</code></td><td>Luftspalt zwischen Grundsockel und gekippter Motorplatte.</td><td>Durchgehender massiver <code>3,99°</code>-Keil bis <code>Z = 0,00 mm</code> mit 4× M6-Aluprofil-Anbindung.</td></tr>
            <tr><td>8</td><td><code>goto_gt2_drive_brackets</code></td><td>Lagertasche zu flach für 2× 608ZZ &amp; falsch orientierte Rippen.</td><td>Volle <code>16,5 mm</code>-Lagerbuchse + echte dreieckige Seiten-Knotenbleche.</td></tr>
          </tbody>
        </table>

        <figure>
          <img src="../static/posts/{SLUG}/03-exploded-maxwell.jpg" alt="Explosionsdarstellung von Center Hub, Outer Pod, Maxwell-Laufmuttern und Spiegelzelle #0">
          <figcaption>Explosionsdarstellung der überarbeiteten Mechanik: Stufenflansch, 4,09°-Keilsockel, U-Führungstürme, silber-orange Maxwell-Laufmuttern und gold-gerahmte Spiegelzelle #0.</figcaption>
        </figure>

        <h2 id="abschnitt-3-snapmaker-u1-multicolor">3. Funktionaler 4-Farben-Druck auf dem Snapmaker U1</h2>
        <p>Die vier unabhängigen SnapSwap-Toolheads des <strong>Snapmaker U1</strong> ermöglichen sauberen Mehrfarbdruck praktisch ohne Filament-Abfall – erst recht, wenn alle Farbakzente als <strong>0,60 mm tiefe, bündige Inlays</strong> (3 Layer bei 0,20 mm Schichthöhe, 0,000 mm³ Überlappung) konstruiert werden. Jede Farbe erfüllt eine echte Funktion:</p>

        <div class="swatch-grid">
          <div class="swatch-card"><span class="swatch-dot" style="background:#181a1e"></span><strong>T1 Mattschwarz (PETG/ASA)</strong><br>Struktur-Chassis &amp; Streulicht-Unterdrückung</div>
          <div class="swatch-card"><span class="swatch-dot" style="background:#d4a017"></span><strong>T2 JWST-Gold (PETG/ASA)</strong><br>Wabenrahmen, Segment-IDs (<code>#0–#6</code>) &amp; Winkel-Badges</div>
          <div class="swatch-card"><span class="swatch-dot" style="background:#a8b0ba"></span><strong>T3 Titan-Silber (PETG/ASA)</strong><br>21 Laufmuttern, Kragen &amp; Silikon-Klebe-Zielringe</div>
          <div class="swatch-card"><span class="swatch-dot" style="background:#e85d04"></span><strong>T4 Signal-Orange (PETG/ASA)</strong><br>Ausrichtpfeile (<code>→ #0</code>), Maxwell-Kuppen &amp; Sonnen-Warnring</div>
        </div>

        <figure>
          <img src="../static/posts/{SLUG}/04-focus-spider.jpg" alt="Modularer 6-Segment-Fokusring für das 270x270-mm-Bett">
          <figcaption>Modularer 6-Segment-Fokusring (Ø 296 mm): sechs identische 60°-Überlappungssegmente mit 3,18°-Klemmschellen, drei 2,6-mm-Spinnenarmen und zentraler Kamera-Nabe.</figcaption>
        </figure>

        <h3>Verifizierte Druckplatten-Übersicht (Plan 1: Hex7-114)</h3>
        <p>Gedruckt wird zwingend in <strong>PETG, ASA oder CF-PETG</strong> (kein PLA – verzieht sich in der Wärme!) mit <code>0,20 mm</code> Schichthöhe, <code>4</code> Wandlinien und <code>30 %</code> Gyroid-Infill:</p>

        <table>
          <thead>
            <tr><th>Platte</th><th>Inhalt</th><th>Drucke</th><th>Abmessungen</th><th>PETG ca.</th></tr>
          </thead>
          <tbody>
            <tr><td><strong>P1</strong></td><td><code>1× Center Hub</code> + <code>3× Actuator Nut M3</code></td><td>1×</td><td>136 × 172 × 25 mm</td><td>94 g</td></tr>
            <tr><td><strong>P2</strong></td><td><code>2× Outer Pod (4,09°)</code></td><td><strong>3×</strong> (6 Pods)</td><td>156 × 233 × 38 mm</td><td>227 g (×3 = 682 g)</td></tr>
            <tr><td><strong>P3–P5</strong></td><td><code>Mirror Cells #0/#1</code>, <code>#2/#3</code>, <code>#4/#5</code></td><td>je 1×</td><td>259 × 132 × 12 mm</td><td>je 127 g</td></tr>
            <tr><td><strong>P6</strong></td><td><code>Mirror Cell #6</code> + <code>18× Actuator Nut M3</code></td><td>1×</td><td>234 × 190 × 13 mm</td><td>79 g</td></tr>
            <tr><td><strong>P7</strong></td><td><code>Focus Spider Hub</code> + <code>3× Vanes</code> + <code>3× Arcs</code></td><td>1×</td><td>253 × 196 × 18 mm</td><td>158 g</td></tr>
            <tr><td><strong>P8</strong></td><td><code>3× Focus Spider Arcs</code> (zweite Hälfte)</td><td>1×</td><td>192 × 174 × 18 mm</td><td>113 g</td></tr>
          </tbody>
        </table>
        <p><strong>Gesamtverbrauch Plan 1:</strong> ca. <strong>1,51 kg PETG</strong> (~1,45 kg T1 Mattschwarz + zusammen ~60 g für T2 Gold, T3 Silber und T4 Orange).</p>

        <h2 id="abschnitt-4-plan-2-und-goto">4. Upgrade-Pfad: Plan 2 (Hex7-203, 21&quot;-Äquivalent) &amp; OnStepX GoTo</h2>
        <p>Für die große Ausbaustufe <strong>Plan 2 (Hex7-203)</strong> sitzen sieben 203-mm-Spiegel (<code>F = 1600 mm</code>) auf einem starren 30×30-mm-Aluprofil-Sechseckrahmen mit 21× <code>NEMA 17</code> und selbsthemmenden <code>M6</code>-Spindeln. Dank des 270×270-mm-Druckbetts druckt der Snapmaker U1 sogar die kompletten 203-mm-Spiegelzellen an einem einzigen Stück.</p>

        <figure>
          <img src="../static/posts/{SLUG}/05-plan2-hex7-203.jpg" alt="Plan 2 Hex7-203 7-Spiegel-Chassis mit 537 mm äquivalenter Öffnung">
          <figcaption>Plan 2 (Hex7-203): 537 mm (21,1&quot;) äquivalente Öffnung mit 3,99°-Keilen und einteiligen 203-mm-Spiegelzellen.</figcaption>
        </figure>

        <p>Damit sich alle 7 Spiegel entspannt auf einen ruhenden Referenzstern justieren lassen, liegen fertige <strong>OnStepX Alt-Az GoTo-Antriebsblöcke</strong> für ein günstiges <code>FYSETC E4</code> Board (ESP32 + 4× TMC2209 + WLAN für Stellarium &amp; SkySafari) bei: als 2-Stufen-GT2-Antrieb (<code>103,1:1</code>, ~135 € Zusatzbudget) für Plan 1 und als <code>NEMA 17 PG5</code> Planetengetriebe-Antrieb (<code>203,4:1</code>, ~215 € inkl. Multiplex-Rockerbox) für Plan 2.</p>

        <figure>
          <img src="../static/posts/{SLUG}/07-dobson-goto-dark.jpg" alt="Hex7-114 auf anthrazit-schwarzer Dobson-GoTo-Montierung mit OnStepX, NEMA 17 und Svbony SV205 Kamera">
          <figcaption>Gesamtaufbau Plan 1 (Hex7-114) auf der anthrazit-/mattschwarzen Alt-Az-Dobson-GoTo-Montierung: GT2-Riemenantrieb auf Ø 280-mm-Höhenrädern, STEPPERONLINE NEMA 17, FYSETC-E4-OnStepX-Box und Svbony SV205 im Primärfokus (Blender Cycles Render).</figcaption>
        </figure>

        <figure>
          <img src="../static/posts/{SLUG}/06-onstepx-goto.jpg" alt="OnStepX Alt-Az GoTo-Antriebsblöcke für Plan 1 und Plan 2">
          <figcaption>OnStepX Alt-Az GoTo-Antriebsblöcke: rechts der 2-Stufen-GT2-Block mit voller 608ZZ-Doppellagerbuchse (Plan 1), links der PG5-Block mit dreieckigen Knotenblechen (Plan 2).</figcaption>
        </figure>

        <h2 id="abschnitt-5-elektronik-und-auto-alignment">5. Elektronik, Firmware &amp; Auto-Alignment (Update: M3-Einpresshülsen &amp; ESP32-POE-ISO)</h2>
        <p>Die aktualisierten Plan-1-Druckteile (v2) nutzen an allen belasteten Stellen <strong>83× M3-Messing-Einpresshülsen</strong> (<code>Ø 4,6 mm</code> Bohrung für M3×5,7) – darunter alle 42 Motorhalter, 21 Federanker, 12 Truss-Klemmschellen, 6 Fokusring-Stöße sowie <strong>2× radiale M3-Klemmschrauben</strong> für die 1,25″-Hülse der <strong>Svbony SV205</strong>.</p>
        <p>Ein einzelner <strong>ESP32</strong> (oder direkt ein <strong>Olimex ESP32-POE-ISO</strong> mit I²C auf <code>GPIO13/32</code> + Ethernet-TCP auf Port <code>7070</code>) steuert über sechs <code>MCP23017</code>-Expander (<code>0x20–0x25</code>, 96 GPIOs) alle 21 <code>ULN2003</code>-Treiber sequenziell – nach jeder Fahrt werden alle Spulen stromlos geschaltet. Das selbsthemmende M3-Gewinde hält die Spiegelstellung ohne Wärme-Flimmern; ein gemeinsames <code>12 V / 5 A</code>-Netzteil speist das GoTo-Board (<code>FYSETC E4</code>) und über einen <code>5 V / 3 A</code>-Buck-Converter die 21 Spiegel-Aktuatoren. Das Getriebespiel der 28BYJ-48 wird per Software-Backlash-Kompensation eliminiert.</p>

        <pre><code>1. Wiggle-Test  → TILT m 80 0 bewegt Spiegel #m; Kamera ordnet alle 7 Spots eindeutig zu
2. Überlagerung → Jeden Spiegel per TILT ins Fadenkreuz (cx, cy) fahren
3. Fokus-Sweep  → Pro Spiegel PISTON m ±50 verfahren, bis Spot-FWHM minimal ist</code></pre>

        <h2 id="abschnitt-6-downloads-und-sicherheit">6. Open-Source-Dateien &amp; Sicherheit</h2>
        <p>Alle verifizierten <strong>Snapmaker-U1-4-Farben-`.3mf`-Dateien</strong> (8 Platten Plan 1, 6 Platten Plan 2, 2 Platten GoTo), Single-Color-STLs, editierbare B-Rep-<code>.step</code>-Dateien, BOMs, das Raytracing-Skript und die ESP32-/OnStepX-Firmwares stehen frei unter <strong>CC BY-SA 4.0</strong> auf <strong>Snapmaker Space</strong> sowie vorbereitet für <strong>Printables &amp; Thingiverse</strong> bereit.</p>

        <div class="safety-callout">
          <strong>⚠️ Wichtiger Sicherheitshinweis (Sonne):</strong> Richte dieses Teleskop <strong>niemals</strong> ohne geprüfte <em>Baader AstroSolar ND 5.0</em> Filterfolie vor allen 7 Spiegeln in Richtung Sonne! Gebündelte 714 cm² (Plan 1) bis 2.266 cm² (Plan 2, &gt; 200 W im Fokus) entzünden sofort die Kamera und führen zu bleibender Erblindung.
        </div>
      </div>

      <section class="post-related">
        <h3>Das könnte dich auch interessieren</h3>
        <ul>
          <li>
            <a href="lokale-ki-buchhaltung.html">Lokale KI in der Buchhaltung: Was wirklich funktioniert (und was nicht)</a>
            <span class="related-meta">08.12.2026 · 4 min</span>
          </li>
          <li>
            <a href="openclaw-raspberry-pi-auction-watcher.html">OpenClaw Raspberry Pi Auction Watcher</a>
            <span class="related-meta">snoo.at</span>
          </li>
          <li>
            <a href="jev-system-one.html">Jev: Ein Modell, das keinen Text schreibt</a>
            <span class="related-meta">20.09.2026 · 8 min</span>
          </li>
        </ul>
      </section>

      <div class="post-cta">
        Noch Fragen zum Bauplan, zur Optik oder zum Snapmaker-U1-Druckprofil? <a href="mailto:office@snoo.at">office@snoo.at</a>
      </div>

      <div class="post-disclaimer">
        Hinweis: Dieser Beitrag, die CAD-B-Rep-Verifikation und die Renderings wurden mithilfe eines KI-Assistenzsystems erstellt und von Michael final geprüft.
      </div>

      <footer class="post-footer">
        <a href="../index.html" class="back-link">← Alle Artikel</a>
      </footer>
    </article>
  </main>

  <footer class="site-footer">
    <div class="container">
      <span>© 2026 Michael Plöckinger</span>
      <span>
        <a href="../about.html">Über mich</a> ·
        <a href="../imprint.html">Impressum</a> ·
        <a href="../privacy.html">Datenschutz</a>
      </span>
    </div>
  </footer>
</body>
</html>
"""


def build_tag_page_html(tag: str) -> str:
    tag_links = "\n        ".join(f'<a class="tag" href="{t}.html">{t}</a>' for t in TAGS)
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{tag} | snoo.at</title>
  <meta name="description" content="Artikel zum Tag {tag}">
  <link rel="canonical" href="{tag}.html">
  <meta property="og:site_name" content="snoo.at">
  <meta property="og:title" content="#{tag} — snoo.at">
  <meta property="og:description" content="Artikel zum Tag {tag}">
  <meta property="og:url" content="https://snoo.at/tags/{tag}.html">
  <meta property="og:type" content="website">
  <link rel="stylesheet" href="../static/style.css">
  <link rel="stylesheet" href="../static/pygments.css">
  <link rel="alternate" type="application/rss+xml" title="snoo.at" href="../feed.xml">
</head>
<body>
  <header class="site-header">
    <div class="container">
      <a href="../index.html" class="site-name">snoo.at</a>
      <nav>
        <a href="../index.html">Artikel</a>
        <a href="../about.html">Über mich</a>
        <a href="../feed.xml" title="RSS Feed">RSS</a>
      </nav>
    </div>
  </header>
  <main class="container">
    <section class="tag-page">
      <header class="tag-header">
        <p class="tag-label">Tag</p>
        <h1>#{tag}</h1>
        <p class="tag-count">1 Artikel</p>
      </header>
      <div class="post-list">
        <article class="post-card">
          <div class="post-meta">
            <time datetime="{POST_DATE_DE}">{POST_DATE_DE}</time>
            <span class="reading-time">{READING_TIME}</span>
          </div>
          <h2 class="post-title">
            <a href="../posts/{SLUG}.html">{html.escape(TITLE)}</a>
          </h2>
          <p class="post-card-excerpt">{html.escape(EXCERPT)}</p>
          <div class="post-tags">
            {tag_links}
          </div>
        </article>
      </div>
    </section>
  </main>
  <footer class="site-footer">
    <div class="container">
      <span>© 2026 Michael Plöckinger</span>
      <span>
        <a href="../about.html">Über mich</a> ·
        <a href="../imprint.html">Impressum</a> ·
        <a href="../privacy.html">Datenschutz</a>
      </span>
    </div>
  </footer>
</body>
</html>
"""


def stage_assets() -> None:
    if STAGE.exists():
        shutil.rmtree(STAGE)
    img_dir = STAGE / "images"
    tag_dir = STAGE / "tags"
    social_dir = STAGE / "social"
    for d in (img_dir, tag_dir, social_dir):
        d.mkdir(parents=True, exist_ok=True)

    # Optimize 6 Blender renders to crisp web JPEGs (max 1400px, quality 90)
    for dst_name, src_path in IMAGE_MAP:
        im = Image.open(src_path).convert("RGB")
        im.thumbnail((1400, 1050), Image.Resampling.LANCZOS)
        im.save(img_dir / dst_name, format="JPEG", quality=90, optimize=True)

    # Copy Instagram carousel slides to social/
    for ext in ("*.png", "*.jpg"):
        for p in sorted((SOCIAL_IG / "carousel").glob(ext)):
            im = Image.open(p).convert("RGB")
            im.save(social_dir / (p.stem + ".jpg"), format="JPEG", quality=90, optimize=True)

    (STAGE / f"{SLUG}.html").write_text(build_post_html(), encoding="utf-8")
    for t in TAGS:
        (tag_dir / f"{t}.html").write_text(build_tag_page_html(t), encoding="utf-8")


def deploy_via_ssh() -> None:
    if not SSH_HOST or not REMOTE_ROOT:
        raise RuntimeError("Set SNOO_SSH_HOST and SNOO_REMOTE_ROOT environment variables before deploying.")
    # 1. Create remote dirs
    subprocess.run(
        [
            "ssh", "-o", "BatchMode=yes", SSH_HOST,
            f"mkdir -p {REMOTE_ROOT}/static/posts/{SLUG} {REMOTE_ROOT}/static/social/{SLUG}",
        ],
        check=True,
    )
    # 2. Upload post HTML, images, and social carousel
    subprocess.run(["scp", "-q", str(STAGE / f"{SLUG}.html"), f"{SSH_HOST}:{REMOTE_ROOT}/posts/{SLUG}.html"], check=True)
    subprocess.run(
        ["scp", "-q", *[str(p) for p in sorted((STAGE / "images").glob("*.jpg"))], f"{SSH_HOST}:{REMOTE_ROOT}/static/posts/{SLUG}/"],
        check=True,
    )
    social_files = [str(p) for p in sorted((STAGE / "social").glob("*.jpg"))]
    if social_files:
        subprocess.run(
            ["scp", "-q", *social_files, f"{SSH_HOST}:{REMOTE_ROOT}/static/social/{SLUG}/"],
            check=True,
        )
    # 3. Upload tag pages (only if not already existing on server, else prepend card cleanly via python below)
    for t in TAGS:
        remote_tag = f"{REMOTE_ROOT}/tags/{t}.html"
        chk = subprocess.run(["ssh", "-o", "BatchMode=yes", SSH_HOST, f"test -f {remote_tag}"])
        if chk.returncode != 0:
            subprocess.run(["scp", "-q", str(STAGE / "tags" / f"{t}.html"), f"{SSH_HOST}:{remote_tag}"], check=True)

    # 4. Safely & idempotently update index.html, feed.xml, sitemap.xml, and any pre-existing tag pages on remote
    index_card = (
        f'    <article class="post-card">\n'
        f'      <div class="post-meta">\n'
        f'        <time datetime="{POST_DATE_DE}">{POST_DATE_DE}</time>\n'
        f'        <span class="reading-time">{READING_TIME}</span>\n'
        f'      </div>\n'
        f'      <h2 class="post-title">\n'
        f'        <a href="posts/{SLUG}.html">{html.escape(TITLE)}</a>\n'
        f'      </h2>\n'
        f'      <p class="post-card-excerpt">{html.escape(EXCERPT)}</p>\n'
        f'      <div class="post-tags">\n'
        + "".join(f'        <a class="tag" href="tags/{t}.html">{t}</a>\n' for t in TAGS)
        + '      </div>\n    </article>\n\n'
    )
    tag_card = index_card.replace('href="posts/', 'href="../posts/').replace('href="tags/', 'href="')
    feed_item = (
        f'    <item>\n'
        f'      <title>{html.escape(TITLE)}</title>\n'
        f'      <link>https://snoo.at/posts/{SLUG}.html</link>\n'
        f'      <guid>https://snoo.at/posts/{SLUG}.html</guid>\n'
        f'      <pubDate>{POST_DATE_RFC2822}</pubDate>\n'
        + "".join(f'      <category>{t}</category>\n' for t in TAGS)
        + f'      <description><![CDATA[<p>{html.escape(EXCERPT)}</p>]]></description>\n'
        f'    </item>\n\n'
    )
    sitemap_entry = f'  <url>\n    <loc>https://snoo.at/posts/{SLUG}.html</loc>\n  </url>\n'

    remote_patch_py = f"""
import re
from pathlib import Path

root = Path("{REMOTE_ROOT}")
slug = "{SLUG}"

# Backup index, feed, sitemap (first time only)
for name in ("index.html", "feed.xml", "sitemap.xml"):
    p = root / name
    bak = root / (name + ".bak_pre_hex7")
    if p.exists() and not bak.exists():
        bak.write_bytes(p.read_bytes())

# 1) index.html
idx_p = root / "index.html"
idx_txt = idx_p.read_text(encoding="utf-8")
if f"posts/{{slug}}.html" not in idx_txt:
    card = {index_card!r}
    idx_txt = idx_txt.replace('<section class="post-list">', '<section class="post-list">\\n\\n' + card, 1)
    idx_p.write_text(idx_txt, encoding="utf-8")
    print("Updated index.html")
else:
    print("index.html already contains post")

# 2) feed.xml
feed_p = root / "feed.xml"
feed_txt = feed_p.read_text(encoding="utf-8")
if f"posts/{{slug}}.html" not in feed_txt:
    item = {feed_item!r}
    feed_txt = re.sub(r"<lastBuildDate>.*?</lastBuildDate>", "<lastBuildDate>{POST_DATE_RFC2822}</lastBuildDate>", feed_txt, count=1)
    feed_txt = feed_txt.replace("<item>", item + "    <item>", 1)
    feed_p.write_text(feed_txt, encoding="utf-8")
    print("Updated feed.xml")
else:
    print("feed.xml already contains post")

# 3) sitemap.xml
sm_p = root / "sitemap.xml"
sm_txt = sm_p.read_text(encoding="utf-8")
if f"posts/{{slug}}.html" not in sm_txt:
    entry = {sitemap_entry!r}
    sm_txt = sm_txt.replace("</urlset>", entry + "</urlset>", 1)
    sm_p.write_text(sm_txt, encoding="utf-8")
    print("Updated sitemap.xml")
else:
    print("sitemap.xml already contains post")

# 4) Pre-existing tag pages
for t in {TAGS!r}:
    tp = root / "tags" / f"{{t}}.html"
    if tp.exists():
        ttxt = tp.read_text(encoding="utf-8")
        if f"posts/{{slug}}.html" not in ttxt:
            tcard = {tag_card!r}
            ttxt = ttxt.replace('<div class="post-list">', '<div class="post-list">\\n' + tcard, 1)
            m = re.search(r'<p class="tag-count">(\\d+) Artikel</p>', ttxt)
            if m:
                n = int(m.group(1)) + 1
                ttxt = ttxt.replace(m.group(0), f'<p class="tag-count">{{n}} Artikel</p>', 1)
            tp.write_text(ttxt, encoding="utf-8")
            print(f"Updated existing tag page: {{t}}.html")
"""
    subprocess.run(
        ["ssh", "-o", "BatchMode=yes", SSH_HOST, "python3 -"],
        input=remote_patch_py.encode("utf-8"),
        check=True,
    )
    print("DEPLOY COMPLETE -> https://snoo.at/posts/hex7-jwst-diy-teleskop.html")


if __name__ == "__main__":
    stage_assets()
    deploy_via_ssh()
