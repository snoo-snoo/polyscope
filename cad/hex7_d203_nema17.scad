// ============================================================================
// Plan 2: Hex7-203 DIY-Teleskop (7x D203F1600 + 21x NEMA 17 + 30x30 Aluprofil)
// Parametrisches OpenSCAD-Modell fuer 3D-Druck-Adapter + Gesamtansicht
// ============================================================================
// Benutzung:
//   Waehle `PART` aus ("assembly", "center_plate_203", "outer_wedge_203",
//   "mirror_cell_203", "mirror_cell_203_third", "actuator_nut_m6",
//   "focus_spider_203") und rendere mit F6 (STL).
//   Hinweis: `mirror_cell_203_third` druckt ein 120-deg-Drittel (passt auf
//   220x220 mm Druckbetten; 3x drucken & mit M4 verschrauben = 1 Spiegelzelle).
// ============================================================================

PART = "assembly"; // "assembly" | "center_plate_203" | "outer_wedge_203" | "mirror_cell_203" | "mirror_cell_203_third" | "actuator_nut_m6" | "focus_spider_203"

// --- Optische & Geometrische Parameter (D203F1600) ---
mirror_dia        = 203.0;   // Spiegeldurchmesser (Skyoptikst D203F1600)
mirror_clearance  = 1.2;     // Spiel in der Spiegelzelle
mirror_thick      = 22.0;    // Glasdicke ca. 22 mm
ring_radius       = 222.0;   // Mittenabstand Zentrum -> aeusserer Spiegel
outer_tilt_deg    = 3.99;    // Optimaler Kippwinkel nach innen fuer F=1600mm
outer_z_offset    = 16.2;    // Optimaler Piston-Vorversatz fuer F=1600mm
focal_length      = 1600.0;  // Brennweite

// --- 3-Punkt-Kinematik & NEMA 17 ---
mount_radius      = 72.0;    // 0.71 * R_mirror (optimaler Bessel-Stuetzkreis)
nema_bolt_spacing = 31.0;    // Standard NEMA 17 Lochabstand (31x31 mm)
nema_pilot_dia    = 22.6;    // NEMA 17 Zentrierbund (22 mm + Spiel)
m3_hole           = 3.4;     // NEMA 17 Befestigung
m4_hole           = 4.4;     // Zellen-Verbinder
m6_hole           = 6.5;     // Befestigung am 30x30 Alu-Nutprofil
truss_od          = 20.4;    // Fuer 20 mm Carbon- oder Alurohr

wall              = 6.0;
plate_thick       = 12.0;
$fn               = 72;

// ============================================================================
// Modul: NEMA 17 Bohrbild (1 Motor, zentriert auf [0, 0])
// ============================================================================
module nema17_cutout(h = 30) {
    cylinder(d = nema_pilot_dia, h = h, center = true);
    for (sx = [-1, 1], sy = [-1, 1]) {
        translate([sx * nema_bolt_spacing / 2, sy * nema_bolt_spacing / 2, 0])
            cylinder(d = m3_hole, h = h, center = true);
    }
}

// ============================================================================
// Modul: Spiegelzelle 203 mm (kompletter Ring fuer >= 240 mm Druckbett)
// ============================================================================
module mirror_cell_203() {
    cell_od = mirror_dia + 2 * wall + mirror_clearance; // ~216.2 mm
    cell_id = mirror_dia + mirror_clearance;            // ~204.2 mm

    difference() {
        union() {
            // Stabile Grundplatte (8 mm dick wegen ~2 kg Spiegelgewicht)
            cylinder(d = cell_od, h = 8.0);
            // Schutzkragen (haelt Spiegel + Aufnahme fuer 3 lose Sicherungsclips)
            cylinder(d = cell_od, h = 16.0);
            // 3 Feder-Oesen aussen (60, 180, 300 deg)
            for (a = [60, 180, 300]) {
                rotate([0, 0, a])
                    translate([cell_od / 2 + 6, 0, 4])
                        cylinder(d = 14, h = 8, center = true);
            }
        }

        // Spiegel-Aufnahme
        translate([0, 0, 8.0])
            cylinder(d = cell_id, h = 25.0);

        // Gewichtserleichterung / Auskuehlung in der Mitte
        translate([0, 0, -1])
            cylinder(d = 80.0, h = 12.0);

        // 3x Maxwell-Kinematik-Aufnahmen an der Unterseite auf R = mount_radius (72 mm)
        // Punkt 0: Kegelpfanne (3 DOF)
        rotate([0, 0, 0])
            translate([mount_radius, 0, -0.1])
                cylinder(d1 = 12.0, d2 = 2.0, h = 5.0);

        // Punkt 1: Radiale V-Nut (2 DOF)
        rotate([0, 0, 120])
            translate([mount_radius, 0, -0.1])
                hull() {
                    translate([-6, 0, 0]) cylinder(d1 = 10.0, d2 = 2.0, h = 4.5);
                    translate([6, 0, 0])  cylinder(d1 = 10.0, d2 = 2.0, h = 4.5);
                }

        // Punkt 2: Ebene Auflageflaeche (Tasche fuer M6 DIN 9021 Stahlscheibe 18 mm)
        rotate([0, 0, 240])
            translate([mount_radius, 0, -0.1])
                cylinder(d = 18.4, h = 2.0);

        // Feder-Oesen Bohrungen (M4)
        for (a = [60, 180, 300]) {
            rotate([0, 0, a])
                translate([cell_od / 2 + 6, 0, -1])
                    cylinder(d = m4_hole, h = 12);
        }

        // 3 Silikon-Klebe-Markierungen / Belueftung auf R = 70 mm (versetzt zu Maxwell)
        for (a = [60, 180, 300]) {
            rotate([0, 0, a])
                translate([68, 0, -1])
                    cylinder(d = 18, h = 12);
        }
    }
}

// ============================================================================
// Modul: 120-deg-Drittel der 203-mm-Spiegelzelle (fuer 220x220 mm Druckbett)
// ============================================================================
module mirror_cell_203_third() {
    // Schneidet ein 120-deg-Segment + Verbindungsflansche fuer M4-Schrauben aus
    intersection() {
        mirror_cell_203();
        rotate([0, 0, -60])
            linear_extrude(height = 30, center = true)
                polygon([[0, 0], [160, 0], [160, 160], [-80, 160]]);
    }
}

// ============================================================================
// Modul: Motor-Traegerplatte (3x NEMA 17 auf R = 72 mm + Aluprofil-Bohrungen)
// ============================================================================
module nema17_plate_core() {
    difference() {
        cylinder(r = 102.0, h = plate_thick, $fn = 6);

        // Kabel- & Gewichts-Oeffnung
        translate([0, 0, -1])
            cylinder(d = 52.0, h = plate_thick + 2);

        // 3x NEMA 17 auf R = mount_radius (72 mm)
        for (a = [0, 120, 240]) {
            rotate([0, 0, a])
                translate([mount_radius, 0, plate_thick / 2])
                    nema17_cutout(plate_thick + 4);
        }

        // 3x Federanker (M4)
        for (a = [60, 180, 300]) {
            rotate([0, 0, a])
                translate([92.0, 0, -1])
                    cylinder(d = m4_hole, h = plate_thick + 2);
        }

        // 4x M6 Montagebohrungen fuer 30x30 Alu-Nutprofil (Kreuz-Raster 60 mm)
        for (sx = [-50, 50], sy = [-50, 50]) {
            translate([sx, sy, -1])
                cylinder(d = m6_hole, h = plate_thick + 2);
        }
    }
}

// ============================================================================
// Modul: Zentralplatte fuer Spiegel #0 (flach auf Alu-Kreuz)
// ============================================================================
module center_plate_203() {
    nema17_plate_core();
}

// ============================================================================
// Modul: Vorgewinkelter 3.99-deg-Adapterkeil fuer Aussen-Spiegel #1..#6
// ============================================================================
module outer_wedge_203() {
    // Sitzt flach auf dem 30x30 Alu-Rahmen (Z=0) und kippt die 3 NEMA-17-Ebene
    // konstruktiv um 3.99 deg nach innen (-X) bei +16.2 mm Piston-Vorversatz!
    difference() {
        union() {
            // Grundsockel mit 30x30-Profil-Auflage
            cylinder(r = 102.0, h = 10.0, $fn = 6);
            // Gekippter Kopf
            translate([0, 0, outer_z_offset])
                rotate([0, -outer_tilt_deg, 0])
                    nema17_plate_core();
        }
        // Ebene Unterseite auf Z=0 schneiden
        translate([-130, -130, -40])
            cube([260, 260, 40]);

        // 4x M6 Durchgangsbohrungen in das 30x30 Aluprofil
        for (sx = [-55, 55], sy = [-55, 55]) {
            translate([sx, sy, -1])
                cylinder(d = m6_hole, h = 50);
        }
    }
}

// ============================================================================
// Modul: M6 Laufmutter mit Kugelkuppe (21x drucken, M6 Messingmutter einpressen)
// ============================================================================
module actuator_nut_m6() {
    difference() {
        union() {
            cylinder(d = 16.0, h = 14.0);
            // Halbkugel (Ø 10 mm) fuer Maxwell-Kinematik
            translate([0, 0, 14.0])
                sphere(d = 10.0);
            // Anti-Rotations-Fluegel
            translate([0, -2.5, 0])
                cube([13.0, 5.0, 11.0]);
        }
        // M6 Durchgangsbohrung
        translate([0, 0, -1])
            cylinder(d = 6.5, h = 15.0);
        // Sechskant-Tasche fuer M6-Messingmutter (SW 10 mm -> 11.55 mm Umkreis + Spiel)
        translate([0, 0, 2.0])
            cylinder(d = 11.8, h = 5.4, $fn = 6);
    }
}

// ============================================================================
// Modul: Vorderer Prime-Focus-Empfaengerring bei F = 1600 mm (fuer 20-mm-Truss)
// ============================================================================
module focus_spider_203() {
    outer_ring_r = 230.0;
    hub_dia      = 68.0; // Blockiert nur 1.6 % der Gesamtflaeche!
    vane_thick   = 3.0;
    ring_h       = 24.0;

    difference() {
        union() {
            difference() {
                cylinder(r = outer_ring_r, h = ring_h);
                translate([0, 0, -1])
                    cylinder(r = outer_ring_r - 16, h = ring_h + 2);
            }
            // 3 Spinnen-Arme (120 deg)
            for (a = [0, 120, 240]) {
                rotate([0, 0, a])
                    translate([hub_dia / 2 - 2, -vane_thick / 2, 0])
                        cube([outer_ring_r - hub_dia / 2 - 12, vane_thick, ring_h]);
            }
            cylinder(d = hub_dia, h = ring_h);
        }

        // Zentraler Durchlass (2" / 50.8 mm oder 1.25"-Adapter)
        translate([0, 0, -1])
            cylinder(d = 51.0, h = ring_h + 2);

        // 6x 20-mm-Carbonrohr-Aufnahmen
        for (k = [0:5]) {
            rotate([0, 0, k * 60 + 30])
                translate([outer_ring_r - 8, 0, -1])
                    cylinder(d = truss_od, h = ring_h + 2);
        }
    }
}

// ============================================================================
// Gesamt-Vorschau (7x 203 mm Spiegel + Alu-Sechseckrahmen + Fokusring)
// ============================================================================
module assembly_preview_203() {
    // 30x30 Alu-Sechseckrahmen (schematisch)
    color("Silver")
        for (k = [0:5]) {
            rotate([0, 0, k * 60])
                translate([310, -15, -30])
                    cube([30, 30, 30]);
        }

    // Mitte (#0)
    color("SlateGray") center_plate_203();
    translate([0, 0, 38]) {
        color("DimGray") mirror_cell_203();
        color("LightSteelBlue", 0.85)
            translate([0, 0, 8]) cylinder(d = mirror_dia, h = mirror_thick);
    }

    // 6 Aussen-Spiegel (#1..#6)
    for (k = [0:5]) {
        rotate([0, 0, k * 60 + 30]) {
            translate([ring_radius, 0, 0]) {
                color("SlateGray") outer_wedge_203();
                translate([0, 0, outer_z_offset])
                    rotate([0, -outer_tilt_deg, 0])
                        translate([0, 0, 38]) {
                            color("DimGray") mirror_cell_203();
                            color("LightSteelBlue", 0.85)
                                translate([0, 0, 8]) cylinder(d = mirror_dia, h = mirror_thick);
                        }
            }
        }
    }

    // Prime-Focus-Empfaenger bei F = 1600 mm
    translate([0, 0, focal_length])
        color("SteelBlue") focus_spider_203();
}

if      (PART == "assembly")              assembly_preview_203();
else if (PART == "center_plate_203")      center_plate_203();
else if (PART == "outer_wedge_203")       outer_wedge_203();
else if (PART == "mirror_cell_203")       mirror_cell_203();
else if (PART == "mirror_cell_203_third") mirror_cell_203_third();
else if (PART == "actuator_nut_m6")       actuator_nut_m6();
else if (PART == "focus_spider_203")      focus_spider_203();
