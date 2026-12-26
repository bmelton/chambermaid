// Chambermaid v1: vents a printer chamber while PLA is printing.
//
// Powered means "keep the chamber cool". For ABS or ASA, unplug it.
// Boards:    Hosyond ESP32-S3 N16R8 ("ESP32S3 Dev Module" in the esp32 board package)
//            Seeed Studio XIAO ESP32C3 ("XIAO_ESP32C3")
// Libraries: OneWire, DallasTemperature

#include <DallasTemperature.h>
#include <OneWire.h>
#include <esp_task_wdt.h>

#include "fan_control.h"

// Change these to tune when the fan runs, in degrees C.
const FanSettings SETTINGS = {
    38.0f,  // start
    35.0f,  // stop
    45.0f,  // full speed
    35,     // slowest speed, percent
};

// PIN_FAN_PWM:  to the fan's PWM wire, through 1 kOhm
// PIN_PROBE:    DS18B20 data, with 4.7 kOhm to 3V3
// PIN_FAN_TACH: the fan's speed wire
// To add a board, add its three pins here. Avoid pins used at start-up, for USB or for memory.
#if defined(ARDUINO_XIAO_ESP32C3)
const int PIN_FAN_PWM = D1;
const int PIN_PROBE = D2;
const int PIN_FAN_TACH = D3;
#elif defined(ARDUINO_ESP32S3_DEV)
// Pins 4, 5 and 6 are next to each other, beside RST. Pins 35 to 37 belong to this board's memory.
const int PIN_FAN_PWM = 4;
const int PIN_PROBE = 5;
const int PIN_FAN_TACH = 6;
#else
#error "Add this board's three pins above."
#endif

const int PWM_HZ = 25000;  // Noctua's target frequency
const int PWM_BITS = 8;
const unsigned long LOOP_MS = 2000;
const unsigned long KICK_MS = 1000;  // full speed for a moment, so the fan starts reliably
const int STALL_LOOPS = 5;           // 10 s without movement counts as a stall

OneWire bus(PIN_PROBE);
DallasTemperature probes(&bus);
FanControl control(SETTINGS);
volatile unsigned long tachPulses = 0;
int speedNow = 0;
int stalledLoops = 0;
unsigned long lastTachMs = 0;

void IRAM_ATTR onTach() { tachPulses = tachPulses + 1; }

void writeFan(int percent) { ledcWrite(PIN_FAN_PWM, percent * ((1 << PWM_BITS) - 1) / 100); }

void setFan(int percent) {
  if (speedNow == 0 && percent > 0) {
    writeFan(100);
    delay(KICK_MS);
  }
  writeFan(percent);
  speedNow = percent;
}

int readRpm() {
  noInterrupts();
  unsigned long pulses = tachPulses;
  tachPulses = 0;
  interrupts();
  unsigned long now = millis();
  unsigned long elapsed = now - lastTachMs;
  lastTachMs = now;
  return elapsed ? pulses * 30000UL / elapsed : 0;  // two pulses per turn
}

void setup() {
  ledcAttach(PIN_FAN_PWM, PWM_HZ, PWM_BITS);
  writeFan(0);
  pinMode(PIN_FAN_TACH, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(PIN_FAN_TACH), onTach, FALLING);

  Serial.begin(115200);
  probes.begin();
  probes.setResolution(12);

  // Restart the board if the program ever hangs.
  esp_task_wdt_config_t watchdog = {};
  watchdog.timeout_ms = 15000;
  watchdog.trigger_panic = true;
  if (esp_task_wdt_reconfigure(&watchdog) != ESP_OK) esp_task_wdt_init(&watchdog);
  esp_task_wdt_add(NULL);
  lastTachMs = millis();
}

void loop() {
  esp_task_wdt_reset();

  probes.requestTemperatures();
  float chamberC = probes.getTempCByIndex(0);
  bool ok = chamberC > -40.0f && chamberC < 120.0f;  // a missing probe reads -127

  int rpm = readRpm();
  stalledLoops = (speedNow > 0 && rpm == 0) ? stalledLoops + 1 : 0;

  setFan(control.update(ok, chamberC));
  if (stalledLoops >= STALL_LOOPS) {
    Serial.println("FAN NOT TURNING: check its plug and that nothing blocks it");
    writeFan(100);
  }

  if (ok) Serial.printf("chamber %.1f C, fan %d %%, %d rpm\n", chamberC, speedNow, rpm);
  else Serial.printf("PROBE NOT FOUND, fan %d %%, %d rpm\n", speedNow, rpm);

  delay(LOOP_MS);
}
