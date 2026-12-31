# Smart Manufacturing, Edge AI & Machine Vision Portfolio

**Live Engineering Showcase:** [https://coderplayer66.github.io/smart-manufacturing-portfolio/](https://coderplayer66.github.io/smart-manufacturing-portfolio/)

Focused engineering portfolio by **Zhikang Xu** covering computer-vision optical quality inspection, embedded multi-bus sensing and edge-AI throughput benchmarking on Raspberry Pi 5 + Hailo-8L, and 3D discrete-event production line optimization in FlexSim.

## Featured Engineering Case Studies

| # | Project | Stack | Key Verified Outcome | Source / Live Link |
|---|---|---|---|---|
| **01** | **Metal Surface AOI & De-Hallucinated QA Agent (V1 OpenCV → V2 Anomalib)** | OpenCV (V1), Anomalib v2 (`Patchcore` / `EfficientAd`), DeepSeek Guardrail, Pytest | V1 baseline **90.21% F1 / 8.85% FNR** (`10.2 ms` CPU) → V2 `Patchcore` **97.78% F1 / 0.38% FNR** + **0.971–0.991 Pixel AUROC** across 3 isolated MPDD metal shapes | [V2 Repo](https://github.com/Coderplayer66/industrial-vision-qc-v2) · [V1 Repo](https://github.com/Coderplayer66/industrial-vision-qc) |
| **02** | **Raspberry Pi 5 + Hailo-8L Multi-Bus Sensing & Edge NPU Prototype** | Raspberry Pi 5, Hailo-8L NPU, SPI PN532 NFC, Sense HAT v2 (I2C), Picamera2, Pytest | **30.01 FPS** Model Zoo PCIe/CSI-2 NPU baseline, SPI-isolated PN532 NFC polling, `1.5°C` hysteresis thermal control & hardware-agnostic mocked unit tests | [`raspberry-pi-cps/`](./raspberry-pi-cps/) |
| **03** | **Folding Frame & Fabric Production Line 3D DES Model (FlexSim)** | FlexSim 3D DES, Dual-ASRS Logistics, Stochastic Queueing, Bottleneck & Cost Analysis | **+69,942 sim. operating surplus** (`61.68%` model margin, direct cost basis) & **0% source blocking** across 7 stations (`50,400 s` / 14-hr dual-shift) | [`flexsim-digital-twin/`](./flexsim-digital-twin/) |

## Repository Structure

```text
smart-manufacturing-portfolio/
├── docs/                                # 4-page static GitHub Pages showcase (1 hub + 3 dedicated case studies)
│   ├── index.html                       # Focused landing hub with horizontal flagship cards
│   ├── projects/
│   │   ├── casting-vision-qa.html       # Case Study 01: Metal Casting AOI & DeepSeek Agent
│   │   ├── raspberry-pi-edge-cps.html   # Case Study 02: Raspberry Pi 5 + Hailo-8L Multi-Bus CPS
│   │   └── flexsim-factory-des.html     # Case Study 03: FlexSim 3D DES Factory Model
│   └── assets/
│       ├── style.css
│       ├── lightbox.js                  # Zero-dependency click-to-zoom figure viewer
│       ├── vision/                      # Polar AOI pipeline strip, 800-casting confusion/sensitivity & sample outputs
│       ├── rpi/                         # Raspberry Pi 5 + Hailo-8L bench photos, 30.01 FPS NPU baseline, SPI NFC & Sense HAT v2
│       └── flexsim/                     # 3D FlexSim DES layout snapshot & 7-station utilization/economic chart
├── raspberry-pi-cps/
│   ├── src/                             # Sanitized Python hardware control, SPI NFC, QR/Barcode & telemetry scripts
│   └── tests/test_cps_logic.py          # Hardware-agnostic Pytest/unittest suite (mocked sensors, hysteresis deadband, FlexSim ledger)
├── flexsim-digital-twin/
│   ├── station_parameters_and_utilization.csv
│   └── simulation_results_summary.json
└── build_showcase.py                    # Reproducible 4-page static site builder
```

## Reproducibility

Run the hardware-agnostic test suite (zero physical GPIO dependencies; works with `pytest` or standard `python3`) and rebuild the static site:

```bash
python3 -m unittest -v raspberry-pi-cps/tests/test_cps_logic.py
# or with pytest installed: pytest -q raspberry-pi-cps/tests/test_cps_logic.py
python3 build_showcase.py
```

## Contact

- **Author:** Zhikang Xu
- **GitHub:** [@Coderplayer66](https://github.com/Coderplayer66)
- **LinkedIn:** [linkedin.com/in/zhikang-xu](https://www.linkedin.com/in/zhikang-xu)
- **Email:** [zhikangxu66@gmail.com](mailto:zhikangxu66@gmail.com)
