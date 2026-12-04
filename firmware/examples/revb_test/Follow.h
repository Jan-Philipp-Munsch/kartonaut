#pragma once
// Follow.h – Testmodus: Kippen der Platine bewegt die TVC-Servos (nur zum Anschauen, kein Regler)
//
// "follow [us_pro_grad] [swap]" bis q:
//   - Die Lage beim Start ist Null (die Platine darf dabei beliebig liegen, ruhig halten).
//   - Kippwinkel um Körper-x und Körper-y (mit cal axes, sonst Chip-Achsen) aus Gyro, langsam auf die
//     Beschleunigung gezogen (Komplementärfilter, 0,5 s); Drehung um die Schwerkraft sieht nur das Gyro.
//   - Yaw (Servo 1) = Mitte + k * Winkel um x, Pitch (Servo 2) = Mitte + k * Winkel um y,
//     k in us pro Grad (Standard 10, negativ = andersherum), "swap" tauscht x und y.
//   - Geklemmt auf das getrimmte Fenster (servoWriteUs), Stromwächter gibt es hier nicht.
//   - Alle 200 ms eine Zeile "INFO follow x <grad> y <grad> -> yaw <us> pitch <us>".
#include "Proto.h"

Res followRun(float us_per_deg, bool swap);
