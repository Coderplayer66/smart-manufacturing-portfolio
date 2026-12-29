# Smart Manufacturing, Edge AI & Machine Vision Portfolio

**Live Engineering Showcase:** [https://coderplayer66.github.io/smart-manufacturing-portfolio/](https://coderplayer66.github.io/smart-manufacturing-portfolio/)

Focused engineering portfolio by **Zhikang Xu** covering computer-vision optical quality inspection, embedded edge-AI cyber-physical prototyping on Raspberry Pi 5 + Hailo-8L, and discrete-event digital production line optimization in FlexSim.

## Featured Engineering Case Studies

| # | Project | Stack | Key Verified Outcome | Source / Live Link |
|---|---|---|---|---|
| **01** | **Machine Vision QA & AI Agent Analysis System for Metal Castings** | Python, OpenCV, DeepSeek API, Streamlit, Pytest | **86.88% Acc / 91.15% Recall / 90.21% F1** on `n = 800` held-out `512x512` pump castings at **10.2 ms/img** (CPU) | [Live Demo](https://coderplayer66.github.io/industrial-vision-qc/) · [Repo](https://github.com/Coderplayer66/industrial-vision-qc) |
| **02** | **Raspberry Pi 5 + Hailo-8L Edge CPS, Sensing & Identification System** | Raspberry Pi 5, Hailo-8L NPU, SPI PN532 NFC, Sense HAT v2 (I2C), Picamera2, OpenCV SfM | **30.01 FPS** real-time NPU detection, `1.5°C` hysteresis thermal state machine, SPI NFC UID polling & 42-view 3D SfM (`188` vertices) | [`raspberry-pi-cps/`](./raspberry-pi-cps/) |
| **03** | **Folding Frame & Fabric Production Line Digital Twin (FlexSim)** | FlexSim DES, Dual-ASRS Logistics, Stochastic Queueing, Bottleneck & Profit Analysis | **+69,942 shift net profit** (`61.68%` net margin) & **0% source blocking** across 7 stochastic workstations (`50,400 s` shift) | [`flexsim-digital-twin/`](./flexsim-digital-twin/) |

## Repository Structure

```text
smart-manufacturing-portfolio/
├── docs/                                # Static GitHub Pages site (pure HTML/CSS/SVG + verified figures)
│   ├── index.html                       # Built deterministically by build_showcase.py
│   └── assets/
│       ├── style.css
│       ├── vision/                      # Polar AOI pipeline strip, 800-casting confusion/sensitivity & sample outputs
│       ├── rpi/                         # Raspberry Pi 5 + Hailo-8L bench photos, 30.01 FPS output, NFC & 3D mesh
│       └── flexsim/                     # 3D FlexSim digital twin snapshot & 7-station utilization/profit chart
├── raspberry-pi-cps/
│   ├── src/                             # Sanitized Python hardware control, SPI NFC, QR/Barcode & 3D SfM scripts
│   └── tests/test_cps_logic.py          # Offline unit tests (hysteresis controller, LED matrix, PLY/Lowe ratio, ledger)
├── flexsim-digital-twin/
│   ├── station_parameters_and_utilization.csv
│   └── simulation_results_summary.json
└── build_showcase.py                    # Reproducible static showcase builder
```

## Reproducibility

Run the offline unit test suite (requires only `numpy`, standard library; runs on macOS/Linux without physical GPIO hardware) and rebuild the static site:

```bash
python3 raspberry-pi-cps/tests/test_cps_logic.py
python3 build_showcase.py
```

## Contact

- **Author:** Zhikang Xu
- **GitHub:** [@Coderplayer66](https://github.com/Coderplayer66)
- **LinkedIn:** [linkedin.com/in/zhikang-xu](https://www.linkedin.com/in/zhikang-xu)
- **Email:** [zhikangxu66@gmail.com](mailto:zhikangxu66@gmail.com)
