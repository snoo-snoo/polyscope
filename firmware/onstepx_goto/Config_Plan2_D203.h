// ============================================================================
// OnStepX Config.h Preset — Plan 2: Hex7-203 (7x D203F1600, Alt-Az GoTo)
// Board: FYSETC E4 (ESP32 + 4x TMC2209 UART) — 24V Versorgung empfohlen
// Antrieb: NEMA 17 PG5 (5.18:1) + GT2 10 mm (20Z -> Ø 500 mm Rad = 203.42:1)
// ============================================================================
// Hinweis: Diese relevanten Kernparameter in die offizielle OnStepX Config.h
// uebernehmen (https://github.com/hjd1964/OnStepX).

#define PINMAP                        FYSETC_E4

// Montierungstyp: Alt-Az (Schwerlast-Dobson-Gabel fuer ~25 kg)
#define MOUNT_TYPE                    ALTAZM

// --- Achse 1: Azimut (AZ) — FYSETC E4 Stecker X ---
// 200 Steps * 32 Microsteps * 203.418 / 360 = 3616.32 Steps/Grad (1.00"/Step)
#define AXIS1_DRIVER_MODEL            TMC2209
#define AXIS1_STEPS_PER_DEGREE        3616.32
#define AXIS1_DRIVER_MICROSTEPS       32
#define AXIS1_DRIVER_MICROSTEPS_GOTO  8
#define AXIS1_DRIVER_IHOLD            450      // mA Haltestrom
#define AXIS1_DRIVER_IRUN             850      // mA Nachfuehrstrom
#define AXIS1_DRIVER_IGOTO            1150     // mA GoTo-Schwenkstrom (bei 24V)
#define AXIS1_REVERSE                 OFF
#define AXIS1_LIMIT_MIN               -180     // Kabelschutz +-180 deg
#define AXIS1_LIMIT_MAX               180

// --- Achse 2: Hoehe (ALT) — FYSETC E4 Stecker Y ---
#define AXIS2_DRIVER_MODEL            TMC2209
#define AXIS2_STEPS_PER_DEGREE        3616.32
#define AXIS2_DRIVER_MICROSTEPS       32
#define AXIS2_DRIVER_MICROSTEPS_GOTO  8
#define AXIS2_DRIVER_IHOLD            500
#define AXIS2_DRIVER_IRUN             900
#define AXIS2_DRIVER_IGOTO            1200
#define AXIS2_REVERSE                 OFF
#define AXIS2_LIMIT_MIN               5
#define AXIS2_LIMIT_MAX               87

// --- GoTo-Geschwindigkeit & sanfte Rampen fuer 25 kg Traegheit ---
#define SLEW_RATE_BASE_DESIRED        3.5      // deg/s (schonend fuer 25 kg)
#define SLEW_ACCELERATION_DIST        6.0      // deg sanfte Beschleunigung
#define TRACK_AUTOSTART               ON

// --- Optional: Kamera-Bildfeld-Derotator auf Achse 3 (Stecker Z) ---
// #define AXIS3_DRIVER_MODEL         TMC2209
// #define ROTATOR_MOUNT              DEROTATOR

// --- WLAN (Smart Web Server / SkySafari / Stellarium) ---
#define SERIAL_B_BAUD_DEFAULT         115200
#define WIFI_ACCESS_POINT             ON
