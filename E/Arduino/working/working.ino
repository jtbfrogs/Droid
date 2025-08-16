// === ARDUINO SCRIPT ===

#define IN1 14
#define IN2 12
#define IN3 27
#define IN4 26

#define TRIG_PIN 5
#define ECHO_PIN 18

unsigned long lastCommandTime = 0;
const unsigned long COMMAND_TIMEOUT = 500; // 500 ms timeout

void setup() {
  Serial.begin(115200);
  while (!Serial);  // Wait for serial (some boards need this)

  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);

  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);

  Serial.println("Arduino: Setup Complete. Ready to receive commands and send sensor data.");
  stopMotors();

  lastCommandTime = millis();

  Serial.println("ESP READY");
}

void loop() {
  sendUltrasonicDistance();

  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');
    command.trim();

    Serial.print("Arduino: Executing: ");
    Serial.println(command);

    lastCommandTime = millis();  // Reset timer on new command

    if (command == "forward") {
      moveForward();
    } else if (command == "backward") {
      moveBackward();
    } else if (command == "stop") {
      stopMotors();
    }
  } else {
    // Stop motors if no command received recently
    if (millis() - lastCommandTime > COMMAND_TIMEOUT) {
      stopMotors();
    }
  }

  delay(150);  // Slightly longer delay to prevent sensor conflicts
}

void moveForward() {
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
}

void moveBackward() {
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}

void stopMotors() {
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
}

void sendUltrasonicDistance() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  long duration = pulseIn(ECHO_PIN, HIGH, 30000);
  if (duration == 0) {
    Serial.println("D:0");  // No echo received
    return;
  }
  int distance = duration * 0.034 / 2;
  Serial.print("D:");
  Serial.println(distance);
}
