"""Optical QR and 1D Barcode Scanner on Raspberry Pi 5 (Camera Module V2 + Picamera2 + pyzbar)."""

import os
import time
from PIL import Image
from picamera2 import Picamera2
from pyzbar.pyzbar import decode

picam2 = Picamera2()
config = picam2.create_still_configuration(main={"size": (1280, 960)})
picam2.configure(config)
picam2.start()
time.sleep(2)  # Allow camera auto-exposure warm-up

print("=== QR Code & Barcode Scanner ===")
print("Hold a QR code or 1D barcode in front of the camera.")
print("Press Ctrl+C to stop.\n")

os.makedirs("images", exist_ok=True)
scan_count = 0
detected_codes = []

try:
    while True:
        frame = picam2.capture_array()
        pil_image = Image.fromarray(frame)
        results = decode(pil_image)

        for result in results:
            code_type = result.type  # e.g., 'QRCODE', 'EAN13', 'CODE128'
            code_data = result.data.decode("utf-8")

            # Suppress duplicate console prints within the active session
            code_id = f"{code_type}:{code_data}"
            if code_id not in detected_codes:
                detected_codes.append(code_id)
                scan_count += 1
                print(f"[{scan_count}] Type: {code_type}")
                print(f"    Data: {code_data}")
                print(f"    Bounding Box: {result.rect}\n")

                out_path = f"images/scan_{scan_count}_{code_type}.jpg"
                pil_image.save(out_path)
                print(f"    -> Saved frame to {out_path}")

        time.sleep(0.5)

except KeyboardInterrupt:
    print(f"\nTotal unique codes detected: {scan_count}")
    for i, code in enumerate(detected_codes, start=1):
        print(f"  {i}. {code}")

finally:
    picam2.stop()
