#include <Servo.h>

Servo joint;
const int SERVO_PIN = 9;
int angle = 90;   // current position

// Moves smoothly, one degree at a time
void moveTo(int target) {
  target = constrain(target, 0, 180);
  while (angle != target) {
    angle += (target > angle) ? 1 : -1;
    joint.write(angle);
    delay(8);
  }
  Serial.print("OK ");
  Serial.println(angle);   // the laptop script will use this to measure delay
}

void handleCommand(String cmd) {
  cmd.trim();
  cmd.toLowerCase();
  if (cmd.length() == 0) return;

  if      (cmd == "left")         moveTo(160);
  else if (cmd == "right")        moveTo(20);
  else if (cmd == "center")       moveTo(90);
  else if (cmd == "little left")  moveTo(angle + 15);
  else if (cmd == "little right") moveTo(angle - 15);
  else if (isDigit(cmd.charAt(0))) moveTo(cmd.toInt());   // e.g. "45"
  else {
    Serial.print("Unknown: ");
    Serial.println(cmd);
  }
}

void setup() {
  Serial.begin(9600);
  Serial.setTimeout(100);
  joint.attach(SERVO_PIN);
  joint.write(angle);
  Serial.println("Ready: left, right, center, little left, little right, or 0-180");
}

void loop() {
  if (Serial.available()) {
    handleCommand(Serial.readStringUntil('\n'));
  }
}
