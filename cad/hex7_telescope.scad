// ============================================================================
// Hex7-DIY-Teleskop (JWST-inspiriertes 7-Spiegel-Array fuer D114F900 Spiegel)
// Parametrisches OpenSCAD-Modell — ausgelegt fuer Standard-3D-Drucker (220x220)
// ============================================================================
// Benutzung:
//   Waehle unten `PART` aus ("assembly", "center_hub", "outer_pod",
//   "mirror_cell", "actuator_nut", "focus_spider") und rendere mit F6 (STL).
// ============================================================================

PART = "assembly"; // "assembly" | "center_hub" | "outer_pod" | "mirror_cell" | "actuator_nut" | "focus_spider"

// --- Optische & Geometrische Parameter (D114F900) ---
mirror_dia        = 114.0;   // Spiegeldurchmesser (eBay SKYOPTIKST D114)
mirror_clearance  = 0.8;     // Spiel in der 3D-Druck-Fassung
mirror_thick      = 14.0;    // Glasdicke ca. 14 mm
ring_radius       = 128.0;   // Mittenabstand Zentrum -> aeusserer Spiegel
outer_tilt_deg    = 4.09;    // Optimaler Kippwinkel nach innen fuer F=900mm
outer_z_offset    = 9.5;     // Optimaler Piston-Vorversatz fuer F=900mm
focal_length      = 900.0;   // Brennweite

// --- 3-Punkt-Aufhaengung & 28BYJ-48 Aktuator ---
mount_radius      = 45.0;    // Teilkreisradius der 3 Aktuatoren (120 deg)
motor_dia         = 28.4;    // 28BYJ-48 Gehaeuse-Durchmesser
motor_tab_dist    = 35.0;    // Bohrungsabstand der Motorlaschen
motor_height      = 19.5;    // Motorhoehe
m3_hole           = 3.3;     // Durchgangsbohrung M3
m4_hole           = 4.3;     // Verschraubung Segmente M4
truss_od          = 16.2;    // Fuer 16 mm Alu- oder Carbonrohr

// --- Fertigungsparameter ---
wall              = 4.0;
base_thick        = 10.0;
$fn               = 64;

// ============================================================================
// Modul: 3-Punkt-Spiegelzelle (7x drucken, PETG / ASA / CF-PETG)
// ============================================================================
module mirror_cell() {
    cell_od = mirror_dia + 2 * wall + mirror_clearance;
    cell_id = mirror_dia + mirror_clearance;

    difference() {
        union() {
            // Grundplatte mit Versteifungsrippen
            cylinder(d = cell_od, h = 6.0);
            // Niedriger Schutzkragen (haelt Spiegel zentriert, Silikon-Klebepads tragen)
            cylinder(d = cell_od, h = 11.0);
            // 3 Feder-Oesen aussen (versetzt um 60 deg zu den Aktuatoren)
            for (a = [60, 180, 300]) {
                rotate([0, 0, a])
                    translate([cell_od / 2 + 4, 0, 3])
                        cylinder(d = 10, h = 6, center = true);
            }
        }

        // Spiegel-Aufnahme
        translate([0, 0, 5.0])
            cylinder(d = cell_id, h = 20.0);

        // Gewichtserleichterung / Lueftung in der Mitte
        translate([0, 0, -1])
            cylinder(d = 38.0, h = 10.0);

        // 3x Maxwell-Kinematik-Aufnahmen an der Unterseite (auf R = mount_radius)
        // Punkt 0: Kegelpfanne (3 DOF fixiert)
        rotate([0, 0, 0])
            translate([mount_radius, 0, -0.1])
                cylinder(d1 = 7.0, d2 = 1.0, h = 3.5);

        // Punkt 1: Radial-V-Nut (2 DOF fixiert)
        rotate([0, 0, 120])
            translate([mount_radius, 0, -0.1])
                hull() {
                    translate([-4, 0, 0]) cylinder(d1 = 6.0, d2 = 1.0, h = 3.0);
                    translate([4, 0, 0])  cylinder(d1 = 6.0, d2 = 1.0, h = 3.0);
                }

        // Punkt 2: Ebene Auflageflaeche (1 DOF fixiert -> hier eingesenkte Stahl-Unterlegscheibe einkleben)
        rotate([0, 0, 240])
            translate([mount_radius, 0, -0.1])
                cylinder(d = 10.2, h = 1.2);

        // Bohrungen in den 3 Feder-Oesen
        for (a = [60, 180, 300]) {
            rotate([0, 0, a])
                translate([cell_od / 2 + 4, 0, -1])
                    cylinder(d = m3_hole, h = 10);
        }

        // 3 Belueftungs- & Klebe-Oeffnungen fuer neutrales Aquariensilikon
        for (a = [0, 120, 240]) {
            rotate([0, 0, a])
                translate([34, 0, -1])
                    cylinder(d = 12, h = 10);
        }
    }
}

// ============================================================================
// Modul: Aktuator-Aufnahme-Muster (3x 28BYJ-48 + Federanker + Anti-Rotationsfuehrung)
// ============================================================================
module actuator_pod_core() {
    pod_r = 62.0; // Sechseck-Umkreisradius eines einzelnen Spiegel-Moduls
    difference() {
        // Sechseckige Basisplatte
        cylinder(r = pod_r, h = base_thick, $fn = 6);

        // Mittel-Aussparung (Kabeldurchfuehrung & Gewicht)
        translate([0, 0, -1])
            cylinder(d = 34.0, h = base_thick + 2);

        // 3x 28BYJ-48 Motor-Aufnahmen auf mount_radius
        for (a = [0, 120, 240]) {
            rotate([0, 0, a]) {
                // Spindel-Durchbruch exakt auf mount_radius
                // Hinweis: Die Welle des 28BYJ-48 ist 8 mm exzentrisch zum Motorgehaeuse!
                translate([mount_radius, 0, -1])
                    cylinder(d = 10.5, h = base_thick + 2);
                // M3-Befestigungsbohrungen des 28BYJ-48 (Gehaeuse liegt 8 mm nach innen)
                translate([mount_radius - 8.0, motor_tab_dist / 2, -1])
                    cylinder(d = m3_hole, h = base_thick + 2);
                translate([mount_radius - 8.0, -motor_tab_dist / 2, -1])
                    cylinder(d = m3_hole, h = base_thick + 2);
            }
        }

        // 3x Federanker-Bohrungen (gegenueber den Spiegelzellen-Oesen)
        for (a = [60, 180, 300]) {
            rotate([0, 0, a])
                translate([58.0, 0, -1])
                    cylinder(d = m3_hole, h = base_thick + 2);
        }
    }
}

// ============================================================================
// Modul: Zentral-Segment (1x drucken) — traegt Spiegel #0 + 6 Flansche fuer Aussen-Pods
// ============================================================================
module center_hub() {
    difference() {
        union() {
            actuator_pod_core();
            // 6 Verbindungsflansche nach aussen (fuer M4-Verschraubung mit den 6 Aussen-Pods)
            for (k = [0:5]) {
                rotate([0, 0, k * 60 + 30])
                    translate([58, -12, 0])
                        cube([14, 24, base_thick]);
            }
        }
        // M4-Verbindungsbohrungen an allen 6 Flanschen
        for (k = [0:5]) {
            rotate([0, 0, k * 60 + 30]) {
                translate([65, -6, -1]) cylinder(d = m4_hole, h = base_thick + 2);
                translate([65,  6, -1]) cylinder(d = m4_hole, h = base_thick + 2);
            }
        }
    }
}

// ============================================================================
// Modul: Aeusserer Spiegel-Pod (6x drucken) — vorgewinkelt um 4.09 deg & z0 = +9.5 mm
// ============================================================================
module outer_pod() {
    // Die Basisflaeche liegt auf Z=0 fuer einfachen Druck; der Spiegeltraeger-Kopf
    // ist konstruktiv um outer_tilt_deg nach innen (-X) gekippt!
    difference() {
        union() {
            // Unterer Anschlussflansch zum center_hub (liegt flach auf Z=0)
            translate([-68, -14, 0])
                cube([20, 28, base_thick]);

            // Vorgewinkelter Pod-Koerper
            translate([0, 0, outer_z_offset])
                rotate([0, -outer_tilt_deg, 0])
                    actuator_pod_core();

            // Truss-Rohr-Sockel am Aussenrand (fuer 6x 16 mm Alu-/Carbon-Streben)
            translate([64, 0, 0])
                cylinder(d = truss_od + 10, h = 28);
        }

        // Durchbruch fuer Truss-Rohr (leicht nach innen geneigt zum Fokusring)
        translate([64, 0, 4])
            rotate([0, -5.5, 0])
                cylinder(d = truss_od, h = 30);

        // M4-Flanschbohrungen passend zum center_hub
        translate([-63, -6, -1]) cylinder(d = m4_hole, h = base_thick + 2);
        translate([-63,  6, -1]) cylinder(d = m4_hole, h = base_thick + 2);

        // Alles unter Z=0 sauber abschneiden fuer ebene Druckbett-Auflage
        translate([-100, -100, -30])
            cube([200, 200, 30]);
    }
}

// ============================================================================
// Modul: Spindel-Laufmutter mit Kugelkuppe (21x drucken, 1x M3-Messingmutter einpressen)
// ============================================================================
module actuator_nut() {
    difference() {
        union() {
            cylinder(d = 10.0, h = 10.0);
            // Halbkugel oben als Kontaktpunkt zur Maxwell-Kinematik
            translate([0, 0, 10.0])
                sphere(d = 6.0);
            // Anti-Rotations-Nase (laeuft in kleiner Fuehrungsschiene)
            translate([0, -1.8, 0])
                cube([8.5, 3.6, 8.0]);
        }
        // Durchgangsloch M3
        translate([0, 0, -1])
            cylinder(d = 3.4, h = 11.0);
        // Sechskant-Tasche fuer M3-Mutter (SW 5.5 mm -> 6.35 mm Umkreis + Spiel)
        translate([0, 0, 1.5])
            cylinder(d = 6.5, h = 3.0, $fn = 6);
    }
}

// ============================================================================
// Modul: Vorderer Prime-Focus-Empfaengerring (F = 900 mm, fuer RPi HQ Cam / Astro-Cam)
// ============================================================================
module focus_spider() {
    outer_ring_r = 148.0; // Etwas kleiner als Spiegelarray (konische Truss-Streben)
    hub_dia      = 58.0;  // Zentrale Kamera-Nabe (klein halten gegen Obstruktion!)
    vane_thick   = 2.2;
    ring_h       = 18.0;

    difference() {
        union() {
            // Aussenring
            difference() {
                cylinder(r = outer_ring_r, h = ring_h);
                translate([0, 0, -1])
                    cylinder(r = outer_ring_r - 12, h = ring_h + 2);
            }
            // 3 Spinnen-Arme (120 deg)
            for (a = [0, 120, 240]) {
                rotate([0, 0, a])
                    translate([hub_dia / 2 - 2, -vane_thick / 2, 0])
                        cube([outer_ring_r - hub_dia / 2 - 8, vane_thick, ring_h]);
            }
            // Zentrale Kamera-Nabe
            cylinder(d = hub_dia, h = ring_h);
        }

        // Zentraler Durchlass fuer 1,25" Steckhuelse (31.8 mm) oder CS-Mount
        translate([0, 0, -1])
            cylinder(d = 32.0, h = ring_h + 2);

        // 4x M2.5 Bohrungen fuer Raspberry Pi HQ Camera (30 x 30 mm Raster)
        for (sx = [-15, 15], sy = [-15, 15]) {
            translate([sx, sy, -1])
                cylinder(d = 2.7, h = ring_h + 2);
        }

        // 6x Truss-Rohr-Klemmen am Aussenring
        for (k = [0:5]) {
            rotate([0, 0, k * 60 + 30])
                translate([outer_ring_r - 6, 0, -1])
                    cylinder(d = truss_od, h = ring_h + 2);
        }
    }
}

// ============================================================================
// Komplett-Ansicht (Visualisierung aller 7 Spiegel + Fokusring)
// ============================================================================
module assembly_preview() {
    // 1. Zentrales Modul + Spiegel #0
    color("SlateGray") center_hub();
    translate([0, 0, 22]) {
        color("DimGray") mirror_cell();
        color("LightSteelBlue", 0.85)
            translate([0, 0, 6]) cylinder(d = mirror_dia, h = mirror_thick);
    }

    // 2. Sechs aeussere Module + Spiegel #1..#6
    for (k = [0:5]) {
        rotate([0, 0, k * 60 + 30]) {
            translate([ring_radius, 0, 0]) {
                color("SlateGray") outer_pod();
                translate([0, 0, outer_z_offset])
                    rotate([0, -outer_tilt_deg, 0])
                        translate([0, 0, 22]) {
                            color("DimGray") mirror_cell();
                            color("LightSteelBlue", 0.85)
                                translate([0, 0, 6]) cylinder(d = mirror_dia, h = mirror_thick);
                        }
            }
        }
    }

    // 3. Empfaengerring bei F = 900 mm (skaliert/visualisiert auf halber Hoehe fuer Vorschau)
    // Fuer echte Hoehe: z = focal_length (900 mm)
    translate([0, 0, focal_length])
        color("SteelBlue") focus_spider();
}

// --- Auswahl rendern ---
if      (PART == "assembly")     assembly_preview();
else if (PART == "center_hub")   center_hub();
else if (PART == "outer_pod")    outer_pod();
else if (PART == "mirror_cell")  mirror_cell();
else if (PART == "actuator_nut") actuator_nut();
else if (PART == "focus_spider") focus_spider();
