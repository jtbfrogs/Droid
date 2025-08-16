#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// === OLED Config ===
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET    -1
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);
#define SDA_PIN 21
#define SCL_PIN 22

// === Motor Pins ===
#define ENA 25 // Left side motors
#define ENB 26 // Right side motors
#define IN1 12 // Left motor IN1
#define IN2 14 // Left motor IN2
#define IN3 27 // Right motor IN3
#define IN4 33 // Right motor IN4

String incoming = "";

void setup() {
  // OLED init
  Wire.begin(SDA_PIN, SCL_PIN);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.println("Booting...");
  display.display();

  // Serial + motor setup
  Serial.begin(115200);
  delay(1000);

  pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT);
  pinMode(ENA, OUTPUT); pinMode(ENB, OUTPUT);
  analogWrite(ENA, 255);
  analogWrite(ENB, 255);
  stopMotors();

  display.clearDisplay();
  display.setCursor(0, 0);
  display.println("Ready!");
  display.display();
}

void loop() {
  if (Serial.available()) {
    incoming = Serial.readStringUntil('\n');
    incoming.trim();

    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("Command:");
    display.println(incoming);
    display.display();

    if (incoming == "FORWARD") forward();
    else if (incoming == "BACKWARD") backward();
    else if (incoming == "LEFT") turnLeft();
    else if (incoming == "RIGHT") turnRight();
    else if (incoming == "SPIN_LEFT") spinLeft();
    else if (incoming == "SPIN_RIGHT") spinRight();
    else stopMotors();
  }
}

// === Movement Functions (now handle 4WD as left + right sides) ===

void forward() {
  // Left motors forward
  digitalWrite(IN1, HIGH); digitalWrite(IN2, LOW);
  // Right motors forward
  digitalWrite(IN3, HIGH); digitalWrite(IN4, LOW);
}

void backward() {
  // Left motors backward
  digitalWrite(IN1, LOW); digitalWrite(IN2, HIGH);
  // Right motors backward
  digitalWrite(IN3, LOW); digitalWrite(IN4, HIGH);
}

void turnLeft() {
  // Left motors slow or off
  digitalWrite(IN1, LOW); digitalWrite(IN2, LOW);
  // Right motors forward
  digitalWrite(IN3, HIGH); digitalWrite(IN4, LOW);
}

void turnRight() {
  // Left motors forward
  digitalWrite(IN1, HIGH); digitalWrite(IN2, LOW);
  // Right motors slow or off
  digitalWrite(IN3, LOW); digitalWrite(IN4, LOW);
}

void spinLeft() {
  // Left motors backward
  digitalWrite(IN1, LOW); digitalWrite(IN2, HIGH);
  // Right motors forward
  digitalWrite(IN3, HIGH); digitalWrite(IN4, LOW);
}

void spinRight() {
  // Left motors forward
  digitalWrite(IN1, HIGH); digitalWrite(IN2, LOW);
  // Right motors backward
  digitalWrite(IN3, LOW); digitalWrite(IN4, HIGH);
}

void stopMotors() {
  digitalWrite(IN1, LOW); digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW); digitalWrite(IN4, LOW);
}
