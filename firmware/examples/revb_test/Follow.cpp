#include "Follow.h"
#include "Board.h"
#include <math.h>

using namespace board;

namespace {
constexpr uint32_t LOOP_US     = 10000;   // 100 Hz
constexpr float    TAU_ACC_S   = 0.5f;    // Zeitkonstante, mit der die Beschleunigung das Gyro korrigiert
constexpr uint32_t REPORT_MS   = 200;
constexpr float    G           = 9.80665f;

// Kalibrierte Werte in Körperachsen (ohne Kalibrierung: Standardwerte, also Chip-Achsen)
void bodySample(const ImuSample& s, float acc[3], float gyro[3]) {
  float a[3], g[3];
  cal::applyAcc(calib, s.acc_ms2, a);
  for (int i = 0; i < 3; ++i) g[i] = s.gyro_dps[i] - calib.gyro_bias_dps[i];
  cal::mapAxes(calib.imu_axis_map, calib.imu_axis_sign, a, acc);
  cal::mapAxes(calib.imu_axis_map, calib.imu_axis_sign, g, gyro);
}

bool normalize(float v[3]) {
  const float n = sqrtf(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]);
  if (n < 1e-3f) return false;
  for (int i = 0; i < 3; ++i) v[i] /= n;
  return true;
}
}  // namespace

Res followRun(float us_per_deg, bool swap) {
  if (!st.imu) { proto::test("follow", Res::FEHL, "IMU nicht bereit"); return Res::FEHL; }
  if (!have2S()) { proto::test("follow", Res::SKIP, "2S nicht versorgt, VSERVO fehlt"); return Res::SKIP; }
  if (!isfinite(us_per_deg) || us_per_deg == 0) us_per_deg = 10.0f;
  us_per_deg = constrain(us_per_deg, -100.0f, 100.0f);

  int lo[2], hi[2], c[2];
  for (int i = 0; i < 2; ++i) {
    servoLimitsUs(i, lo[i], hi[i]);
    c[i] = constrain(int(calib.servo_center_us[i]), lo[i], hi[i]);
    servoWriteUs(i, c[i]);
  }
  proto::info("follow: Platine ruhig halten, Lage wird Null. Yaw %d..%d (Mitte %d), Pitch %d..%d (Mitte %d) us, %.1f us/Grad, %s. q beendet",
              lo[0], hi[0], c[0], lo[1], hi[1], c[1], us_per_deg, swap ? "Yaw <- y, Pitch <- x" : "Yaw <- x, Pitch <- y");

  // Bezugslage: Mittel der Beschleunigung über 0,5 s
  float ref[3] = {0, 0, 0};
  int n_ref = 0;
  ImuSample s;
  float acc[3], gyro[3];
  const uint32_t t0 = millis();
  while (millis() - t0 < 500) {
    if (imu.readAveraged(s) > 0) {
      bodySample(s, acc, gyro);
      for (int i = 0; i < 3; ++i) ref[i] += acc[i];
      ++n_ref;
    }
  }
  if (!n_ref || !normalize(ref)) {
    servoRelease(0); servoRelease(1);
    proto::test("follow", Res::FEHL, "keine IMU-Daten");
    return Res::FEHL;
  }

  float th[2] = {0, 0};          // Kippwinkel um x und y in Grad
  uint32_t last = micros(), next = last, t_rep = millis(), loops = 0;
  int out[2] = {c[0], c[1]};
  for (;;) {
    if (proto::abortRequested()) break;
    if (!have2S()) {
      servoRelease(0); servoRelease(1);
      proto::test("follow", Res::FEHL, "2S weg oder eingebrochen, Servos losgelassen");
      return Res::FEHL;
    }
    if (int32_t(micros() - next) < 0) continue;
    next += LOOP_US;
    if (int32_t(micros() - next) > int32_t(4 * LOOP_US)) next = micros();

    if (imu.readAveraged(s) <= 0) continue;
    const uint32_t now = micros();
    const float dt = constrain((now - last) * 1e-6f, 0.0f, 0.1f);
    last = now;
    bodySample(s, acc, gyro);

    // Gyro: Drehung des Körpers um x und y
    th[0] += gyro[0] * dt;
    th[1] += gyro[1] * dt;
    // Beschleunigung: Drehung vom Bezug zur jetzigen Richtung (kleine Winkel: a x ref),
    // nur wenn die Platine nicht stark beschleunigt wird
    const float an = sqrtf(acc[0] * acc[0] + acc[1] * acc[1] + acc[2] * acc[2]);
    if (an > 0.8f * G && an < 1.2f * G) {
      const float a[3] = {acc[0] / an, acc[1] / an, acc[2] / an};
      const float rx = a[1] * ref[2] - a[2] * ref[1];
      const float ry = a[2] * ref[0] - a[0] * ref[2];
      const float k = dt / TAU_ACC_S;
      th[0] += k * (asinf(constrain(rx, -1.0f, 1.0f)) * 57.29578f - th[0]);
      th[1] += k * (asinf(constrain(ry, -1.0f, 1.0f)) * 57.29578f - th[1]);
    }

    const float in_yaw = swap ? th[1] : th[0], in_pitch = swap ? th[0] : th[1];
    out[0] = constrain(int(lroundf(c[0] + us_per_deg * in_yaw)), lo[0], hi[0]);
    out[1] = constrain(int(lroundf(c[1] + us_per_deg * in_pitch)), lo[1], hi[1]);
    servoWriteUs(0, out[0]);
    servoWriteUs(1, out[1]);
    ++loops;

    if (millis() - t_rep >= REPORT_MS) {
      t_rep = millis();
      proto::info("follow x %.1f y %.1f Grad -> yaw %d pitch %d us", th[0], th[1], out[0], out[1]);
    }
  }
  servoWriteUs(0, c[0]);
  servoWriteUs(1, c[1]);
  delay(300);
  servoRelease(0);
  servoRelease(1);
  proto::test("follow", Res::OK, "%lu Schritte, zurück auf die Mitte", (unsigned long)loops);
  return Res::OK;
}
