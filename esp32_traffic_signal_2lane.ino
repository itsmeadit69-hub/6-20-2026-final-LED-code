/*
  Smart Traffic Signal Control - ESP32 Side (2 LANE VERSION)
  -------------------------------------------------------------
  Receives lane number (1 or 2) over Serial from Raspberry Pi.
  The lane received turns GREEN, the other lane turns RED.

  Wiring:
  Lane 1 -> Green: GPIO 4   Red: GPIO 16
  Lane 2 -> Green: GPIO 17  Red: GPIO 18

  Connect ESP32 to Raspberry Pi via USB cable.
  Baud rate: 115200 (must match Python code)
*/

// Lane 1
#define L1_GREEN 4
#define L1_RED   16

// Lane 2
#define L2_GREEN 17
#define L2_RED   18

int activeLane = 0;          // currently green lane (0 = none yet)
unsigned long lastDataTime = 0;
const unsigned long DATA_TIMEOUT = 10000;  // 10 sec - if no data, go all-red (safety)

void setup() {
  Serial.begin(115200);

  pinMode(L1_GREEN, OUTPUT); pinMode(L1_RED, OUTPUT);
  pinMode(L2_GREEN, OUTPUT); pinMode(L2_RED, OUTPUT);

  allRed();  // default safe state on boot
  lastDataTime = millis();

  Serial.println("ESP32 Ready - Waiting for lane data...");
}

void loop() {
  // ---- Read incoming data from Raspberry Pi ----
  if (Serial.available() > 0) {
    String data = Serial.readStringUntil('\n');
    data.trim();

    if (data.length() > 0) {
      int lane = data.toInt();

      if (lane == 1 || lane == 2) {
        activeLane = lane;
        setLane(activeLane);
        lastDataTime = millis();

        Serial.print("OK: Lane ");
        Serial.print(lane);
        Serial.println(" set to GREEN");
      } else {
        Serial.print("ERROR: Invalid data -> ");
        Serial.println(data);
      }
    }
  }

  // ---- Safety: if no data received for too long, go all red ----
  if (millis() - lastDataTime > DATA_TIMEOUT) {
    allRed();
  }
}

// Turn both lanes red (safe default state)
void allRed() {
  digitalWrite(L1_GREEN, LOW); digitalWrite(L1_RED, HIGH);
  digitalWrite(L2_GREEN, LOW); digitalWrite(L2_RED, HIGH);
}

// Set one specific lane to green, the other becomes red
void setLane(int lane) {
  allRed();  // reset both first

  switch (lane) {
    case 1:
      digitalWrite(L1_GREEN, HIGH);
      digitalWrite(L1_RED, LOW);
      break;
    case 2:
      digitalWrite(L2_GREEN, HIGH);
      digitalWrite(L2_RED, LOW);
      break;
  }
}
