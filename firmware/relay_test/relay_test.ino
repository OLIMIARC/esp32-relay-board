// Bring-up test for the IRUGA ESP32 2-channel relay board.
// Serial 115200: send '1' or '2' to toggle a relay, '0' to switch both off.

const uint8_t RELAY_PINS[2] = {19, 4};   // GPIO19 -> K1, GPIO4 -> K2
bool state[2] = {false, false};

void apply(int i) {
  digitalWrite(RELAY_PINS[i], state[i] ? HIGH : LOW);
  Serial.printf("Relay %d: %s\n", i + 1, state[i] ? "ON" : "OFF");
}

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 2; i++) { pinMode(RELAY_PINS[i], OUTPUT); digitalWrite(RELAY_PINS[i], LOW); }
  Serial.println("\nIRUGA relay board test: send 1, 2 or 0");
}

void loop() {
  if (!Serial.available()) return;
  char c = Serial.read();
  if (c == '1' || c == '2') { int i = c - '1'; state[i] = !state[i]; apply(i); }
  if (c == '0') { for (int i = 0; i < 2; i++) { state[i] = false; apply(i); } }
}
