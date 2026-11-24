// ============================================================================
// OnStepX Config.h Preset — Plan 1: Hex7-114 (7x D114F900, Alt-Az GoTo)
// Board: FYSETC E4 (ESP32 + 4x TMC2209 UART)
// Antrieb: 2-Stufen-GT2 (16Z -> 60Z, 16Z -> Ø 280 mm Rad = 103.09:1)
// ============================================================================
// Hinweis: Diese relevanten Kernparameter in die offizielle OnStepX Config.h
// uebernehmen (https://github.com/hjd1964/OnStepX).

#define PINMAP                        FYSETC_E4

// Montierungstyp: Alt-Az (motorisierte Dobson-Gabel)
#define MOUNT_TYPE                    ALTAZM

// --- Achse 1: Azimut (AZ) — FYSETC E4 Stecker X ---
// 200 Steps * 32 Microsteps * 103.0897 / 360 = 1832.71 Steps/Grad
#define AXIS1_DRIVER_MODEL            TMC2209
#define AXIS1_STEPS_PER_DEGREE        1832.71
#define AXIS1_DRIVER_MICROSTEPS       32
#define AXIS1_DRIVER_MICROSTEPS_GOTO  8
#define AXIS1_DRIVER_IHOLD            300      // mA Haltestrom
#define AXIS1_DRIVER_IRUN             650      // mA Nachfuehrstrom
#define AXIS1_DRIVER_IGOTO            900      // mA GoTo-Schwenkstrom
#define AXIS1_REVERSE                 OFF
#define AXIS1_LIMIT_MIN               -180     // Kabelschutz +-180 deg
#define AXIS1_LIMIT_MAX               180

// --- Achse 2: Hoehe (ALT) — FYSETC E4 Stecker Y ---
#define AXIS2_DRIVER_MODEL            TMC2209
#define AXIS2_STEPS_PER_DEGREE        1832.71
#define AXIS2_DRIVER_MICROSTEPS       32
#define AXIS2_DRIVER_MICROSTEPS_GOTO  8
#define AXIS2_DRIVER_IHOLD            350
#define AXIS2_DRIVER_IRUN             700
#define AXIS2_DRIVER_IGOTO            950
#define AXIS2_REVERSE                 OFF
#define AXIS2_LIMIT_MIN               5        // Nicht unter Horizont fahren
#define AXIS2_LIMIT_MAX               87       // Zenit-Schutz (Dobson-Loch)

// --- GoTo-Geschwindigkeit & Nachfuehrung ---
#define SLEW_RATE_BASE_DESIRED        5.0      // deg/s (komfortabel & leise)
#define SLEW_ACCELERATION_DIST        4.0      // deg Rampe
#define TRACK_AUTOSTART               ON

// --- Optional: Bildfeld-Derotator auf Achse 3 (Stecker Z) ---
// #define AXIS3_DRIVER_MODEL         TMC2209
// #define ROTATOR_MOUNT              DEROTATOR

// --- WLAN (Smart Web Server / SkySafari / Stellarium) ---
#define SERIAL_B_BAUD_DEFAULT         115200
#define WIFI_ACCESS_POINT             ON
