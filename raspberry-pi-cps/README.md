# Raspberry Pi 5 + Hailo-8L Multi-Bus Sensing & Edge NPU Scripts

Modular hardware-verified Python subsystems developed on **Raspberry Pi 5 (ARM64 Linux, Python 3.12)** to validate physical bus coexistence and isolate peripheral contention across a **Hailo-8L AI HAT+ (PCIe)**, **Camera Module V2 (IMX219, MIPI CSI-2)**, **Waveshare PN532 NFC HAT (4-wire SPI0)**, and **Sense HAT v2 (I2C1)**.

## Module Inventory (`src/`)

- `sensehat_hysteresis_monitor.py` — 4-tier thermal alarm state machine (`NORMAL <30°C`, `CAUTION 30–35°C`, `WARNING 35–40°C`, `DANGER >=40°C`) with a `1.5°C` cooldown hysteresis deadband, 8×8 RGB LED bar-graph/blink rendering, CSV event logging, and hardware-absent safe imports.
- `sensehat_telemetry_logger.py` — Synchronous multi-sensor CSV logger capturing temperature, barometric pressure, relative humidity, 9-DoF IMU (gyroscope, accelerometer, magnetometer), and color sensor channels.
- `pn532_spi_uid_reader.py` — 13.56 MHz ISO14443A passive RFID/NFC UID acquisition over isolated 4-wire SPI (`CS = GPIO 4, Reset = GPIO 20`), eliminating I2C clock-stretching bus contention.
- `camera_qr_barcode_scanner.py` — `1280×960` `Picamera2` + `pyzbar` QR and 1D Code-128 barcode scanner with session deduplication and image archiving.
- `gpio_led_sequence.py` — Baseline `gpiozero` digital actuator timing sequence on `GPIO 17`.

## Hardware-Agnostic Automated Tests (`tests/`)

The offline test suite decouples state-machine and LED framebuffer verification from physical Sense HAT hardware via `unittest.mock`, validating:
- Exact upward thresholds (`30.0 / 35.0 / 40.0°C`) and `1.5°C` cooldown floors (`28.5 / 33.5 / 38.5°C`)
- Zero-chatter stability across a noisy simulated thermal stream oscillating inside the hysteresis deadband
- Mocked `SenseHat` driver handoff and 64-pixel RGB framebuffer layout

```bash
pytest -q tests/test_cps_logic.py
# or without pytest installed:
python3 tests/test_cps_logic.py
```
