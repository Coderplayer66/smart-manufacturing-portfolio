"""Baseline digital output timing sequence on Raspberry Pi 5 GPIO 17 using gpiozero."""

from time import sleep
from gpiozero import LED

led = LED(17)  # BCM GPIO 17

print("=== LED Control Sequence ===")

print("LED ON for 5 seconds...")
led.on()
sleep(5)

print("LED OFF for 5 seconds...")
led.off()
sleep(5)

print("Blinking 3 times (0.5s on / 0.5s off)...")
for _ in range(3):
    led.on()
    sleep(0.5)
    led.off()
    sleep(0.5)

print("Sequence complete.")
