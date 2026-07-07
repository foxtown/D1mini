// Simple test sketch for WeMos/LOLIN D1 mini (ESP8266)
// Blinks the onboard LED and prints a counter over serial.
//
// Note: the onboard LED is active-LOW (LOW = on, HIGH = off).

const int LED = LED_BUILTIN;  // GPIO2 / D4 on the D1 mini
unsigned long count = 0;

void setup() {
  Serial.begin(115200);
  delay(100);
  Serial.println();
  Serial.println("D1 mini test starting...");
  Serial.print("Chip ID: 0x");
  Serial.println(ESP.getChipId(), HEX);
  Serial.print("Free heap: ");
  Serial.println(ESP.getFreeHeap());

  pinMode(LED, OUTPUT);
}

void loop() {
  digitalWrite(LED, LOW);   // LED on
  delay(500);
  digitalWrite(LED, HIGH);  // LED off
  delay(500);

  Serial.print("Blink #");
  Serial.println(++count);
}
