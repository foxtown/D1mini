# MicroPython test for WeMos/LOLIN D1 mini (ESP8266)
# Blinks the onboard LED and prints a counter.
#
# The onboard LED is on GPIO2 and is active-LOW (0 = on, 1 = off).

from machine import Pin
import time

led = Pin(2, Pin.OUT)
count = 0

print("D1 mini MicroPython test starting...")

while True:
    led.value(0)          # LED on
    time.sleep(0.5)
    led.value(1)          # LED off
    time.sleep(0.5)
    count += 1
    print("Blink #%d" % count)
