/**
 * Hex7 DIY-Teleskop — NEMA 17 Controller (Shared STEP/DIR + 2x MCP23017)
 *
 * Geeignet fuer Plan 2 (7x D203F1600 + 21x NEMA 17 + M6) sowie optional
 * Plan 1 (7x D114F900 + 21x NEMA 17 + M5).
 *
 * Hardware-Architektur (spart 40+ GPIOs!):
 * - Alle 21 Treiber (A4988 / DRV8825 / TMC2209) teilen sich EIN gemeinsames
 *   STEP-Signal (GPIO 18) und EIN gemeinsames DIR-Signal (GPIO 19).
 * - Die 21 ENABLE-Pins (active-LOW!) haengen an 2x MCP23017 ueber I2C
 *   (Adressen 0x20 und 0x21 -> 32 GPIOs; Pins 0..15 auf Chip 0, 16..20 auf Chip 1).
 * - Es ist immer hoechstens 1 Motor aktiv -> 12V / 3A Netzteil reicht locker.
 * - M5/M6-Gewinde ist 100 % selbsthemmend -> ENABLE wird nach jeder Bewegung
 *   sofort wieder auf HIGH (stromlos) gesetzt (kein Aufheizen hinter den Spiegeln!).
 *
 * Serielles Protokoll (115200 Baud, identisch zum 28BYJ-48 Controller):
 *   MOVE <mirror 0..6> <motor 0..2> <rel_steps>
 *   PISTON <mirror 0..6> <rel_steps>
 *   TILT <mirror 0..6> <dx_steps> <dy_steps>
 *   POS
 *   ZERO
 */

#include <Arduino.h>
#include <Wire.h>

static constexpr uint8_t PIN_STEP = 18;
static constexpr uint8_t PIN_DIR  = 19;

static constexpr uint8_t NUM_MIRRORS       = 7;
static constexpr uint8_t MOTORS_PER_MIRROR = 3;
static constexpr uint8_t TOTAL_MOTORS      = NUM_MIRRORS * MOTORS_PER_MIRROR; // 21
static constexpr uint8_t MCP_COUNT         = 2;
static constexpr uint8_t MCP_BASE_ADDR     = 0x20; // 0x20 (Motor 0..15), 0x21 (Motor 16..20)

// 1/16 Mikroschritt: 3200 Schritte/U -> ~500 us Pulsabstand = ~0.6 U/s (~0.6 mm/s an M6)
static constexpr uint16_t STEP_HIGH_US      = 10;
static constexpr uint16_t STEP_LOW_US       = 500;
static constexpr uint16_t ENABLE_SETTLE_MS  = 5;
static constexpr int32_t  BACKLASH_STEPS    = 32; // Kleine Reserve fuer Mutternspiel

// MCP23017 Register
static constexpr uint8_t REG_IODIRA = 0x00;
static constexpr uint8_t REG_IODIRB = 0x01;
static constexpr uint8_t REG_OLATA  = 0x14;
static constexpr uint8_t REG_OLATB  = 0x15;

int32_t motorPos[TOTAL_MOTORS] = {0};

void mcpWriteReg(uint8_t chipIdx, uint8_t reg, uint8_t val) {
    Wire.beginTransmission(MCP_BASE_ADDR + chipIdx);
    Wire.write(reg);
    Wire.write(val);
    Wire.endTransmission();
}

void mcpWrite16(uint8_t chipIdx, uint16_t mask) {
    mcpWriteReg(chipIdx, REG_OLATA, mask & 0xFF);
    mcpWriteReg(chipIdx, REG_OLATB, (mask >> 8) & 0xFF);
}

// Alle 21 Treiber deaktivieren (ENABLE ist active-LOW -> alle Bits HIGH = 0xFFFF)
void disableAllDrivers() {
    for (uint8_t c = 0; c < MCP_COUNT; ++c) {
        mcpWrite16(c, 0xFFFF);
    }
}

// Genau einen Treiber aktivieren (ENABLE = LOW)
void enableSingleDriver(uint8_t motorIdx) {
    disableAllDrivers();
    if (motorIdx >= TOTAL_MOTORS) return;
    uint8_t chip = motorIdx / 16;
    uint8_t bit  = motorIdx % 16;
    uint16_t mask = (uint16_t)(~(1u << bit));
    mcpWrite16(chip, mask);
    delay(ENABLE_SETTLE_MS);
}

void stepMotorRaw(uint8_t motorIdx, int32_t steps) {
    if (steps == 0 || motorIdx >= TOTAL_MOTORS) return;
    int8_t dir = (steps > 0) ? 1 : -1;
    int32_t count = abs(steps);

    digitalWrite(PIN_DIR, (dir > 0) ? HIGH : LOW);
    enableSingleDriver(motorIdx);

    for (int32_t i = 0; i < count; ++i) {
        digitalWrite(PIN_STEP, HIGH);
        delayMicroseconds(STEP_HIGH_US);
        digitalWrite(PIN_STEP, LOW);
        delayMicroseconds(STEP_LOW_US);
        motorPos[motorIdx] += dir;
    }

    delay(ENABLE_SETTLE_MS);
    disableAllDrivers(); // M5/M6-Spindel haelt selbsthemmend stromlos
}

// Zielposition immer aus derselben Richtung (ziehend) anfahren
void moveMotorBacklashFree(uint8_t motorIdx, int32_t relSteps) {
    if (relSteps == 0) return;
    if (relSteps < 0) {
        stepMotorRaw(motorIdx, relSteps - BACKLASH_STEPS);
        stepMotorRaw(motorIdx, BACKLASH_STEPS);
    } else {
        stepMotorRaw(motorIdx, relSteps);
    }
}

void tiltMirror(uint8_t mirrorIdx, int32_t dxSteps, int32_t dySteps) {
    if (mirrorIdx >= NUM_MIRRORS) return;
    uint8_t base = mirrorIdx * MOTORS_PER_MIRROR;
    int32_t s0 = dxSteps;
    int32_t s1 = (int32_t)lround(-0.5 * dxSteps + 0.8660254 * dySteps);
    int32_t s2 = (int32_t)lround(-0.5 * dxSteps - 0.8660254 * dySteps);

    moveMotorBacklashFree(base + 0, s0);
    moveMotorBacklashFree(base + 1, s1);
    moveMotorBacklashFree(base + 2, s2);
}

void pistonMirror(uint8_t mirrorIdx, int32_t dzSteps) {
    if (mirrorIdx >= NUM_MIRRORS) return;
    uint8_t base = mirrorIdx * MOTORS_PER_MIRROR;
    for (uint8_t k = 0; k < MOTORS_PER_MIRROR; ++k) {
        moveMotorBacklashFree(base + k, dzSteps);
    }
}

void setup() {
    Serial.begin(115200);
    pinMode(PIN_STEP, OUTPUT);
    pinMode(PIN_DIR, OUTPUT);
    digitalWrite(PIN_STEP, LOW);
    digitalWrite(PIN_DIR, LOW);

    Wire.begin();
    Wire.setClock(400000);

    // Vor Richtungsumschaltung alle Ausgaenge HIGH setzen (kein kurzes Aufzucken!)
    disableAllDrivers();
    for (uint8_t c = 0; c < MCP_COUNT; ++c) {
        mcpWriteReg(c, REG_IODIRA, 0x00);
        mcpWriteReg(c, REG_IODIRB, 0x00);
    }
    disableAllDrivers();
    Serial.println("READY HEX7_NEMA17_CONTROLLER");
}

void handleCommand(String line) {
    line.trim();
    if (line.length() == 0) return;

    if (line.startsWith("MOVE ")) {
        int m, k;
        long steps;
        if (sscanf(line.c_str(), "MOVE %d %d %ld", &m, &k, &steps) == 3 &&
            m >= 0 && m < NUM_MIRRORS && k >= 0 && k < MOTORS_PER_MIRROR) {
            moveMotorBacklashFree(m * MOTORS_PER_MIRROR + k, steps);
            Serial.println("OK");
            return;
        }
    } else if (line.startsWith("PISTON ")) {
        int m;
        long dz;
        if (sscanf(line.c_str(), "PISTON %d %ld", &m, &dz) == 2 &&
            m >= 0 && m < NUM_MIRRORS) {
            pistonMirror(m, dz);
            Serial.println("OK");
            return;
        }
    } else if (line.startsWith("TILT ")) {
        int m;
        long dx, dy;
        if (sscanf(line.c_str(), "TILT %d %ld %ld", &m, &dx, &dy) == 3 &&
            m >= 0 && m < NUM_MIRRORS) {
            tiltMirror(m, dx, dy);
            Serial.println("OK");
            return;
        }
    } else if (line == "POS") {
        for (uint8_t m = 0; m < NUM_MIRRORS; ++m) {
            Serial.printf("M%u: %ld, %ld, %ld\n",
                          m,
                          (long)motorPos[m * 3 + 0],
                          (long)motorPos[m * 3 + 1],
                          (long)motorPos[m * 3 + 2]);
        }
        return;
    } else if (line == "ZERO") {
        for (uint8_t i = 0; i < TOTAL_MOTORS; ++i) motorPos[i] = 0;
        Serial.println("OK ZEROED");
        return;
    }
    Serial.println("ERR UNKNOWN_CMD");
}

void loop() {
    if (Serial.available()) {
        String cmd = Serial.readStringUntil('\n');
        handleCommand(cmd);
    }
}
