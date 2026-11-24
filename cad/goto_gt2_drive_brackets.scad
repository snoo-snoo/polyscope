// ============================================================================
// GoTo Alt-Az Antriebsbloecke (OnStepX) — fuer Plan 1 (D114) & Plan 2 (D203)
// ============================================================================
// Benutzung:
//   PART = "plan1_gt2_two_stage"  -> 2-Stufen-GT2 Halter (NEMA 17 + 608ZZ Welle)
//   PART = "plan2_pg5_drive"      -> Planetengetriebe-Halter (NEMA 17 PG5 + 2x 608ZZ Umlenkrollen)
// ============================================================================

PART = "plan1_gt2_two_stage"; // "plan1_gt2_two_stage" | "plan2_pg5_drive"

nema_bolt    = 31.0;
nema_pilot   = 22.6;
pg5_pilot    = 28.4;  // Typischer Bund-Durchmesser eines NEMA-17-PG5-Getriebes
bearing_608  = 22.2;  // 608ZZ Kugellager Aussendurchmesser + Spiel
m3_hole      = 3.4;
m5_hole      = 5.4;
m8_hole      = 8.4;
$fn          = 64;

// ============================================================================
// Plan 1: 2-Stufen-GT2-Antriebsblock (16Z -> 60Z auf 608ZZ Welle -> 16Z auf Ø280mm Rad)
// Gesamtuntersetzung 103.1:1 mit normalem 5-EUR-NEMA-17!
// ============================================================================
module plan1_gt2_two_stage() {
    plate_w = 116;
    plate_h = 62;
    thick   = 10;
    shaft_dist = 46.0; // Achsabstand Motor <-> Zwischenwelle (fuer 200 mm GT2 Riemen)

    difference() {
        union() {
            // Haupt-Grundplatte
            cube([plate_w, plate_h, thick]);
            // Rechtwinkliger Montageflansch fuer die Rockerbox (mit Langloechern zum Spannen)
            cube([plate_w, 10, 38]);
        }

        // NEMA 17 links (mit +/- 3 mm Langloechern fuer Riemenspannung Stufe 1)
        translate([28, plate_h / 2 + 4, -1]) {
            hull() {
                translate([-3, 0, 0]) cylinder(d = nema_pilot, h = thick + 2);
                translate([ 3, 0, 0]) cylinder(d = nema_pilot, h = thick + 2);
            }
            for (sx = [-1, 1], sy = [-1, 1]) {
                hull() {
                    translate([sx * nema_bolt / 2 - 3, sy * nema_bolt / 2, 0]) cylinder(d = m3_hole, h = thick + 2);
                    translate([sx * nema_bolt / 2 + 3, sy * nema_bolt / 2, 0]) cylinder(d = m3_hole, h = thick + 2);
                }
            }
        }

        // Zwischenwelle rechts (2x 608ZZ Lager fuer 60Z + 16Z Riemenscheibe auf M8-Welle)
        translate([28 + shaft_dist, plate_h / 2 + 4, 2])
            cylinder(d = bearing_608, h = thick);
        translate([28 + shaft_dist, plate_h / 2 + 4, -1])
            cylinder(d = 12.0, h = thick + 2); // Freigang fuer Innenring

        // 2x Umlenkrollen-Bohrungen (M8) neben dem Ausgangsritzel fuer hohe Riemenumschlingung
        translate([28 + shaft_dist + 26, plate_h / 2 - 12, -1]) cylinder(d = m8_hole, h = thick + 2);
        translate([28 + shaft_dist + 26, plate_h / 2 + 20, -1]) cylinder(d = m8_hole, h = thick + 2);

        // 3x Langloecher (M5) im Montageflansch zum Andruecken an das Ø 280 mm Rad
        for (x = [20, 58, 96]) {
            hull() {
                translate([x, -1, 18]) rotate([-90, 0, 0]) cylinder(d = m5_hole, h = 14);
                translate([x, -1, 30]) rotate([-90, 0, 0]) cylinder(d = m5_hole, h = 14);
            }
        }
    }
}

// ============================================================================
// Plan 2: NEMA 17 PG5 (5.18:1 Planetengetriebe) + 2x Andruck-/Umlenkrollen (10 mm GT2)
// Gesamtuntersetzung 203.4:1 auf Ø 500 mm Hoehenrad / Azimut-Scheibe!
// ============================================================================
module plan2_pg5_drive() {
    plate_w = 104;
    plate_h = 74;
    thick   = 12;

    difference() {
        union() {
            cube([plate_w, plate_h, thick]);
            // Stabiler 12 mm Montageflansch fuer 18 mm Multiplex-Rockerbox
            cube([plate_w, 12, 46]);
            // Zwei seitliche Versteifungsrippen
            for (x = [0, plate_w - 8]) {
                translate([x, 12, thick])
                    linear_extrude(height = 34)
                        polygon([[0, 0], [8, 0], [8, 36], [0, 36]]);
            }
        }

        // NEMA 17 PG5 Zentrum + 4x M3 (31x31 mm)
        translate([plate_w / 2, 44, -1]) {
            cylinder(d = pg5_pilot, h = thick + 2);
            for (sx = [-1, 1], sy = [-1, 1]) {
                translate([sx * nema_bolt / 2, sy * nema_bolt / 2, 0])
                    cylinder(d = m3_hole, h = thick + 2);
            }
        }

        // 2x M8 Bohrungen fuer 608ZZ Umlenkrollen links/rechts (10 mm GT2 Riemenfuehrung)
        translate([plate_w / 2 - 30, 56, -1]) cylinder(d = m8_hole, h = thick + 2);
        translate([plate_w / 2 + 30, 56, -1]) cylinder(d = m8_hole, h = thick + 2);

        // 4x Langloecher (M6) zum exakten Spannen gegen das Ø 500 mm Rad
        for (x = [20, 42, 62, 84]) {
            hull() {
                translate([x, -1, 20]) rotate([-90, 0, 0]) cylinder(d = 6.5, h = 16);
                translate([x, -1, 36]) rotate([-90, 0, 0]) cylinder(d = 6.5, h = 16);
            }
        }
    }
}

if (PART == "plan1_gt2_two_stage") plan1_gt2_two_stage();
else if (PART == "plan2_pg5_drive") plan2_pg5_drive();
