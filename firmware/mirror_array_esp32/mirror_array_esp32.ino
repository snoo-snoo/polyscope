/**
 * Hex7 DIY-Teleskop — Aktuator-Controller (ESP32 / Olimex ESP32-POE-ISO + 6x MCP23017 + 21x 28BYJ-48)
 *
 * Steuert 7 Spiegel mit jeweils 3 Schrittmotoren (21 Motoren = 84 Spulen-Kanaele)
 * ueber I2C (6x MCP23017 an Adressen 0x20..0x25 -> 96 GPIOs).
 *
 * Hardware-Hinweis Olimex ESP32-POE-ISO (USE_OLIMEX_ESP32_POE_ISO = 1):
 * - GPIO21/GPIO22 sind beim ESP32-POE-ISO vom Ethernet-PHY (LAN8710A) belegt!
 * - I2C liegt daher auf GPIO13 (SDA) und GPIO32 (SCL) — sicher fuer WROOM & WROVER!
 *   (Alternativ GPIO16 als SCL nur bei WROOM-Boards ohne PSRAM.)
 * - WICHTIG STROMVERSORGUNG: Der galvanisch isolierte 5V-Wandler des ESP32-POE-ISO
 *   liefert max. 200 mA (1 W). Versorge die 6x MCP23017 ueber 3,3V vom Board, aber
 *   speise die 21x ULN2003 / 28BYJ-48 IMMER ueber einen externen 5V/3A-Buck-Converter
 *   (am gemeinsamen 12V-GoTo-Netzteil, gemeinsame Masse GND)!
 *
 * Sicherheits- & Praezisionsfunktionen:
 * - Sequenzielles Fahren (max. 1 Motor gleichzeitig aktiv -> 5V / 3A Buck genuegt)
 * - Automatisches Abschalten der Spulen nach jeder Fahrt (Selbsthemmung durch M3-Gewinde,
 *   kein Waermeeintrag / kein Tube-Seeing)
 * - Software-Backlash-Kompensation (Zielposition wird immer ziehend angefahren)
 *
 * Protokoll (USB-Serial 115200 Baud UND optional Ethernet TCP Port 7070):
 *   MOVE <mirror 0..6> <motor 0..2> <rel_steps>
 *   PISTON <mirror 0..6> <rel_steps>
 *   TILT <mirror 0..6> <dx_steps> <dy_steps>
 *   POS
 *   ZERO
 */

#include <Arduino.h>
#include <Wire.h>

// 1 = Olimex ESP32-POE-ISO (I2C auf GPIO13/32 + Ethernet TCP Server auf Port 7070)
// 0 = Standard ESP32 DevKit (I2C auf GPIO21/22, nur USB-Serial)
#define USE_OLIMEX_ESP32_POE_ISO 1

#if USE_OLIMEX_ESP32_POE_ISO
  #define ETH_CLK_MODE ETH_CLOCK_GPIO17_OUT
  #define ETH_PHY_POWER 12
  #include <ETH.h>
  static constexpr int I2C_SDA_PIN = 13;
  static constexpr int I2C_SCL_PIN = 32; // Sicher fuer WROOM & WROVER (UEXT GPIO16 auf WROVER = PSRAM)
  static constexpr uint16_t TCP_PORT = 7070;
  WiFiServer tcpServer(TCP_PORT);
  WiFiClient tcpClient;
  static bool ethConnected = false;

  void onEthEvent(WiFiEvent_t event) {
      switch (event) {
          case ARDUINO_EVENT_ETH_GOT_IP:
              ethConnected = true;
              Serial.print("ETH IP: ");
              Serial.println(ETH.localIP());
              tcpServer.begin();
              break;
          case ARDUINO_EVENT_ETH_DISCONNECTED:
          case ARDUINO_EVENT_ETH_STOP:
              ethConnected = false;
              break;
          default:
              break;
      }
  }
#else
  static constexpr int I2C_SDA_PIN = 21;
  static constexpr int I2C_SCL_PIN = 22;
#endif

static constexpr uint8_t NUM_MIRRORS = 7;
static constexpr uint8_t MOTORS_PER_MIRROR = 3;
static constexpr uint8_t TOTAL_MOTORS = NUM_MIRRORS * MOTORS_PER_MIRROR; // 21
static constexpr uint8_t MCP_COUNT = 6;
static constexpr uint8_t MCP_BASE_ADDR = 0x20; // 0x20 .. 0x25

static constexpr int32_t BACKLASH_STEPS = 48;  // ~4 Grad Spiel im 28BYJ-48 Getriebe
static constexpr uint16_t STEP_DELAY_US = 1400; // Halbschritt-Verzoegerung (~700 Hz)

// 8-Schritt Halbschritt-Sequenz fuer 28BYJ-48 (4096 Schritte / Umdrehung)
static const uint8_t HALF_STEP_SEQ[8] = {
    0b0001, 0b0011, 0b0010, 0b0110,
    0b0100, 0b1100, 0b1000, 0b1001
};

// MCP23017 Register (IOCON.BANK = 0 Standard)
static constexpr uint8_t REG_IODIRA = 0x00;
static constexpr uint8_t REG_IODIRB = 0x01;
static constexpr uint8_t REG_OLATA  = 0x14;
static constexpr uint8_t REG_OLATB  = 0x15;

int32_t motorPos[TOTAL_MOTORS] = {0};
uint8_t motorPhase[TOTAL_MOTORS] = {0};
uint16_t mcpState[MCP_COUNT] = {0};

void mcpWriteReg(uint8_t chipIdx, uint8_t reg, uint8_t val) {
    Wire.beginTransmission(MCP_BASE_ADDR + chipIdx);
    Wire.write(reg);
    Wire.write(val);
    Wire.endTransmission();
}

void mcpFlush(uint8_t chipIdx) {
    mcpWriteReg(chipIdx, REG_OLATA, mcpState[chipIdx] & 0xFF);
    mcpWriteReg(chipIdx, REG_OLATB, (mcpState[chipIdx] >> 8) & 0xFF);
}

// Jeder MCP23017 (16 Pins) steuert genau 4 Motoren (4x 4 Pins).
// Motor m (0..20) liegt auf Chip (m / 4), Nibble (m % 4).
void setMotorNibble(uint8_t motorIdx, uint8_t nibble4) {
    uint8_t chip = motorIdx / 4;
    uint8_t shift = (motorIdx % 4) * 4;
    mcpState[chip] = (mcpState[chip] & ~(0x000Fu << shift)) | ((uint16_t)(nibble4 & 0x0F) << shift);
    mcpFlush(chip);
}

void releaseAllMotors() {
    for (uint8_t c = 0; c < MCP_COUNT; ++c) {
        mcpState[c] = 0;
        mcpFlush(c);
    }
}

void stepMotorRaw(uint8_t motorIdx, int32_t steps) {
    if (steps == 0 || motorIdx >= TOTAL_MOTORS) return;
    int8_t dir = (steps > 0) ? 1 : -1;
    int32_t count = abs(steps);

    for (int32_t i = 0; i < count; ++i) {
        motorPhase[motorIdx] = (motorPhase[motorIdx] + dir + 8) & 0x07;
        setMotorNibble(motorIdx, HALF_STEP_SEQ[motorPhase[motorIdx]]);
        motorPos[motorIdx] += dir;
        delayMicroseconds(STEP_DELAY_US);
    }
    // Spulen sofort abschalten (M3-Spindel ist selbsthemmend)
    setMotorNibble(motorIdx, 0x00);
}

// Zielposition immer aus positiver (ziehender) Richtung anfahren gegen Getriebespiel
void moveMotorBacklashFree(uint8_t motorIdx, int32_t relSteps) {
    if (relSteps == 0) return;
    if (relSteps < 0) {
        stepMotorRaw(motorIdx, relSteps - BACKLASH_STEPS);
        stepMotorRaw(motorIdx, BACKLASH_STEPS);
    } else {
        stepMotorRaw(motorIdx, relSteps);
    }
}

// Reiner Kipp-Befehl (Tip/Tilt) ohne Aenderung des mittleren Pistons:
// Aktuatoren liegen bei 0 deg, 120 deg, 240 deg.
void tiltMirror(uint8_t mirrorIdx, int32_t dxSteps, int32_t dySteps) {
    if (mirrorIdx >= NUM_MIRRORS) return;
    uint8_t base = mirrorIdx * MOTORS_PER_MIRROR;
    // Projektion auf 0 deg, 120 deg, 240 deg
    int32_t s0 = dxSteps;
    int32_t s1 = (int32_t)lround(-0.5 * dxSteps + 0.8660254 * dySteps);
    int32_t s2 = (int32_t)lround(-0.5 * dxSteps - 0.8660254 * dySteps);

    moveMotorBacklashFree(base + 0, s0);
    moveMotorBacklashFree(base + 1, s1);
    moveMotorBacklashFree(base + 2, s2);
}

// Reiner Fokus-Hub (Piston): alle 3 Motoren synchron bewegen
void pistonMirror(uint8_t mirrorIdx, int32_t dzSteps) {
    if (mirrorIdx >= NUM_MIRRORS) return;
    uint8_t base = mirrorIdx * MOTORS_PER_MIRROR;
    for (uint8_t k = 0; k < MOTORS_PER_MIRROR; ++k) {
        moveMotorBacklashFree(base + k, dzSteps);
    }
}

void setup() {
    Serial.begin(115200);
    Wire.begin(I2C_SDA_PIN, I2C_SCL_PIN);
    Wire.setClock(400000); // 400 kHz Fast-Mode I2C

    for (uint8_t c = 0; c < MCP_COUNT; ++c) {
        mcpWriteReg(c, REG_IODIRA, 0x00); // Port A als Ausgang
        mcpWriteReg(c, REG_IODIRB, 0x00); // Port B als Ausgang
    }
    releaseAllMotors();

#if USE_OLIMEX_ESP32_POE_ISO
    WiFi.onEvent(onEthEvent);
    ETH.begin();
    Serial.printf("READY HEX7_CONTROLLER (ESP32-POE-ISO, I2C SDA=%d SCL=%d, TCP:%u)\n",
                  I2C_SDA_PIN, I2C_SCL_PIN, TCP_PORT);
#else
    Serial.println("READY HEX7_CONTROLLER");
#endif
}

void handleCommand(String line, Stream &io) {
    line.trim();
    if (line.length() == 0) return;

    if (line.startsWith("MOVE ")) {
        int m, k;
        long steps;
        if (sscanf(line.c_str(), "MOVE %d %d %ld", &m, &k, &steps) == 3 &&
            m >= 0 && m < NUM_MIRRORS && k >= 0 && k < MOTORS_PER_MIRROR) {
            moveMotorBacklashFree(m * MOTORS_PER_MIRROR + k, steps);
            io.println("OK");
            return;
        }
    } else if (line.startsWith("PISTON ")) {
        int m;
        long dz;
        if (sscanf(line.c_str(), "PISTON %d %ld", &m, &dz) == 2 &&
            m >= 0 && m < NUM_MIRRORS) {
            pistonMirror(m, dz);
            io.println("OK");
            return;
        }
    } else if (line.startsWith("TILT ")) {
        int m;
        long dx, dy;
        if (sscanf(line.c_str(), "TILT %d %ld %ld", &m, &dx, &dy) == 3 &&
            m >= 0 && m < NUM_MIRRORS) {
            tiltMirror(m, dx, dy);
            io.println("OK");
            return;
        }
    } else if (line == "POS") {
        for (uint8_t m = 0; m < NUM_MIRRORS; ++m) {
            io.printf("M%u: %ld, %ld, %ld\n",
                      m,
                      (long)motorPos[m * 3 + 0],
                      (long)motorPos[m * 3 + 1],
                      (long)motorPos[m * 3 + 2]);
        }
        return;
    } else if (line == "ZERO") {
        for (uint8_t i = 0; i < TOTAL_MOTORS; ++i) motorPos[i] = 0;
        io.println("OK ZEROED");
        return;
    }
    io.println("ERR UNKNOWN_CMD");
}

void loop() {
    if (Serial.available()) {
        String cmd = Serial.readStringUntil('\n');
        handleCommand(cmd, Serial);
    }
#if USE_OLIMEX_ESP32_POE_ISO
    if (ethConnected) {
        if (!tcpClient || !tcpClient.connected()) {
            tcpClient = tcpServer.available();
        }
        if (tcpClient && tcpClient.connected() && tcpClient.available()) {
            String cmd = tcpClient.readStringUntil('\n');
            handleCommand(cmd, tcpClient);
        }
    }
#endif
}
