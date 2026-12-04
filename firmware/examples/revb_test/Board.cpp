#include "Board.h"
#include <Servo.h>
#include "Config.h"      // Servo-Grenzen der Flug-Firmware (SERVO_*)

namespace board {

BusRevB    bus;
static ImuAuto imu_auto(bus);
ImuDriver& imu = imu_auto;
BMP390     baro(bus, rb::Cs::BARO);
BMP390     baro2(bus, rb::Cs::BARO2);
INA239     ina(bus, rb::INA_SHUNT_OHM, rb::INA_MAX_CURRENT_A);
LIS3MDL    mag(rb::I2C_ADDR_LIS3MDL);
SHT40      sht(rb::I2C_ADDR_SHT40);
ADXL375    adxl(rb::I2C_ADDR_ADXL375);
CRGB       leds[rb::LED_COUNT_ONBOARD];
cal::CalData calib;
cal::Check   calib_check = cal::Check::EMPTY;
Status st;
rb::Fit fit;

static const uint8_t SERVO_PINS[4] = {rb::PIN_SERVO_YAW, rb::PIN_SERVO_PITCH, rb::PIN_SERVO_CHUTE, rb::PIN_SERVO_LEGS};
static Servo servos[4];

void safeOutputs() {
  for (uint8_t p : rb::PYRO_FIRE_PINS) { digitalWrite(p, LOW); pinMode(p, OUTPUT); }
  digitalWrite(rb::PIN_MOT_NSLEEP, LOW); pinMode(rb::PIN_MOT_NSLEEP, OUTPUT);
  digitalWrite(rb::PIN_MOT_IN1, LOW);    pinMode(rb::PIN_MOT_IN1, OUTPUT);
  digitalWrite(rb::PIN_MOT_IN2, LOW);    pinMode(rb::PIN_MOT_IN2, OUTPUT);
  for (uint8_t p : SERVO_PINS) { digitalWrite(p, LOW); pinMode(p, OUTPUT); }
  digitalWrite(rb::PIN_BUZZER, LOW);     pinMode(rb::PIN_BUZZER, OUTPUT);
  digitalWrite(rb::PIN_CAM_TRIG, LOW);   pinMode(rb::PIN_CAM_TRIG, OUTPUT);
  pinMode(rb::PIN_MOT_FAULT, INPUT_PULLUP);
  pinMode(rb::PIN_IMU_INT, INPUT);
  rb::loraPinsIdle(fit.lora);            // M0/M1/AUX/NRST in Ruhe, ohne Modul nichts treiben
  // CS_EN hält der Pull-up hoch; bus.begin() setzt ihn als Ausgang hoch
}

void begin() {
  bus.begin();
  revb_i2c::begin(rb::I2C_SPEED_HZ);
  FastLED.addLeds<WS2812B, rb::PIN_LED_DATA, GRB>(leds, rb::LED_COUNT_ONBOARD);
  calib_check = cal::load(calib);
  beginParts();
}

void beginParts() {
  rb::loraPinsIdle(fit.lora);
  // Nicht bestückte Teile (fit.* = aus) werden nicht angesprochen und bleiben "nicht bereit"
  st.imu   = fit.imu   && imu.begin();
  st.baro  = fit.baro  && baro.begin();
  st.baro2 = fit.baro2 && baro2.begin();
  st.ina   = fit.ina   && ina.begin();
  st.mag   = fit.mag   && mag.begin();
  st.sht   = fit.sht   && sht.begin();
  st.adxl  = fit.adxl  && adxl.present() && adxl.begin();
}

float muxInputV(rb::Mux ch) {
  return bus.readMuxInputV(ch) * calib.adc_gain[uint8_t(ch)];
}
float vbat1() { return muxInputV(rb::Mux::VBAT1); }
float vbat2() { return muxInputV(rb::Mux::VBAT2); }
float armV()  { return muxInputV(rb::Mux::ARM); }
float pyroV(int ch) { return muxInputV(rb::Mux(uint8_t(rb::Mux::PYRO1) + ch)); }
bool  have2S() { return vbat2() > 6.0f; }
bool  armed()  { return armV() > 5.0f; }

void setLeds(CRGB c) {
  fill_solid(leds, rb::LED_COUNT_ONBOARD, c);
  FastLED.show();
}

void beep(uint16_t ms) {
  digitalWrite(rb::PIN_BUZZER, HIGH);
  delay(ms);
  digitalWrite(rb::PIN_BUZZER, LOW);
}

// Pulsgrenzen je Kanal. Zwei Stufen:
//  - servoHardLimitsUs: äußerste Grenze, auch beim Trimmen (Anschläge suchen). TVC 500..2500 us
//    (SERVO_TVC_BENCH_*: FrSky nennt für die W5652H keine Pulsgrenzen, der ganze Weg soll abfahrbar
//    sein; der Stromwächter beim Trimmen schützt den Kardan), sonst der SG90-Pulsbereich 760..2300 us.
//  - servoLimitsUs: Fenster für alle anderen Bewegungen. Für Yaw/Pitch das am Kardan gemessene
//    Fenster aus der Kalibrierung (cal servo n), solange keins gemessen ist das Fenster aus Config.h.
//    Config.h rechnet in SG90-Grad (0..180 auf SERVO_PULSE_MIN/MAX_US); für die W5652H ist es nicht
//    nachgemessen, darum hat die Messung Vorrang.
static_assert(SERVO_TVC_BENCH_MIN_US <= SERVO_PULSE_MIN_US && SERVO_TVC_BENCH_MAX_US >= SERVO_PULSE_MAX_US,
              "attach-Bereich muss alle harten Grenzen umfassen");
static int degToUs(float deg) {
  return int(SERVO_PULSE_MIN_US + deg / 180.0f * (SERVO_PULSE_MAX_US - SERVO_PULSE_MIN_US) + 0.5f);
}

void servoHardLimitsUs(int i, int& lo, int& hi) {
  lo = SERVO_PULSE_MIN_US;
  hi = SERVO_PULSE_MAX_US;
  if (i == 0 || i == 1) { lo = SERVO_TVC_BENCH_MIN_US; hi = SERVO_TVC_BENCH_MAX_US; }
}

bool servoMeasured(int i) {
  if (i < 0 || i > 3 || !cal::has(calib, cal::SERVO)) return false;
  const int mn = calib.servo_min_us[i], mx = calib.servo_max_us[i];
  int lo, hi;
  servoHardLimitsUs(i, lo, hi);
  // 1000/2000 sind die Standardwerte (CalData.h): dieser Kanal wurde nicht getrimmt
  return mn < mx && !(mn == 1000 && mx == 2000) && mn >= lo && mx <= hi;
}

void servoLimitsUs(int i, int& lo, int& hi) {
  servoHardLimitsUs(i, lo, hi);
  if (servoMeasured(i)) { lo = calib.servo_min_us[i]; hi = calib.servo_max_us[i]; return; }
  if (i == 0) { lo = degToUs(SERVO_YAW_MIN_DEG);   hi = degToUs(SERVO_YAW_MAX_DEG); }
  if (i == 1) { lo = degToUs(SERVO_PITCH_MIN_DEG); hi = degToUs(SERVO_PITCH_MAX_DEG); }
}

static void writeClamped(int i, int us, int lo, int hi) {
  if (i < 0 || i > 3) return;
  us = constrain(us, lo, hi);
  // Die Servo-Bibliothek klemmt selbst auf den attach-Bereich: so weit wie die weiteste harte Grenze
  if (!servos[i].attached()) servos[i].attach(SERVO_PINS[i], SERVO_TVC_BENCH_MIN_US, SERVO_TVC_BENCH_MAX_US);
  servos[i].writeMicroseconds(us);
}

void servoWriteUs(int i, int us) {
  int lo, hi;
  servoLimitsUs(i, lo, hi);
  writeClamped(i, us, lo, hi);
}

void servoWriteHardUs(int i, int us) {
  int lo, hi;
  servoHardLimitsUs(i, lo, hi);
  writeClamped(i, us, lo, hi);
}

void servoRelease(int i) {
  if (i < 0 || i > 3) return;
  if (servos[i].attached()) servos[i].detach();
  digitalWrite(SERVO_PINS[i], LOW);
  pinMode(SERVO_PINS[i], OUTPUT);
}

void servoReleaseAll() { for (int i = 0; i < 4; ++i) servoRelease(i); }

}  // namespace board
