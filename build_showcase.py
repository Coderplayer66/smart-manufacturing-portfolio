"""Deterministic static HTML generator for the Smart Manufacturing, Hardware & Vision
Engineering Portfolio (docs/index.html).

Usage:
    python3 build_showcase.py
"""

from __future__ import annotations

import csv
import html
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
DOCS_DIR = REPO_ROOT / "docs"
VISION_CSV = DOCS_DIR / "assets" / "vision" / "sensitivity_800_heldout.csv"
FLEX_JSON = REPO_ROOT / "flexsim-digital-twin" / "simulation_results_summary.json"
FLEX_CSV = REPO_ROOT / "flexsim-digital-twin" / "station_parameters_and_utilization.csv"


def load_vision_rows() -> list[dict[str, str]]:
    with VISION_CSV.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_flexsim_data() -> tuple[dict, list[dict[str, str]]]:
    summary = json.loads(FLEX_JSON.read_text(encoding="utf-8"))
    with FLEX_CSV.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return summary, rows


def build_vision_table(rows: list[dict[str, str]]) -> str:
    body = []
    for r in rows:
        is_default = r["config_id"] == "C2_Balanced_Default"
        cls = ' class="highlight-row"' if is_default else ""
        tn, fp = int(r["tn"]), int(r["fp"])
        spec_pct = 100.0 * tn / (tn + fp) if (tn + fp) else 0.0
        body.append(
            f"<tr{cls}>"
            f"<td>{html.escape(r['configuration'])}</td>"
            f"<td class=\"num-right\">{int(r['tp'])}</td>"
            f"<td class=\"num-right\">{fp}</td>"
            f"<td class=\"num-right\">{tn}</td>"
            f"<td class=\"num-right\">{int(r['fn'])}</td>"
            f"<td class=\"num-right\">{float(r['accuracy_pct']):.2f}%</td>"
            f"<td class=\"num-right\">{float(r['precision_pct']):.2f}%</td>"
            f"<td class=\"num-right\">{float(r['recall_pct']):.2f}%</td>"
            f"<td class=\"num-right\">{spec_pct:.2f}%</td>"
            f"<td class=\"num-right\">{float(r['f1_pct']):.2f}%</td>"
            "</tr>"
        )
    return "\n".join(body)


def build_flexsim_table(rows: list[dict[str, str]]) -> str:
    body = []
    for r in rows:
        u = float(r["active_utilization_pct"])
        cls = ' class="highlight-row"' if u >= 65.0 else ""
        role_note = (
            "Primary upstream bottleneck (highest active share)"
            if r["station"] == "Painting"
            else (
                "Downstream convergence bottleneck"
                if r["station"] == "Final Assembly"
                else "Balanced capacity headroom (< 60% active)"
            )
        )
        body.append(
            f"<tr{cls}>"
            f"<td>{html.escape(r['station'])}</td>"
            f"<td>{html.escape(r['subsystem'])}</td>"
            f"<td><code>{html.escape(r['distribution_level3'])}</code></td>"
            f"<td class=\"num-right\">{int(r['level1_cost']):,} / {int(r['level2_cost']):,} / {int(r['level3_cost']):,}</td>"
            f"<td class=\"num-right\">Level {html.escape(r['selected_level'])}</td>"
            f"<td class=\"num-right\">{u:.2f}%</td>"
            f"<td>{role_note}</td>"
            "</tr>"
        )
    return "\n".join(body)


def render_html() -> str:
    vision_rows = load_vision_rows()
    flex_summary, flex_rows = load_flexsim_data()
    fin = flex_summary["financial_outcomes"]

    vision_tbody = build_vision_table(vision_rows)
    flex_tbody = build_flexsim_table(flex_rows)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Zhikang Xu | Smart Manufacturing, Edge AI &amp; Machine Vision Portfolio</title>
  <meta name="description" content="Engineering portfolio of Zhikang Xu: OpenCV &amp; DeepSeek AI Agent metal casting inspection (90.21% F1, 10.2 ms), Raspberry Pi 5 + Hailo-8L multi-bus edge NPU prototype (30.01 FPS baseline), and FlexSim 3D discrete-event production line simulation.">
  <meta property="og:title" content="Zhikang Xu | Smart Manufacturing, Edge AI &amp; Machine Vision Portfolio">
  <meta property="og:description" content="Deployable machine vision inspection, Raspberry Pi 5 + Hailo-8L edge AI sensing, and FlexSim 3D discrete-event production line optimization backed by 2.5 years of hardware NPI/DVT execution.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://coderplayer66.github.io/smart-manufacturing-portfolio/">
  <link rel="stylesheet" href="assets/style.css">
</head>
<body>
  <header class="topbar">
    <div class="container topbar-inner">
      <a class="brand" href="#top">
        <span>Zhikang Xu</span>
        <span class="brand-sub">Robotics, Hardware &amp; Smart Manufacturing Portfolio</span>
      </a>
      <nav class="nav-links" aria-label="Primary Navigation">
        <a href="#project-vision">01 Vision &amp; AI Agent</a>
        <a href="#project-rpi">02 Raspberry Pi 5 CPS</a>
        <a href="#project-flexsim">03 FlexSim DES Model</a>
        <a href="#industrial-foundation">Industrial NPI/DVT</a>
        <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio" target="_blank" rel="noopener">GitHub Repo</a>
        <a href="#contact">Contact</a>
      </nav>
    </div>
  </header>

  <main id="top">
    <!-- Hero Section -->
    <section class="hero">
      <div class="container">
        <span class="eyebrow">R&amp;D Engineering Portfolio &middot; Hardware, Vision &amp; Smart Manufacturing</span>
        <h1>Edge AI Sensing, Optical Defect Inspection &amp; Digital Production Line Optimization</h1>
        <p class="hero-lead">
          MSc student in Industrial Logistics Systems at The Hong Kong Polytechnic University (PolyU) with
          <strong>2.5 years of full-lifecycle mechanical NPI/DVT engineering</strong> across commercial DLP 3D printers
          (HeyGears) and injection molding machinery (Yizumi). Focused on bridging physical hardware, real-time computer vision,
          and discrete-event factory simulation with reproducible metrics.
        </p>

        <div class="capability-row" aria-label="Core Engineering Domains">
          <span class="cap-pill">Machine Vision &amp; LLM QA Agent (Python / OpenCV / DeepSeek)</span>
          <span class="cap-pill">Edge AI &amp; Embedded Sensing (Raspberry Pi 5 / Hailo-8L / SPI &amp; I2C)</span>
          <span class="cap-pill">Factory DES Modeling &amp; Hardware DVT (FlexSim / SolidWorks / Metrology)</span>
        </div>

        <div class="hero-actions">
          <a class="btn btn-primary" href="#project-vision">Explore 3 Engineering Case Studies</a>
          <a class="btn" href="https://github.com/Coderplayer66" target="_blank" rel="noopener">GitHub (@Coderplayer66)</a>
          <a class="btn" href="https://www.linkedin.com/in/zhikang-xu" target="_blank" rel="noopener">LinkedIn</a>
          <a class="btn" href="mailto:zhikangxu66@gmail.com">zhikangxu66@gmail.com</a>
        </div>

        <div class="kpi-grid" aria-label="Verified Engineering Metrics">
          <a class="kpi-card" href="#project-vision">
            <div class="kpi-val">90.21% F1 &middot; 10.2 ms</div>
            <div class="kpi-label">Metal Casting Polar AOI + AI Agent</div>
            <div class="kpi-meta">91.15% recall &amp; 86.88% accuracy on n=800 held-out 512&times;512 pump castings (CPU, Mar 2026)</div>
          </a>
          <a class="kpi-card" href="#project-rpi">
            <div class="kpi-val">30.01 FPS NPU Baseline</div>
            <div class="kpi-label">Raspberry Pi 5 + Hailo-8L CPS</div>
            <div class="kpi-meta">Model Zoo PCIe/CSI-2 throughput benchmark, SPI PN532 NFC isolation &amp; 1.5&deg;C hysteresis I2C control</div>
          </a>
          <a class="kpi-card" href="#project-flexsim">
            <div class="kpi-val">+{fin['simulated_operating_surplus']:,} Sim. Surplus</div>
            <div class="kpi-label">FlexSim 3D DES Factory Model</div>
            <div class="kpi-meta">{fin['model_operating_margin_pct']:.2f}% model margin (direct cost basis) &amp; 0% source blocking across 7 stations (50,400 s / 14-hr dual-shift)</div>
          </a>
          <a class="kpi-card" href="#industrial-foundation">
            <div class="kpi-val">2.5 Yrs &middot; 3 Launches</div>
            <div class="kpi-label">Industrial Hardware NPI &amp; DVT</div>
            <div class="kpi-meta">&gt;30% DLP build-plate flatness gain at HeyGears &amp; +25% modular BOM efficiency at Yizumi</div>
          </a>
        </div>
      </div>
    </section>

    <!-- 30-Second Quick Index -->
    <section class="overview-section" aria-labelledby="overview-heading">
      <div class="container">
        <div class="section-heading">
          <h2 id="overview-heading">Selected Engineering Projects</h2>
          <p>Every figure, hardware benchmark, and simulation ledger below links directly to source code and raw verification tables.</p>
        </div>
        <div class="overview-grid">
          <article class="overview-card">
            <div>
              <div class="project-index-tag">Project 01 &middot; Computer Vision &amp; AI Agent</div>
              <h3>Machine Vision QA &amp; DeepSeek AI Agent System for Metal Castings</h3>
              <p>Dual-center polar unwrap suppresses concentric lathe marks on machined pump impellers, paired with an automated LLM root-cause diagnosis memo and Streamlit UI.</p>
              <div class="tag-list">
                <span class="tag">Python</span>
                <span class="tag">OpenCV</span>
                <span class="tag">DeepSeek API</span>
                <span class="tag">Streamlit</span>
                <span class="tag">Pytest</span>
              </div>
            </div>
            <div class="card-links">
              <a href="#project-vision">Read Case Study &darr;</a>
              <a href="https://coderplayer66.github.io/industrial-vision-qc/" target="_blank" rel="noopener">Live Vision Showcase &nearr;</a>
              <a href="https://github.com/Coderplayer66/industrial-vision-qc" target="_blank" rel="noopener">Source Code &nearr;</a>
            </div>
          </article>

          <article class="overview-card">
            <div>
              <div class="project-index-tag">Project 02 &middot; Edge AI &amp; Embedded IoT (PolyU)</div>
              <h3>Raspberry Pi 5 + Hailo-8L Multi-Bus Sensing &amp; Edge NPU Prototype</h3>
              <p>Modular hardware validation covering Hailo-8L Model Zoo PCIe/CSI-2 throughput (30.01 FPS), SPI-isolated PN532 NFC tag tracking, Picamera2 QR/Barcode decoding, and hysteresis thermal control backed by mocked offline tests.</p>
              <div class="tag-list">
                <span class="tag">Raspberry Pi 5</span>
                <span class="tag">Hailo-8L NPU</span>
                <span class="tag">SPI / I2C / GPIO</span>
                <span class="tag">Sense HAT v2</span>
                <span class="tag">Pytest / Mock CI</span>
              </div>
            </div>
            <div class="card-links">
              <a href="#project-rpi">Read Case Study &darr;</a>
              <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/tree/main/raspberry-pi-cps/src" target="_blank" rel="noopener">Python Scripts &nearr;</a>
              <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/raspberry-pi-cps/tests/test_cps_logic.py" target="_blank" rel="noopener">Hardware-Agnostic Tests &nearr;</a>
            </div>
          </article>

          <article class="overview-card">
            <div>
              <div class="project-index-tag">Project 03 &middot; Discrete-Event Simulation (PolyU)</div>
              <h3>Folding Frame &amp; Fabric Production Line 3D DES Model in FlexSim</h3>
              <p>3D discrete-event simulation (digital-twin-ready architecture) of a 4-subsystem folding chair/frame factory with dual ASRS cranes, stochastic cycle-time modeling across 7 stations, and cost-capacity optimization.</p>
              <div class="tag-list">
                <span class="tag">FlexSim 3D DES</span>
                <span class="tag">Dual-ASRS Logistics</span>
                <span class="tag">Stochastic Queueing</span>
                <span class="tag">Bottleneck Analysis</span>
              </div>
            </div>
            <div class="card-links">
              <a href="#project-flexsim">Read Case Study &darr;</a>
              <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/flexsim-digital-twin/station_parameters_and_utilization.csv" target="_blank" rel="noopener">Station CSV &nearr;</a>
              <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/flexsim-digital-twin/simulation_results_summary.json" target="_blank" rel="noopener">Model Ledger JSON &nearr;</a>
            </div>
          </article>
        </div>
      </div>
    </section>

    <!-- ========================================================= -->
    <!-- CASE STUDY 01: MACHINE VISION QA & AI AGENT               -->
    <!-- ========================================================= -->
    <section id="project-vision" class="case-study" aria-labelledby="title-vision">
      <div class="container">
        <article class="case-shell">
          <header class="case-header">
            <div class="case-kicker">
              <span class="case-num">Case Study 01 &middot; Automated Optical Inspection &amp; LLM Agent</span>
              <span class="case-scope">Personal Engineering Project &middot; Verified Benchmark (As of Mar 2026)</span>
            </div>
            <h2 id="title-vision">Machine Vision QA &amp; AI Agent Analysis System for Metal Castings</h2>
            <div class="verdict-box">
              <strong>30-Second Engineering Summary:</strong> Built a rule-based polar-unwrap OpenCV inspection pipeline and DeepSeek V3 diagnostic agent evaluated on <strong>800 held-out 512&times;512 submersible pump impeller castings</strong> (531 defective, 269 OK). Under the balanced operating profile, the detector achieved <strong>86.88% accuracy, 91.15% defect recall, 89.30% precision, and 90.21% F1 at 10.2 ms per casting on a single CPU core</strong> without GPU dependencies.
            </div>
          </header>

          <div class="two-col">
            <div class="info-block">
              <h3>1. Manufacturing Problem &amp; Dataset Scope</h3>
              <p>
                Machined grey-iron pump impeller castings exhibit strong concentric lathe turning grooves and outer-chamfer specular reflections. Standard 2D Cartesian Canny edge detectors or global intensity thresholds misclassify normal turning texture as shrinkage cavities or blowholes, causing excessive false rejects on the shop floor.
              </p>
              <ul>
                <li><strong>Evaluation Dataset:</strong> Public industrial casting benchmark (Ravirajsinh Dabhi, pilot-plant submersible pump impellers, <code>512&times;512</code> 8-bit grayscale top-view imagery).</li>
                <li><strong>Strict Zero-Leakage Split:</strong> Parameters tuned solely on 300 calibration images; benchmarked once on an untouched <strong>800-image held-out test split</strong> (<code>def_front=531</code>, <code>ok_front=269</code>).</li>
              </ul>
            </div>
            <div class="info-block">
              <h3>2. Polar Unwrap Method &amp; AI Agent Workflow</h3>
              <p>
                Instead of training an opaque black-box CNN first, I exploited the rotational geometry of the casting to separate radial turning grooves from localized casting defects:
              </p>
              <ul>
                <li><strong>Dual-Center Polar Unwrap:</strong> Localizes outer rim and inner bore centers via Hough Circle transforms, unwrapping annular zones into <code>(&theta;, r)</code> coordinates where concentric lathe marks become flat horizontal bands.</li>
                <li><strong>Angular Median Residual &amp; Rim Notch Gate:</strong> Subtracts a 1D angular median background profile along <code>&theta;</code>, clusters localized pinholes/cracks via morphological closing, and runs a dedicated radial profile gate for outer-rim blowholes.</li>
                <li><strong>DeepSeek QA Agent:</strong> Converts structured defect geometry (zone, count, bounding-box area, radial depth) into an actionable foundry QA memo with root-cause hypotheses and disposition steps.</li>
              </ul>
            </div>
          </div>

          <div class="arch-box">
            <div class="arch-title">3. End-to-End Inspection &amp; AI Diagnosis Architecture</div>
            <div class="svg-wrap">
              <svg viewBox="0 0 960 128" role="img" aria-label="Vision and AI Agent pipeline from raw 512x512 casting image through Hough localization, polar unwrap, angular residual filtering, and DeepSeek V3 QA agent output">
                <rect x="8" y="20" width="142" height="86" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>
                <text x="79" y="48" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">1. Optical Input</text>
                <text x="79" y="67" text-anchor="middle" font-size="10.5" fill="#475569">512x512 Grayscale</text>
                <text x="79" y="83" text-anchor="middle" font-size="10.5" fill="#64748b">CLAHE Normalization</text>

                <line x1="150" y1="63" x2="174" y2="63" stroke="#0369a1" stroke-width="2"/>
                <polygon points="174,58 184,63 174,68" fill="#0369a1"/>

                <rect x="186" y="20" width="166" height="86" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>
                <text x="269" y="48" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">2. Dual-Center Unwrap</text>
                <text x="269" y="67" text-anchor="middle" font-size="10.5" fill="#475569">Hough Rim + Bore Fit</text>
                <text x="269" y="83" text-anchor="middle" font-size="10.5" fill="#64748b">Cartesian to Polar (&theta;, r)</text>

                <line x1="352" y1="63" x2="376" y2="63" stroke="#0369a1" stroke-width="2"/>
                <polygon points="376,58 386,63 376,68" fill="#0369a1"/>

                <rect x="388" y="20" width="178" height="86" rx="8" fill="#f0f9ff" stroke="#0284c7" stroke-width="1.6"/>
                <text x="477" y="48" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">3. Angular Residual AOI</text>
                <text x="477" y="67" text-anchor="middle" font-size="10.5" fill="#0369a1">1D Median Lathe Removal</text>
                <text x="477" y="83" text-anchor="middle" font-size="10.5" fill="#475569">+ Outer-Rim Notch Gate</text>

                <line x1="566" y1="63" x2="590" y2="63" stroke="#0369a1" stroke-width="2"/>
                <polygon points="590,58 600,63 590,68" fill="#0369a1"/>

                <rect x="602" y="20" width="164" height="86" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>
                <text x="684" y="48" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">4. Verdict &amp; Metrics</text>
                <text x="684" y="67" text-anchor="middle" font-size="10.5" fill="#475569">PASS / FAIL + BBoxes</text>
                <text x="684" y="83" text-anchor="middle" font-size="10.5" fill="#64748b">10.2 ms/img (Single CPU)</text>

                <line x1="766" y1="63" x2="790" y2="63" stroke="#b45309" stroke-width="2"/>
                <polygon points="790,58 800,63 790,68" fill="#b45309"/>

                <rect x="802" y="20" width="150" height="86" rx="8" fill="#fffbeb" stroke="#d97706" stroke-width="1.5"/>
                <text x="877" y="48" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">5. DeepSeek Agent</text>
                <text x="877" y="67" text-anchor="middle" font-size="10.5" fill="#b45309">Root-Cause QA Memo</text>
                <text x="877" y="83" text-anchor="middle" font-size="10.5" fill="#475569">Streamlit + JSON Batch</text>
              </svg>
            </div>
          </div>

          <div class="figure-block">
            <img src="assets/vision/fig1_real_casting_aoi_pipeline.png" alt="Four-stage OpenCV polar unwrap inspection strip on defective pump casting cast_def_0_4026.jpeg" loading="lazy">
            <div class="fig-caption">
              <strong>What this tells you:</strong> Unwrapping <code>cast_def_0_4026.jpeg</code> into polar space aligns normal machining marks horizontally so 1D angular median subtraction strips them cleanly while isolating 4 true casting defects (pinhole + rim cavities) mapped back to Cartesian bounding boxes.
            </div>
          </div>

          <div class="gallery-3" aria-label="Sample PASS and FAIL real casting detections">
            <figure class="gallery-card contain-img">
              <img src="assets/vision/cast_ok_0_661_result.jpg" alt="OK casting sample cast_ok_0_661 classified as PASS with concentric turning grooves ignored" loading="lazy">
              <figcaption><strong>Clean Casting (PASS):</strong> <code>cast_ok_0_661</code> &mdash; High-contrast concentric machining rings suppressed with zero false bounding boxes.</figcaption>
            </figure>
            <figure class="gallery-card contain-img">
              <img src="assets/vision/cast_def_0_4971_result.jpg" alt="Defective casting cast_def_0_4971 classified as FAIL with outer rim blowhole localized" loading="lazy">
              <figcaption><strong>Rim Cavity (FAIL):</strong> <code>cast_def_0_4971</code> &mdash; Dedicated outer-rim radial notch detector captures boundary blowhole deformity.</figcaption>
            </figure>
            <figure class="gallery-card contain-img">
              <img src="assets/vision/cast_def_0_4708_result.jpg" alt="Defective casting cast_def_0_4708 classified as FAIL with flange surface pinholes localized" loading="lazy">
              <figcaption><strong>Flange Pinholes (FAIL):</strong> <code>cast_def_0_4708</code> &mdash; Multi-point gas porosity clusters localized on the machined annular face.</figcaption>
            </figure>
          </div>

          <div class="figure-block">
            <img src="assets/vision/fig2_casting_sensitivity_and_confusion.png" alt="800-image held-out confusion matrix and 5-configuration operating threshold sensitivity and rim ablation chart" loading="lazy">
            <div class="fig-caption">
              <strong>What this tells you:</strong> Across 800 held-out castings, the balanced profile (<code>C2</code>) captures 484 of 531 defective parts (<code>91.15%</code> recall). Ablating the dedicated outer-rim notch gate (<code>A1</code>) raises specificity to <code>95.54%</code> but drops recall by <strong>13.37 percentage points</strong> (to <code>77.78%</code>), confirming that flange-interior filtering alone misses boundary mold-damage defects.
            </div>
          </div>

          <div class="table-wrap">
            <table aria-label="800-Image Held-Out Threshold Sensitivity and Ablation Table">
              <thead>
                <tr>
                  <th>Operating Profile (n = 800 Held-Out)</th>
                  <th class="num-right">TP</th>
                  <th class="num-right">FP</th>
                  <th class="num-right">TN</th>
                  <th class="num-right">FN</th>
                  <th class="num-right">Accuracy</th>
                  <th class="num-right">Precision</th>
                  <th class="num-right">Recall</th>
                  <th class="num-right">Specificity</th>
                  <th class="num-right">F1 Score</th>
                </tr>
              </thead>
              <tbody>
                {vision_tbody}
              </tbody>
            </table>
          </div>

          <div class="memo-card">
            <div class="memo-header">
              <span>Structured DeepSeek AI Agent QA Diagnostic Output (Sample FAIL Payload)</span>
              <span>Input: OpenCV JSON Telemetry &rarr; Output: Foundry Action Memo</span>
            </div>
            <div class="memo-grid">
              <div class="memo-item">
                <strong>1. Defect Classification &amp; Zone</strong>
                4 localized anomalies detected on annular flange &amp; outer rim (max cluster area <code>184 px&sup2;</code>, radial offset <code>r/R = 0.89</code>); classified as subsurface gas porosity + rim mold-sand erosion.
              </div>
              <div class="memo-item">
                <strong>2. Foundry Process Check</strong>
                Inspect green-sand moisture content (&lt;3.8% target), core venting permeability, and pouring temperature stability to mitigate trapped gas evolution during solidification.
              </div>
              <div class="memo-item">
                <strong>3. Disposition Recommendation</strong>
                Quarantine batch lot for dynamic-balance &amp; pressure-seal verification; reject castings with rim notch depth exceeding machining allowance (<code>&gt;0.8 mm</code>).
              </div>
            </div>
          </div>

          <div class="limit-box">
            <strong>Engineering Limitations &amp; Next Iteration:</strong> False-positive rate on clean castings is <code>21.56%</code> (58 / 269 OK parts), driven primarily by asymmetric chamfer glare mimicking shallow rim notches, while 47 hairline internal cracks (&lt;2 px width) fell below the morphological noise floor. Next iteration pairs this fast <code>10.2 ms</code> polar ROI proposer with a lightweight MobileNetV3 / ONNX patch classifier for two-stage edge verification.
          </div>

          <footer class="case-footer">
            <div class="repro-inline">
              <strong>Reproduce:</strong> <code>git clone https://github.com/Coderplayer66/industrial-vision-qc.git &amp;&amp; pytest -q</code>
            </div>
            <div class="card-links" style="border:none;padding:0;">
              <a class="btn btn-primary" href="https://coderplayer66.github.io/industrial-vision-qc/" target="_blank" rel="noopener">Open Live Vision Showcase &nearr;</a>
              <a class="btn" href="https://github.com/Coderplayer66/industrial-vision-qc" target="_blank" rel="noopener">View Repository &nearr;</a>
            </div>
          </footer>
        </article>
      </div>
    </section>

    <!-- ========================================================= -->
    <!-- CASE STUDY 02: RASPBERRY PI 5 + HAILO-8L EDGE CPS         -->
    <!-- ========================================================= -->
    <section id="project-rpi" class="case-study" aria-labelledby="title-rpi">
      <div class="container">
        <article class="case-shell">
          <header class="case-header">
            <div class="case-kicker">
              <span class="case-num">Case Study 02 &middot; Edge AI, Embedded Buses &amp; Multi-Sensor CPS</span>
              <span class="case-scope">PolyU Smart Manufacturing R&amp;D Prototype &middot; Hardware-Verified (2026)</span>
            </div>
            <h2 id="title-rpi">Raspberry Pi 5 + Hailo-8L Multi-Bus Sensing &amp; Edge NPU Prototype</h2>
            <div class="verdict-box">
              <strong>30-Second Engineering Summary:</strong> Validated multi-bus physical coexistence and edge-AI pipeline throughput on <strong>Raspberry Pi 5 (ARM64 Linux, Python 3.12)</strong> across modular Python subsystems: a <strong>PCIe Hailo-8L AI HAT+ NPU</strong> (benchmarking <strong>30.01 FPS</strong> detection and <strong>20.00 FPS</strong> instance segmentation using pre-compiled Hailo Model Zoo <code>.hef</code> models), an <strong>SPI-isolated Waveshare PN532 13.56 MHz NFC reader</strong>, <strong>1280&times;960 Picamera2 QR/Barcode decoding</strong>, and a <strong>4-tier hysteresis thermal controller</strong> on Sense HAT v2 verified via hardware-agnostic Pytest mocks.
            </div>
          </header>

          <div class="two-col">
            <div class="info-block">
              <h3>1. Engineering Objective &amp; Hardware Constraints</h3>
              <p>
                Shop-floor cyber-physical nodes require local item identification, reliable environmental alerting, and low-latency visual perception on a single low-power single-board computer without suffering peripheral bus contention across stacked HAT modules.
              </p>
              <ul>
                <li><strong>Baseline Edge NPU Pipeline Throughput:</strong> Evaluated Raspberry Pi 5 + Hailo-8L AI HAT+ over single-lane PCIe with pre-compiled Hailo Model Zoo models to measure real-time MIPI CSI-2 offloading capacity off the Cortex-A76 CPU.</li>
                <li><strong>Multi-Bus Subsystem Validation &amp; Bus-Contention Isolation:</strong> Validated each sensing and identification peripheral as an independent Python subsystem on a shared 40-pin GPIO + PCIe + CSI-2 hardware stack, isolating physical bus conflicts between I2C environmental polling and 13.56 MHz NFC polling.</li>
              </ul>
            </div>
            <div class="info-block">
              <h3>2. Key Hardware Debugging, Control &amp; Testing Decisions</h3>
              <ul>
                <li><strong>Resolving NFC I2C Dropouts via SPI Re-Jumpering:</strong> Initial PN532 tests over I2C exhibited intermittent read timeouts due to I2C clock-stretching sensitivity when sharing the bus. Re-configuring the Waveshare DIP switches to <strong>4-wire SPI (<code>CS=GPIO 4, Reset=GPIO 20</code>)</strong> isolated NFC traffic from I2C1 and delivered deterministic <code>0.5 s</code> UID polling.</li>
                <li><strong>1.5&deg;C Hysteresis Anti-Chatter Controller:</strong> Sense HAT PCB self-heating causes raw readings to hover near static thresholds. Implemented an asymmetric <code>1.5&deg;C</code> cooldown deadband (<code>30.0&deg;C</code> escalation to <code>CAUTION</code>, <code>&lt;28.5&deg;C</code> de-escalation to <code>NORMAL</code>) driving an 8&times;8 RGB LED bar-graph and CSV event logger.</li>
                <li><strong>Hardware-Agnostic Testing (Mocked Sensors + Pytest):</strong> Decoupled control and framebuffer logic from physical Sense HAT imports so automated <code>pytest</code> suites verify all four alarm tiers, zero-chatter stability under simulated deadband noise sweeps, and mocked <code>SenseHat.set_pixels()</code> calls on any host without physical GPIO hardware.</li>
              </ul>
            </div>
          </div>

          <div class="arch-box">
            <div class="arch-title">3. Multi-Bus Subsystem Topology &amp; Bus-Contention Isolation (Raspberry Pi 5 Host)</div>
            <div class="svg-wrap">
              <svg viewBox="0 0 960 190" role="img" aria-label="Raspberry Pi 5 multi-bus subsystem topology isolating PCIe Hailo-8L NPU, MIPI CSI-2 Camera V2, SPI0 PN532 NFC HAT, and I2C1 Sense HAT v2">
                <!-- Center Host -->
                <rect x="355" y="42" width="250" height="106" rx="10" fill="#0f172a" stroke="#0f172a"/>
                <text x="480" y="74" text-anchor="middle" font-size="13.5" font-weight="700" fill="#ffffff">Raspberry Pi 5 (ARM64)</text>
                <text x="480" y="95" text-anchor="middle" font-size="11" fill="#bae6fd">Python 3.12 &middot; RP1 I/O Controller</text>
                <text x="480" y="114" text-anchor="middle" font-size="10.5" fill="#cbd5e1">Modular Subsystems &middot; Hysteresis FSM</text>
                <text x="480" y="132" text-anchor="middle" font-size="10.5" fill="#94a3b8">Hardware-Agnostic Pytest / Mock CI</text>

                <!-- Top Left: PCIe Hailo-8L -->
                <rect x="16" y="16" width="246" height="68" rx="8" fill="#f0f9ff" stroke="#0284c7" stroke-width="1.6"/>
                <text x="139" y="41" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">Hailo-8L AI HAT+ (Edge NPU)</text>
                <text x="139" y="59" text-anchor="middle" font-size="10.5" fill="#0369a1">Model Zoo (.hef): 30.01 / 20.00 FPS</text>
                <text x="139" y="74" text-anchor="middle" font-size="10" fill="#475569">PCIe Offload Throughput Baseline</text>
                <line x1="262" y1="54" x2="355" y2="74" stroke="#0284c7" stroke-width="2"/>
                <text x="308" y="54" text-anchor="middle" font-size="10" font-weight="700" fill="#0369a1">PCIe Bus</text>

                <!-- Bottom Left: MIPI CSI-2 Camera -->
                <rect x="16" y="106" width="246" height="68" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>
                <text x="139" y="131" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">Camera Module V2 (IMX219)</text>
                <text x="139" y="149" text-anchor="middle" font-size="10.5" fill="#475569">1280&times;960 QR / Code-128 (pyzbar)</text>
                <text x="139" y="164" text-anchor="middle" font-size="10" fill="#64748b">Live Video Feed for Hailo-8L NPU</text>
                <line x1="262" y1="138" x2="355" y2="116" stroke="#475569" stroke-width="2"/>
                <text x="308" y="142" text-anchor="middle" font-size="10" font-weight="700" fill="#475569">MIPI CSI-2</text>

                <!-- Top Right: SPI PN532 NFC -->
                <rect x="698" y="16" width="246" height="68" rx="8" fill="#fffbeb" stroke="#d97706" stroke-width="1.5"/>
                <text x="821" y="41" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">Waveshare PN532 NFC HAT</text>
                <text x="821" y="59" text-anchor="middle" font-size="10.5" fill="#b45309">13.56 MHz ISO14443A UID Polling</text>
                <text x="821" y="74" text-anchor="middle" font-size="10" fill="#475569">Isolated SPI: CS=GPIO 4 &middot; RST=GPIO 20</text>
                <line x1="605" y1="74" x2="698" y2="54" stroke="#d97706" stroke-width="2"/>
                <text x="651" y="54" text-anchor="middle" font-size="10" font-weight="700" fill="#b45309">4-Wire SPI0</text>

                <!-- Bottom Right: I2C Sense HAT -->
                <rect x="698" y="106" width="246" height="68" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>
                <text x="821" y="131" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">Sense HAT v2 + GPIO 17</text>
                <text x="821" y="149" text-anchor="middle" font-size="10.5" fill="#475569">HTS221 &middot; LPS25H &middot; 9-DoF IMU &middot; Color</text>
                <text x="821" y="164" text-anchor="middle" font-size="10" fill="#64748b">ATTINY88 8&times;8 RGB LED Matrix</text>
                <line x1="605" y1="116" x2="698" y2="138" stroke="#475569" stroke-width="2"/>
                <text x="651" y="142" text-anchor="middle" font-size="10" font-weight="700" fill="#475569">I2C1 (GPIO 2/3)</text>
              </svg>
            </div>
          </div>

          <div class="gallery-2" aria-label="Raspberry Pi 5 Hardware Bench and Live Hailo-8L NPU Inference">
            <figure class="gallery-card">
              <img src="assets/rpi/rpi_hailo_bench.jpg" alt="Physical bench setup showing Raspberry Pi 5 with Hailo-8L AI HAT+, Sony IMX219 Camera V2, Sense HAT v2, and 13.56 MHz NFC tag" loading="lazy">
              <figcaption><strong>What this tells you (Physical Bench Coexistence):</strong> Raspberry Pi 5 bench mounting the <code>HAILO-8L</code> PCIe AI HAT+ and CSI-2 Camera Module V2 alongside the Sense HAT v2 8&times;8 LED matrix and 13.56 MHz RFID/NFC transponder.</figcaption>
            </figure>
            <figure class="gallery-card">
              <img src="assets/rpi/rpi_hailo_detection_30fps.jpg" alt="Live Raspberry Pi 5 camera feed running pre-compiled Hailo Model Zoo object detection at 30.01 FPS on Hailo-8L NPU" loading="lazy">
              <figcaption><strong>What this tells you (Baseline NPU Pipeline Throughput):</strong> Live CSI-2 stream (<code>1640&times;1232</code> raw sensor mode) benchmarking pre-compiled Hailo Model Zoo (<code>.hef</code>) object detection at <strong>30.01 FPS</strong> (frame <code>#822</code>) on <code>Hailo device: HAILO8L</code>.</figcaption>
            </figure>
          </div>

          <div class="gallery-3" aria-label="NFC SPI Hardware, UID Terminal Output, and Sense HAT v2 LED Matrix Peripheral">
            <figure class="gallery-card">
              <img src="assets/rpi/rpi_pn532_hat.jpg" alt="Waveshare PN532 NFC HAT stacked on Raspberry Pi 5 configured for SPI communication via onboard DIP switches" loading="lazy">
              <figcaption><strong>SPI Bus Contention Isolation:</strong> Waveshare PN532 NFC HAT DIP switches &amp; jumper block re-configured to 4-wire SPI (<code>CS=GPIO 4, RST=GPIO 20</code>) to eliminate I2C clock-stretching timeouts.</figcaption>
            </figure>
            <figure class="gallery-card">
              <img src="assets/rpi/rpi_nfc_uid_terminal.png" alt="Terminal output showing continuous 13.56 MHz NFC tag UID reads 0x2b 0x75 0x5a 0xe6 and 0x3e 0x98 0xaf 0x3" loading="lazy">
              <figcaption><strong>Deterministic UID Acquisition:</strong> Continuous passive-target switching between multiple 13.56 MHz cards (<code>0x2b:75:5a:e6</code> &amp; <code>0x3e:98:af:03</code>) over SPI0 with zero bus lockups.</figcaption>
            </figure>
            <figure class="gallery-card">
              <img src="assets/rpi/rpi_sensehat_v2.jpg" alt="Raspberry Pi Sense HAT v2 PCB mounted on 40-pin header showing environmental sensors and 8x8 RGB LED matrix" loading="lazy">
              <figcaption><strong>Sense HAT v2 I2C Peripheral:</strong> Onboard <code>HTS221</code>/<code>LPS25H</code>/9-DoF IMU sensors and <code>ATTINY88</code> 8&times;8 RGB LED matrix driven by the <code>1.5&deg;C</code> hysteresis thermal alert controller.</figcaption>
            </figure>
          </div>

          <div class="table-wrap">
            <table aria-label="Raspberry Pi 5 CPS Subsystems Verification Summary">
              <thead>
                <tr>
                  <th>Subsystem Module</th>
                  <th>Hardware / Test Interface</th>
                  <th>Core Logic / Benchmark Scope</th>
                  <th>Verified Metric / Output</th>
                  <th>Repository Script</th>
                </tr>
              </thead>
              <tbody>
                <tr class="highlight-row">
                  <td>Edge NPU Pipeline Throughput Baseline</td>
                  <td>PCIe + MIPI CSI-2 (<code>HAILO8L</code> + <code>IMX219</code>)</td>
                  <td>Pre-compiled Hailo Model Zoo (<code>.hef</code>) detection &amp; instance segmentation</td>
                  <td><strong>30.01 FPS</strong> detection &middot; <strong>20.00 FPS</strong> segmentation</td>
                  <td><code>rpi-hailo-pipeline</code></td>
                </tr>
                <tr>
                  <td>Hysteresis Thermal Alert Controller</td>
                  <td>I2C1 (<code>GPIO 2/3</code> &rarr; <code>HTS221</code> + <code>ATTINY88</code>)</td>
                  <td>4-tier state machine (<code>30/35/40&deg;C</code>) with <strong>1.5&deg;C cooldown deadband</strong></td>
                  <td>64-pixel bar-graph + 1.0 s / 0.25 s blink + CSV log</td>
                  <td><code>sensehat_hysteresis_monitor.py</code></td>
                </tr>
                <tr>
                  <td>Industrial NFC Tag Identification</td>
                  <td>SPI0 (<code>CS=GPIO 4, RST=GPIO 20</code>)</td>
                  <td>ISO14443A passive target polling after I2C-to-SPI bus migration</td>
                  <td><code>0.5 s</code> polling timeout, multi-card hex UID stream</td>
                  <td><code>pn532_spi_uid_reader.py</code></td>
                </tr>
                <tr>
                  <td>Optical QR &amp; Barcode Scanner</td>
                  <td>MIPI CSI-2 (<code>Picamera2</code>)</td>
                  <td><code>1280&times;960</code> frame capture + <code>pyzbar</code> + session deduplication</td>
                  <td>QR &amp; Code-128 payload + bounding-box image archive</td>
                  <td><code>camera_qr_barcode_scanner.py</code></td>
                </tr>
                <tr>
                  <td>Multi-Sensor Telemetry Logger</td>
                  <td>I2C1 (<code>Sense HAT v2</code>)</td>
                  <td><code>0.5 Hz</code> synchronous environmental, 9-DoF IMU &amp; RGBC color capture</td>
                  <td>18-column timestamped CSV dataset (<code>200 s</code> window)</td>
                  <td><code>sensehat_telemetry_logger.py</code></td>
                </tr>
                <tr>
                  <td>Hardware-Agnostic Control Test Suite</td>
                  <td>Offline Host (<code>pytest</code> + <code>unittest.mock</code>)</td>
                  <td>Mocked sensor stream verifying deadband boundaries, 0-chatter noise sweep &amp; LED matrix</td>
                  <td>All offline checks pass with zero physical GPIO dependencies</td>
                  <td><code>tests/test_cps_logic.py</code></td>
                </tr>
              </tbody>
            </table>
          </div>

          <div class="limit-box">
            <strong>Engineering Trade-offs &amp; Known Limitations:</strong>
            <ul style="margin:0.45rem 0 0;padding-left:1.15rem;">
              <li><strong>Thermal Coupling Bias (Sense HAT Self-Heating):</strong> Because the Sense HAT stacks directly above the Raspberry Pi 5 SoC and Hailo-8L NPU, raw temperature readings are elevated by PCB self-heating. The <code>1.5&deg;C</code> hysteresis state machine (<code>30.0&deg;C</code> alarm / <code>28.5&deg;C</code> clear) validates anti-chatter control logic rather than calibrated ambient metrology; production deployment requires physical thermal isolation via a ribbon cable or a CPU-temperature compensation model.</li>
              <li><strong>NPU Benchmark Scope &amp; Middleware Roadmap:</strong> The <code>30.01 FPS</code> detection and <code>20.00 FPS</code> instance segmentation figures represent hardware pipeline throughput baselines using pre-compiled Hailo Model Zoo (<code>.hef</code>) models over live MIPI CSI-2 streams. Deploying custom industrial defect models requires an additional ONNX &rarr; INT8 quantization and Hailo Dataflow Compiler (DFC) workflow with accuracy-drop validation, and production-scale multi-subsystem orchestration would migrate these modular Python scripts onto <strong>ROS 2</strong> for asynchronous node decoupling.</li>
            </ul>
          </div>

          <footer class="case-footer">
            <div class="repro-inline">
              <strong>Hardware-Agnostic Verification:</strong> <code>python3 -m unittest -v raspberry-pi-cps/tests/test_cps_logic.py</code> (pytest-compatible, 0 external/GPIO deps)
            </div>
            <div class="card-links" style="border:none;padding:0;">
              <a class="btn btn-primary" href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/tree/main/raspberry-pi-cps/src" target="_blank" rel="noopener">Browse Python Hardware Scripts &nearr;</a>
              <a class="btn" href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/raspberry-pi-cps/tests/test_cps_logic.py" target="_blank" rel="noopener">View Hardware-Agnostic Tests &nearr;</a>
            </div>
          </footer>
        </article>
      </div>
    </section>

    <!-- ========================================================= -->
    <!-- CASE STUDY 03: FLEXSIM 3D DES FACTORY MODEL               -->
    <!-- ========================================================= -->
    <section id="project-flexsim" class="case-study" aria-labelledby="title-flexsim">
      <div class="container">
        <article class="case-shell">
          <header class="case-header">
            <div class="case-kicker">
              <span class="case-num">Case Study 03 &middot; 3D Discrete-Event Simulation (DES) &amp; Bottleneck Optimization</span>
              <span class="case-scope">PolyU Industrial Engineering Simulation &middot; 50,400 s (14-Hr Dual-Shift Window)</span>
            </div>
            <h2 id="title-flexsim">Folding Chair / Frame Production Line 3D DES &amp; Digital-Twin-Ready Factory Model in FlexSim</h2>
            <div class="verdict-box">
              <strong>30-Second Engineering Summary:</strong> Built and optimized a 3D discrete-event simulation (<strong>DES</strong>) model with a digital-twin-ready telemetry layer in <strong>FlexSim</strong> covering tubular metal frame fabrication, fabric cutting/sewing, dual-ASRS automated rack retrieval, and operator-dispatched final assembly across a <strong>50,400 s (14-hr dual-shift operating window, 08:00&ndash;22:00)</strong>. Upgrading ASRS logistics and workstation tiers eliminated upstream blocking (<strong>100.00% productive state across all 3 material sources</strong>) and achieved <strong>+{fin['simulated_operating_surplus']:,} simulation currency units in operating surplus ({fin['model_operating_margin_pct']:.2f}% model margin on {fin['gross_revenue']:,} gross revenue, direct tier &amp; variable cost basis)</strong>.
            </div>
          </header>

          <div class="two-col">
            <div class="info-block">
              <h3>1. Production Line Architecture &amp; Bottleneck Problem</h3>
              <p>
                Folding frame-and-fabric products (folding chairs and collapsible utility frames) require tight synchronization across three heterogeneous material streams converging at final assembly:
              </p>
              <ul>
                <li><strong>Line A (Tubular Metal Frame):</strong> Raw steel tubing (<code>Source 1</code>) &rarr; robotic <code>Tube Cutting</code> &rarr; robotic <code>Welding</code> &rarr; operator-tended <code>Painting</code> &rarr; <code>Drying Rack</code>.</li>
                <li><strong>Line B (Sewn Fabric Assembly):</strong> Textile roll input (<code>Source 2</code>) &rarr; <code>Fabric Cutting</code> &rarr; <code>Sewing</code>.</li>
                <li><strong>ASRS Purchased Hardware &amp; Line C Assembly:</strong> Hubs and fasteners (<code>Source 3</code>) stored in high-bay racks feeding <code>Pre-Assembly</code> and 5-operator <code>Final Assembly</code>. Under baseline single-crane logistics, retrieval latency starved downstream assembly and backed up upstream queues.</li>
              </ul>
            </div>
            <div class="info-block">
              <h3>2. Logistics &amp; Parameter Optimization Strategy</h3>
              <ul>
                <li><strong>Dual Rack-Dedicated ASRS Vehicles:</strong> Expanded automated storage retrieval from 1 shared vehicle to <strong>2 dedicated ASRS cranes</strong> (1 per rack aisle) tuned to <code>v_max = 4.0 m/s</code> and <code>a = 3.0 m/s&sup2;</code>.</li>
                <li><strong>Decoupling Buffer Allocation:</strong> Raised global buffer queues to capacity <code>50</code> while doubling rack-front staging buffers (<code>Queue_Hubs</code>, <code>Queue_Hardware</code>) to <strong>capacity <code>100</code></strong> to absorb stochastic arrival bursts (<code>pareto</code> and <code>exponential</code> inter-arrivals).</li>
                <li><strong>3-Tier Capital vs. Throughput Trade-Off:</strong> Parameterized all 7 processing stations across Performance Levels 1&ndash;3 (trading fixed equipment investment against cycle-time distribution compression) and evaluated shift-wide P&amp;L.</li>
              </ul>
            </div>
          </div>

          <div class="arch-box">
            <div class="arch-title">3. Four-Subsystem Convergent Material Flow &amp; Buffer Topology</div>
            <div class="svg-wrap">
              <svg viewBox="0 0 960 212" role="img" aria-label="FlexSim four-subsystem folding frame and fabric production line topology converging into Pre-Assembly and Final Assembly">
                <!-- Line A -->
                <rect x="14" y="14" width="132" height="50" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.4"/>
                <text x="80" y="36" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">Source 1 (Tubes)</text>
                <text x="80" y="52" text-anchor="middle" font-size="9.5" fill="#0369a1">lognormal2 &middot; 100% Prod.</text>

                <line x1="146" y1="39" x2="170" y2="39" stroke="#475569" stroke-width="1.8"/>
                <rect x="170" y="14" width="132" height="50" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.4"/>
                <text x="236" y="36" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">Cut &rarr; Weld</text>
                <text x="236" y="52" text-anchor="middle" font-size="9.5" fill="#475569">41.11% &middot; 29.45% Active</text>

                <line x1="302" y1="39" x2="326" y2="39" stroke="#d97706" stroke-width="1.8"/>
                <rect x="326" y="14" width="154" height="50" rx="6" fill="#fffbeb" stroke="#d97706" stroke-width="1.6"/>
                <text x="403" y="36" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">Painting + Dry Rack</text>
                <text x="403" y="52" text-anchor="middle" font-size="9.5" font-weight="700" fill="#b45309">78.34% Active (Peak)</text>

                <!-- Line B -->
                <rect x="14" y="82" width="132" height="50" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.4"/>
                <text x="80" y="104" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">Source 2 (Fabric)</text>
                <text x="80" y="120" text-anchor="middle" font-size="9.5" fill="#0369a1">pareto(20,20) &middot; 100%</text>

                <line x1="146" y1="107" x2="170" y2="107" stroke="#475569" stroke-width="1.8"/>
                <rect x="170" y="82" width="150" height="50" rx="6" fill="#f0f9ff" stroke="#0284c7" stroke-width="1.4"/>
                <text x="245" y="104" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">Fabric Cutting</text>
                <text x="245" y="120" text-anchor="middle" font-size="9.5" fill="#0369a1">55.00% Active</text>

                <line x1="320" y1="107" x2="346" y2="107" stroke="#475569" stroke-width="1.8"/>
                <rect x="346" y="82" width="134" height="50" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.4"/>
                <text x="413" y="104" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">Sewing Station</text>
                <text x="413" y="120" text-anchor="middle" font-size="9.5" fill="#475569">poisson(8) &middot; 38.00%</text>

                <!-- Line ASRS -->
                <rect x="14" y="150" width="132" height="50" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.4"/>
                <text x="80" y="172" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">Source 3 (Parts)</text>
                <text x="80" y="188" text-anchor="middle" font-size="9.5" fill="#0369a1">exponential(21) &middot; 100%</text>

                <line x1="146" y1="175" x2="170" y2="175" stroke="#0284c7" stroke-width="1.8"/>
                <rect x="170" y="150" width="310" height="50" rx="6" fill="#f0f9ff" stroke="#0284c7" stroke-width="1.5"/>
                <text x="325" y="172" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">Dual High-Bay Racks + 2 Dedicated ASRS Cranes</text>
                <text x="325" y="188" text-anchor="middle" font-size="9.5" fill="#0369a1">4.0 m/s, 3.0 m/s&sup2; &middot; Rack Staging Queues Cap = 100</text>

                <!-- Convergence into Line C -->
                <line x1="480" y1="39" x2="544" y2="96" stroke="#475569" stroke-width="1.8"/>
                <line x1="480" y1="107" x2="544" y2="107" stroke="#475569" stroke-width="1.8"/>
                <line x1="480" y1="175" x2="544" y2="118" stroke="#0284c7" stroke-width="1.8"/>

                <rect x="544" y="76" width="156" height="62" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>
                <text x="622" y="102" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0f172a">Pre-Assembly</text>
                <text x="622" y="120" text-anchor="middle" font-size="10" fill="#475569">normal(9,2) &middot; 43.80% Active</text>

                <line x1="700" y1="107" x2="730" y2="107" stroke="#d97706" stroke-width="2"/>
                <polygon points="730,102 740,107 730,112" fill="#d97706"/>

                <rect x="742" y="64" width="204" height="86" rx="8" fill="#0f172a" stroke="#0f172a"/>
                <text x="844" y="92" text-anchor="middle" font-size="12" font-weight="700" fill="#ffffff">Final Assembly + 5 Operators</text>
                <text x="844" y="111" text-anchor="middle" font-size="10.5" fill="#fcd34d">67.86% Active &middot; Dispatcher1</text>
                <text x="844" y="130" text-anchor="middle" font-size="10.5" fill="#bae6fd">Sim. Surplus: +{fin['simulated_operating_surplus']:,} units ({fin['model_operating_margin_pct']:.2f}%)</text>
              </svg>
            </div>
          </div>

          <div class="figure-block">
            <img src="assets/flexsim/flexsim_3d_digital_twin.png" alt="FlexSim 3D discrete-event simulation view at 50,400 seconds showing dual ASRS racks, 100% productive state across Source 1 to 3, and 7-machine state bars" loading="lazy">
            <div class="fig-caption">
              <strong>What this tells you (3D DES Layout &amp; State Telemetry):</strong> End-of-window snapshot at <code>t = 50,400 s</code> (<code>14-hr dual-shift window, 08:00&ndash;22:00</code>) with all 7 machines set to Performance Level 3. <code>State Bar 1</code> confirms <strong>100.00% productive state across Source 1, Source 2, and Source 3</strong> (zero upstream blocking), while the lower <code>State Bar</code> breaks down processing, collecting, idle, and transport-wait shares per workstation.
            </div>
          </div>

          <div class="figure-block">
            <img src="assets/flexsim/fig2_flexsim_utilization_profit.png" alt="Two-panel chart showing 7-workstation active utilization percentages and 14-hour model economic outcome of +69,942 simulation currency units" loading="lazy">
            <div class="fig-caption">
              <strong>What this tells you (Capacity &amp; Model Economic Ledger):</strong> <code>Painting</code> (<code>78.34%</code>) and <code>Final Assembly</code> (<code>67.86%</code>) govern line throughput, whereas <code>Welding</code> (<code>29.45%</code>) and <code>Sewing</code> (<code>38.00%</code>) retain substantial surge capacity. Gross model revenue of <code>{fin['gross_revenue']:,}</code> minus parameterized machine-tier fixed costs (<code>{fin['fixed_cost']:,}</code>) and variable material costs (<code>{fin['variable_cost']:,}</code>) yields <strong>+{fin['simulated_operating_surplus']:,} simulation currency units in operating surplus ({fin['model_operating_margin_pct']:.2f}% model margin, direct cost basis)</strong>.
            </div>
          </div>

          <div class="table-wrap">
            <table aria-label="FlexSim 7-Workstation Stochastic Parameters, Investment Tiers, and Utilization">
              <thead>
                <tr>
                  <th>Workstation</th>
                  <th>Subsystem</th>
                  <th>Stochastic Processing Time (s)</th>
                  <th class="num-right">Tier Cost (L1 / L2 / L3)</th>
                  <th class="num-right">Selected Tier</th>
                  <th class="num-right">Active Share</th>
                  <th>Capacity Diagnostic</th>
                </tr>
              </thead>
              <tbody>
                {flex_tbody}
              </tbody>
            </table>
          </div>

          <div class="limit-box">
            <strong>Modeling Assumptions &amp; Scope:</strong>
            <ul style="margin:0.45rem 0 0;padding-left:1.15rem;">
              <li><strong>Offline DES &amp; Financial Basis:</strong> This model runs as an offline stochastic discrete-event simulation with standardized CSV/JSON outputs (digital-twin-ready architecture rather than live PLC/MES telemetry; closed-loop deployment requires OPC-UA/MQTT ingestion). The reported <code>61.68%</code> model operating margin (<code>+69,942</code> simulation currency units) reflects direct parameterized machine-tier fixed costs (<code>-13,710</code>) and variable material costs (<code>-29,748</code>), excluding plant overhead, labor payroll, utilities, and dual-ASRS CapEx depreciation.</li>
              <li><strong>Operational &amp; Statistical Boundaries:</strong> Zero source blocking depends on the configured inter-station buffer capacities (<code>50</code> global / <code>100</code> rack-front) over a single <code>50,400 s</code> (14-hr dual-shift) run without unscheduled breakdowns (MTBF/MTTR) or setup changeovers. Future work can run multi-seed replications via FlexSim Experimenter and evaluate mixed equipment tiers (e.g., stepping down <code>Welding</code> from Level 3 to Level 2) to establish confidence bounds and refine capital efficiency.</li>
            </ul>
          </div>

          <footer class="case-footer">
            <div class="repro-inline">
              <strong>Verify Ledger Integrity:</strong> <code>python3 raspberry-pi-cps/tests/test_cps_logic.py</code> (validates P&amp;L reconciliation &amp; 7-station CSV)
            </div>
            <div class="card-links" style="border:none;padding:0;">
              <a class="btn btn-primary" href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/flexsim-digital-twin/station_parameters_and_utilization.csv" target="_blank" rel="noopener">View Workstation Parameters CSV &nearr;</a>
              <a class="btn" href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/flexsim-digital-twin/simulation_results_summary.json" target="_blank" rel="noopener">View Simulation JSON Ledger &nearr;</a>
            </div>
          </footer>
        </article>
      </div>
    </section>

    <!-- Industrial Hardware R&D Foundation -->
    <section id="industrial-foundation" class="experience-section" aria-labelledby="exp-heading">
      <div class="container">
        <div class="section-heading">
          <h2 id="exp-heading">Industrial Hardware NPI &amp; DVT Foundation (2.5 Years)</h2>
          <p>Full-lifecycle mechanical R&amp;D experience grounding software and edge-AI prototypes in manufacturable hardware.</p>
        </div>
        <div class="exp-grid">
          <article class="exp-card">
            <div class="exp-top">
              <h3>HeyGears Technology</h3>
              <span class="exp-date">Jul 2022 &ndash; Dec 2023 &middot; Guangzhou</span>
            </div>
            <div class="exp-role">Mechanical Engineer (Commercial DLP 3D Printing Systems)</div>
            <ul>
              <li>Delivered <strong>3 commercial DLP 3D-printer launches</strong> end-to-end from 3D CAD structural design through EVT, DVT, PVT, and mass-production transfer with <code>&gt;95%</code> schedule adherence.</li>
              <li>Improved optical-mechanical build-plate flatness by <strong>&gt;30%</strong> using laser/image coordinate metrology, tolerance stack-up analysis, and FMEA root-cause closure on resin-vat peeling mechanisms.</li>
            </ul>
          </article>

          <article class="exp-card">
            <div class="exp-top">
              <h3>Yizumi Precision Machinery</h3>
              <span class="exp-date">Jul 2021 &ndash; Jul 2022 &middot; Foshan</span>
            </div>
            <div class="exp-role">R&amp;D Technical Engineer (Injection Molding Equipment)</div>
            <ul>
              <li>Standardized parameterized modular sub-assemblies and engineering BOM structures across multi-tonnage injection molding machines, improving configuration turnover efficiency by <strong>25%</strong>.</li>
              <li>Executed precision structural assembly validation, hydraulic/mechanical tolerance verification, and cross-departmental DFM issue resolution on shop-floor prototypes.</li>
            </ul>
          </article>
        </div>
      </div>
    </section>
  </main>

  <!-- Footer -->
  <footer id="contact" class="site-footer">
    <div class="container footer-inner">
      <div class="footer-note">
        <strong>Evidence &amp; Reproducibility Standard:</strong> Every quantitative claim on this page maps to an executable Python benchmark, offline unit test, or exported simulation table in the public repository. Academic and personal R&amp;D prototypes are explicitly scoped alongside industrial employment history.
      </div>
      <div class="footer-links" aria-label="Contact Links">
        <a href="mailto:zhikangxu66@gmail.com">zhikangxu66@gmail.com</a>
        <a href="https://github.com/Coderplayer66" target="_blank" rel="noopener">GitHub</a>
        <a href="https://www.linkedin.com/in/zhikang-xu" target="_blank" rel="noopener">LinkedIn</a>
      </div>
    </div>
  </footer>
</body>
</html>
"""


def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    out_file = DOCS_DIR / "index.html"
    out_file.write_text(render_html(), encoding="utf-8")
    print(f"Built English engineering showcase at: {out_file} ({out_file.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
