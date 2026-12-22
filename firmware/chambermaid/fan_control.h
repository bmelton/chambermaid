// Fan decisions for Chambermaid, kept free of Arduino code so they can be tested on a computer.
#pragma once

struct FanSettings {
  float startC = 38.0f;    // fan starts at or above this
  float stopC = 35.0f;     // fan stops at or below this
  float fullC = 45.0f;     // fan reaches full speed here
  int minPercent = 35;     // slowest speed used while running
};

class FanControl {
 public:
  explicit FanControl(FanSettings settings = {}) : s(settings) {}

  // Returns the fan speed in percent. A failed reading runs the fan at full speed,
  // because cooling is the safe choice while PLA is printing.
  int update(bool readingOk, float chamberC) {
    if (!readingOk) return 100;  // keeps `running` as it was for when the probe returns
    if (chamberC >= s.startC) running = true;
    else if (chamberC <= s.stopC) running = false;
    if (!running) return 0;
    if (chamberC >= s.fullC) return 100;
    if (chamberC <= s.startC) return s.minPercent;
    float part = (chamberC - s.startC) / (s.fullC - s.startC);
    return s.minPercent + static_cast<int>(part * (100 - s.minPercent) + 0.5f);
  }

 private:
  FanSettings s;
  bool running = false;
};
