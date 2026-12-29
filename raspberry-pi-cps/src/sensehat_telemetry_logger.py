"""Synchronous multi-sensor CSV telemetry logger for Raspberry Pi 5 + Sense HAT v2.

Logs temperature (C), barometric pressure (mbar), relative humidity (%),
9-DoF IMU (gyroscope, accelerometer, magnetometer), and optional TCS34725/color channels.
"""

import csv
from datetime import datetime
import time
from sense_hat import SenseHat

sense = SenseHat()

filename = "sensor_data.csv"
duration_seconds = 200  # Total logging window (seconds)
interval = 2            # Sampling interval (seconds)

has_color = True
try:
    _ = sense.colour.colour
except Exception:
    has_color = False
    print("Note: Color sensor not available on this Sense HAT revision; skipping RGBC columns.")

with open(filename, "w", newline="", encoding="utf-8") as csvfile:
    writer = csv.writer(csvfile)

    header = [
        "timestamp", "datetime", "temperature_C", "pressure_mbar", "humidity_pct",
        "gyro_x", "gyro_y", "gyro_z",
        "accel_x", "accel_y", "accel_z",
        "mag_x", "mag_y", "mag_z",
    ]
    if has_color:
        header.extend(["color_r", "color_g", "color_b", "color_clear"])
    writer.writerow(header)

    print(f"Starting telemetry collection for {duration_seconds}s (interval={interval}s)...")
    print("Press Ctrl+C to stop early.\n")

    start_time = time.time()
    count = 0

    try:
        while time.time() - start_time < duration_seconds:
            now = datetime.now()
            temp = sense.get_temperature()
            pressure = sense.get_pressure()
            humidity = sense.get_humidity()
            gyro = sense.get_gyroscope_raw()
            accel = sense.get_accelerometer_raw()
            mag = sense.get_compass_raw()

            row = [
                round(time.time(), 3),
                now.strftime("%Y-%m-%d %H:%M:%S"),
                round(temp, 2), round(pressure, 2), round(humidity, 2),
                round(gyro["x"], 6), round(gyro["y"], 6), round(gyro["z"], 6),
                round(accel["x"], 6), round(accel["y"], 6), round(accel["z"], 6),
                round(mag["x"], 2), round(mag["y"], 2), round(mag["z"], 2),
            ]

            if has_color:
                r, g, b, c = sense.colour.colour
                row.extend([r, g, b, c])

            writer.writerow(row)
            count += 1
            print(f"[{count}] Temp={temp:.1f}C  Pressure={pressure:.1f}mbar  Humidity={humidity:.1f}%")

            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nStopped by user.")

    print(f"\nDone. {count} records saved to {filename}")
