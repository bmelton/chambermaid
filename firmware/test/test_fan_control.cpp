// Run on a computer: g++ -std=c++17 test_fan_control.cpp -o t && ./t
#include <cstdio>
#include "../chambermaid/fan_control.h"
int failed = 0;
void expect(const char* what, int got, int want) {
  std::printf("%s  %s: %d\n", got == want ? "ok  " : "FAIL", what, got);
  if (got != want) failed++;
}
int main() {
  FanControl f;
  expect("cold start is off", f.update(true, 22), 0);
  expect("just below start stays off", f.update(true, 37.9f), 0);
  expect("start temperature runs slowly", f.update(true, 38), 35);
  expect("halfway to full", f.update(true, 41.5f), 68);
  expect("full at 45", f.update(true, 45), 100);
  expect("full above 45", f.update(true, 60), 100);
  expect("cooling keeps running above stop", f.update(true, 36), 35);
  expect("stops at 35", f.update(true, 35), 0);
  expect("does not restart between", f.update(true, 37), 0);
  expect("lost probe runs full", f.update(false, -127), 100);
  expect("probe back while cool stops", f.update(true, 30), 0);
  f.update(true, 40);
  f.update(false, -127);
  expect("probe back while warm keeps running", f.update(true, 36.5f), 35);
  return failed;
}
