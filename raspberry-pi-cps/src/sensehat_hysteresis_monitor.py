#!/usr/bin/env python3
"""Multi-level thermal alarm controller with hysteresis deadband on Raspberry Pi 5 + Sense HAT v2.

Reads Sense HAT environmental sensors over I2C1 (GPIO 2 SDA / GPIO 3 SCL -> HTS221 & LPS25H)
and drives the 8x8 RGB LED matrix (ATTINY88 framebuffer) across four alert tiers:
  - NORMAL  (< 30.0 C): Green status indicator at (7, 7)
  - CAUTION (30.0 - 35.0 C): Yellow slow blink (1.0 s period)
  - WARNING (35.0 - 40.0 C): Orange fast blink (0.25 s period)
  - DANGER  (>= 40.0 C): Solid red alert block

Includes an asymmetric 1.5 C cooling hysteresis deadband to eliminate relay/LED chattering
near threshold boundaries and logs state transitions to CSV.
"""

import csv
from datetime import datetime
import os
import sys
import time

try:
    from sense_hat import SenseHat
except ImportError:
    SenseHat = None

# Temperature thresholds (Celsius; calibrated for Sense HAT PCB thermal offset above ambient)
THRESH_CAUTION = 30.0
THRESH_WARNING = 35.0
THRESH_DANGER = 40.0

# Cooldown hysteresis deadband (Celsius): e.g. CAUTION->NORMAL requires T < 28.5 C
HYSTERESIS = 1.5
SAMPLE_INTERVAL = 0.5

BLACK = (0, 0, 0)
GREEN = (0, 180, 0)
YELLOW = (255, 255, 0)
ORANGE = (255, 128, 0)
RED = (255, 0, 0)
WHITE = (60, 60, 60)

LEVELS = {
    "NORMAL": {"color": GREEN, "label": "[NORMAL]", "blink": None},
    "CAUTION": {"color": YELLOW, "label": "[CAUTION]", "blink": 1.0},
    "WARNING": {"color": ORANGE, "label": "[WARNING]", "blink": 0.25},
    "DANGER": {"color": RED, "label": "[DANGER]", "blink": None},
}

LEVEL_ORDER = {"NORMAL": 0, "CAUTION": 1, "WARNING": 2, "DANGER": 3}
LOG_FILE = "sensor_alert_log.csv"

sense = None
current_level = "NORMAL"
level_history = []
sample_count = 0
temp_min = float("inf")
temp_max = float("-inf")
temp_sum = 0.0


def determine_level(temperature, prev_level):
    """Compute next alert level given current temperature and previous state with hysteresis."""
    if temperature >= THRESH_DANGER:
        raw = "DANGER"
    elif temperature >= THRESH_WARNING:
        raw = "WARNING"
    elif temperature >= THRESH_CAUTION:
        raw = "CAUTION"
    else:
        raw = "NORMAL"

    # Immediate escalation when crossing upward threshold
    if LEVEL_ORDER[raw] > LEVEL_ORDER[prev_level]:
        return raw

    # De-escalation requires clearing (threshold - HYSTERESIS)
    if LEVEL_ORDER[raw] < LEVEL_ORDER[prev_level]:
        if prev_level == "DANGER":
            threshold = THRESH_DANGER - HYSTERESIS
        elif prev_level == "WARNING":
            threshold = THRESH_WARNING - HYSTERESIS
        elif prev_level == "CAUTION":
            threshold = THRESH_CAUTION - HYSTERESIS
        else:
            return raw

        if temperature < threshold:
            one_level_down = {
                "DANGER": "WARNING",
                "WARNING": "CAUTION",
                "CAUTION": "NORMAL",
            }
            return determine_level(temperature, one_level_down[prev_level])
        return prev_level

    return prev_level


def build_matrix_display(temperature, level, is_on_phase):
    """Render 64 RGB tuples for the 8x8 LED matrix (Cols 0-3 bar graph, Col 4 divider, Cols 5-7 alert)."""
    color = LEVELS[level]["color"]
    dim_color = tuple(max(0, c // 6) for c in color)
    bar_height = max(0, min(8, int((temperature - 15.0) / (45.0 - 15.0) * 8)))

    pixels = [BLACK] * 64
    for row in range(8):
        for col in range(8):
            idx = row * 8 + col
            if col <= 3:
                if row >= (8 - bar_height):
                    intensity = (8 - row) / 8.0
                    pixels[idx] = (
                        int(color[0] * intensity),
                        int(color[1] * intensity),
                        int(color[2] * intensity),
                    )
                else:
                    pixels[idx] = dim_color
            elif col == 4:
                pixels[idx] = WHITE
            else:
                if level == "NORMAL":
                    pixels[idx] = GREEN if (row == 7 and col == 7) else BLACK
                elif level == "DANGER":
                    pixels[idx] = RED
                else:
                    pixels[idx] = color if is_on_phase else BLACK

    return pixels


def init_csv():
    with open(LOG_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "timestamp", "datetime",
            "temperature_C", "humidity_pct", "pressure_mbar",
            "alert_level", "event",
        ])


def append_csv(temp, hum, pres, level, event="sample"):
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            round(time.time(), 3),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            round(temp, 2), round(hum, 2), round(pres, 2),
            level, event,
        ])


def print_dashboard(temp, hum, pres, level, tick):
    info = LEVELS[level]
    bar_total = 24
    filled = max(0, min(bar_total, int((temp - 15) / (45 - 15) * bar_total)))
    bar = "#" * filled + "-" * (bar_total - filled)
    line = (
        f"\r[{datetime.now().strftime('%H:%M:%S')}] #{tick:4d} | "
        f"Temp {temp:5.1f}C [{bar}] | Hum {hum:4.1f}% | Pres {pres:7.1f}hPa | {info['label']}   "
    )
    print(line, end="", flush=True)


def print_summary():
    print("\n\n" + "=" * 64)
    print("  Thermal Monitoring Session Summary")
    print("=" * 64)
    if sample_count > 0:
        print(f"  Samples collected : {sample_count}")
        print(f"  Elapsed duration  : {sample_count * SAMPLE_INTERVAL:.0f} s")
        print(f"  Temperature range : {temp_min:.1f}C to {temp_max:.1f}C (mean {temp_sum / sample_count:.1f}C)")
    print(f"  Thresholds        : CAUTION>={THRESH_CAUTION}C, WARNING>={THRESH_WARNING}C, DANGER>={THRESH_DANGER}C")
    print(f"  Hysteresis band   : {HYSTERESIS}C")
    print(f"  Transitions logged: {len(level_history)}")
    print(f"  CSV output        : {os.path.abspath(LOG_FILE)}")
    print("=" * 64)


def main():
    global sense, current_level, sample_count, temp_min, temp_max, temp_sum
    if SenseHat is None:
        print("Error: sense-hat package is required on Raspberry Pi (sudo apt install python3-sense-hat)")
        sys.exit(1)

    sense = SenseHat()
    sense.low_light = True
    init_csv()
    sense.clear()

    print("=== Multi-Level Hysteresis Thermal Monitor (Raspberry Pi 5 + Sense HAT) ===")
    print("Press Ctrl+C to stop and export summary.\n")

    tick = 0
    blink_timer = 0.0

    try:
        while True:
            loop_start = time.time()
            temperature = sense.get_temperature()
            humidity = sense.get_humidity()
            pressure = sense.get_pressure()

            sample_count += 1
            temp_min = min(temp_min, temperature)
            temp_max = max(temp_max, temperature)
            temp_sum += temperature

            new_level = determine_level(temperature, current_level)
            if new_level != current_level:
                level_history.append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "temp": temperature,
                    "from": current_level,
                    "to": new_level,
                })
                append_csv(temperature, humidity, pressure, new_level, f"LEVEL_CHANGE:{current_level}->{new_level}")
                print(f"\nState transition: {current_level} -> {new_level} ({temperature:.1f}C)")
                current_level = new_level
            elif tick % 20 == 0:
                append_csv(temperature, humidity, pressure, current_level)

            blink_period = LEVELS[current_level]["blink"]
            if blink_period is not None:
                is_on = (blink_timer % blink_period) < (blink_period / 2)
            elif current_level == "DANGER":
                is_on = True
            else:
                is_on = False

            sense.set_pixels(build_matrix_display(temperature, current_level, is_on))
            print_dashboard(temperature, humidity, pressure, current_level, tick)

            tick += 1
            blink_timer += SAMPLE_INTERVAL
            elapsed = time.time() - loop_start
            time.sleep(max(0.0, SAMPLE_INTERVAL - elapsed))

    except KeyboardInterrupt:
        pass
    finally:
        sense.clear()
        print_summary()


if __name__ == "__main__":
    main()
