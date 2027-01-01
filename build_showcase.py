"""Deterministic 4-page static HTML generator for the Smart Manufacturing, Edge AI
& Machine Vision Engineering Portfolio (Editorial Warm-Minimalist Architecture):
  - docs/index.html                          (Calm landing hub with editorial case-study rows)
  - docs/projects/casting-vision-qa.html     (Case Study 01: V1 Polar -> V2 Anomalib Evolution)
  - docs/projects/raspberry-pi-edge-cps.html (Case Study 02: Raspberry Pi 5 + Hailo-8L Multi-Bus CPS)
  - docs/projects/flexsim-factory-des.html   (Case Study 03: FlexSim 3D DES Factory Model)

Usage:
    python3 build_showcase.py
"""

from __future__ import annotations

import csv
import hashlib
import html
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
DOCS_DIR = REPO_ROOT / "docs"
PROJECTS_DIR = DOCS_DIR / "projects"
VISION_DIR = DOCS_DIR / "assets" / "vision"
VISION_CSV = VISION_DIR / "sensitivity_800_heldout.csv"
V2_BENCH_JSON = VISION_DIR / "v1_vs_v2_casting_benchmark_merged.json"
V2_MPDD_JSON = VISION_DIR / "mpdd_cross_shape_summary.json"
FLEX_JSON = REPO_ROOT / "flexsim-digital-twin" / "simulation_results_summary.json"
FLEX_CSV = REPO_ROOT / "flexsim-digital-twin" / "station_parameters_and_utilization.csv"
BASE_URL = "https://coderplayer66.github.io/smart-manufacturing-portfolio"

FONT_HEAD = """  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&display=swap" rel="stylesheet">"""


def asset_version(rel_path: str) -> str:
    """Short content hash for cache-busting static CSS/JS across Safari & GitHub Pages."""
    data = (DOCS_DIR / rel_path).read_bytes()
    return hashlib.sha256(data).hexdigest()[:8]


CSS_VER = asset_version("assets/style.css")
JS_VER = asset_version("assets/lightbox.js")


def load_vision_rows() -> list[dict[str, str]]:
    with VISION_CSV.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_v2_data() -> tuple[dict, dict]:
    bench = json.loads(V2_BENCH_JSON.read_text(encoding="utf-8"))
    mpdd = json.loads(V2_MPDD_JSON.read_text(encoding="utf-8"))
    return bench, mpdd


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


def build_v1_vs_v2_compact_table(bench: dict) -> str:
    display_names = {
        "V1_OpenCV_Polar_C2_Baseline": "V1 · OpenCV Polar (Baseline)",
        "V2_Patchcore_256x256": "V2 · PatchCore 256×256",
        "V2_Patchcore_512x512": "V2 · PatchCore 512×512",
        "V2_EfficientAd_256x256": "V2 · EfficientAD 256×256",
    }
    body = []
    for r in bench["results"]:
        model_id = r["model"]
        is_hl = model_id in ("V2_Patchcore_256x256", "V2_Patchcore_512x512")
        cls = ' class="highlight-row"' if is_hl else ""
        hw = "CPU" if "V1" in model_id else "GPU"
        vram = f"{r['peak_vram_gb']:.1f} GB" if r["peak_vram_gb"] > 0 else ("0 GB" if "V1" in model_id else "ckpt*")
        body.append(
            f"<tr{cls}>"
            f"<td>{html.escape(display_names.get(model_id, model_id))}</td>"
            f"<td class=\"num-right\">{int(r['n_test'])}</td>"
            f"<td class=\"num-right\">{float(r['f1_pct']):.2f}%</td>"
            f"<td class=\"num-right\">{float(r['fnr_pct']):.2f}%</td>"
            f"<td class=\"num-right\">{float(r['fpr_pct']):.2f}%</td>"
            f"<td class=\"num-right\">{float(r['latency_ms_per_img']):.1f} ms ({hw}) · {vram}</td>"
            "</tr>"
        )
    return "\n".join(body)


def build_v1_vs_v2_table(bench: dict) -> str:
    display_names = {
        "V1_OpenCV_Polar_C2_Baseline": "V1 · OpenCV Polar C2",
        "V2_Patchcore_256x256": "V2 · PatchCore 256×256",
        "V2_Patchcore_512x512": "V2 · PatchCore 512×512",
        "V2_EfficientAd_256x256": "V2 · EfficientAD 256×256",
    }
    body = []
    for r in bench["results"]:
        model_id = r["model"]
        is_hl = model_id in ("V2_Patchcore_256x256", "V2_Patchcore_512x512")
        cls = ' class="highlight-row"' if is_hl else ""
        auroc = f"{r['image_auroc']:.4f}" if r["image_auroc"] is not None else "—"
        hw = "CPU" if "V1" in model_id else "GPU"
        vram = f"{r['peak_vram_gb']:.2f} GB" if r["peak_vram_gb"] > 0 else ("0.00 GB" if "V1" in model_id else "N/A*")
        body.append(
            f"<tr{cls}>"
            f"<td>{html.escape(display_names.get(model_id, model_id))}</td>"
            f"<td class=\"num-right\">{int(r['n_test'])}</td>"
            f"<td class=\"num-right\">{float(r['accuracy_pct']):.2f}%</td>"
            f"<td class=\"num-right\">{float(r['f1_pct']):.2f}%</td>"
            f"<td class=\"num-right\">{float(r['fnr_pct']):.2f}%</td>"
            f"<td class=\"num-right\">{float(r['fpr_pct']):.2f}%</td>"
            f"<td class=\"num-right\">{auroc}</td>"
            f"<td class=\"num-right\">{int(r['tp'])}/{int(r['tn'])}/{int(r['fp'])}/{int(r['fn'])}</td>"
            f"<td class=\"num-right\">{float(r['latency_ms_per_img']):.2f} ms ({hw})</td>"
            f"<td class=\"num-right\">{vram}</td>"
            "</tr>"
        )
    return "\n".join(body)


def build_mpdd_table(mpdd: dict) -> str:
    meta = {
        "metal_plate": ("Metal Plate (Painted Steel)", "26 good / 71 defect"),
        "tubes": ("Metal Tubes (Scattered Cylinders)", "32 good / 69 defect"),
        "bracket_black": ("Black Bracket (Bent Sheet Metal)", "32 good / 47 defect"),
    }
    by_cat = {r["category"]: r for r in mpdd["summary"]}
    body = []
    for cat in ("metal_plate", "tubes", "bracket_black"):
        r = by_cat[cat]
        tp, tn, fp, fn = int(r["tp"]), int(r["tn"]), int(r["fp"]), int(r["fn"])
        acc = 100.0 * (tp + tn) / max(tp + tn + fp + fn, 1)
        prec = 100.0 * tp / max(tp + fp, 1)
        rec = 100.0 * tp / max(tp + fn, 1)
        f1 = 2.0 * prec * rec / max(prec + rec, 1e-9)
        cls = ' class="highlight-row"' if cat == "metal_plate" else ""
        label, split_txt = meta[cat]
        body.append(
            f"<tr{cls}>"
            f"<td>{html.escape(label)}</td>"
            f"<td>{split_txt} (n={int(r['n_test'])})</td>"
            f"<td class=\"num-right\">{float(r['image_auroc']):.4f}</td>"
            f"<td class=\"num-right\">{float(r['pixel_auroc']):.4f}</td>"
            f"<td class=\"num-right\">{acc:.2f}%</td>"
            f"<td class=\"num-right\">{f1:.2f}%</td>"
            f"<td class=\"num-right\">{float(r['fnr_pct']):.2f}%</td>"
            f"<td class=\"num-right\">{float(r['fpr_pct']):.2f}%</td>"
            f"<td class=\"num-right\">{float(r['latency_ms_per_img']):.2f} ms</td>"
            "</tr>"
        )
    return "\n".join(body)


def build_flexsim_table(rows: list[dict[str, str]]) -> str:
    body = []
    for r in rows:
        u = float(r["active_utilization_pct"])
        cls = ' class="highlight-row"' if u >= 65.0 else ""
        role_note = (
            "Primary upstream bottleneck"
            if r["station"] == "Painting"
            else (
                "Downstream convergence governor"
                if r["station"] == "Final Assembly"
                else "Balanced headroom (< 60% active)"
            )
        )
        body.append(
            f"<tr{cls}>"
            f"<td>{html.escape(r['station'])}</td>"
            f"<td>{html.escape(r['subsystem'])}</td>"
            f"<td><code>{html.escape(r['distribution_level3'])}</code></td>"
            f"<td class=\"num-right\">L{html.escape(r['selected_level'])} ({int(r['level3_cost']):,})</td>"
            f"<td class=\"num-right\">{u:.2f}%</td>"
            f"<td>{role_note}</td>"
            "</tr>"
        )
    return "\n".join(body)


def render_footer(container_cls: str = "container") -> str:
    return f"""  <footer id="contact" class="site-footer">
    <div class="{container_cls} footer-inner">
      <div class="footer-copy">
        <strong>Zhikang Xu</strong> &middot; Hardware, Machine Vision &amp; Smart Manufacturing
      </div>
      <div class="footer-links" aria-label="Contact Links">
        <a href="mailto:zhikangxu66@gmail.com">zhikangxu66@gmail.com</a>
        <a href="https://github.com/Coderplayer66" target="_blank" rel="noopener">GitHub</a>
        <a href="https://www.linkedin.com/in/zhikang-xu" target="_blank" rel="noopener">LinkedIn</a>
      </div>
    </div>
  </footer>"""


def render_subpage_header(active_slug: str) -> str:
    def link(slug: str, label: str) -> str:
        cls = ' class="active"' if slug == active_slug else ""
        return f'<a href="{slug}.html"{cls}>{label}</a>'

    return f"""  <header class="topbar">
    <div class="editorial-container topbar-inner">
      <a class="back-link" href="../index.html">&larr; All Work</a>
      <nav class="nav-links" aria-label="Case Study Navigation">
        {link("casting-vision-qa", "01 Vision AOI")}
        {link("raspberry-pi-edge-cps", "02 Raspberry Pi 5")}
        {link("flexsim-factory-des", "03 FlexSim DES")}
        <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio" target="_blank" rel="noopener">GitHub &nearr;</a>
      </nav>
    </div>
  </header>"""


def render_index(fin: dict) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Zhikang Xu | Machine Vision, Edge AI Hardware &amp; Factory Simulation</title>
  <meta name="description" content="Engineering portfolio of Zhikang Xu featuring iterative industrial AOI (V1 OpenCV Polar to V2 Anomalib PatchCore 97.78% F1 / 0.38% FNR + MPDD cross-shape proof), Raspberry Pi 5 + Hailo-8L multi-bus edge sensing, and FlexSim 3D DES factory modeling.">
  <meta property="og:title" content="Zhikang Xu | Machine Vision, Edge AI Hardware &amp; Factory Simulation">
  <meta property="og:description" content="Three verifiable engineering case studies across computer-vision inspection, embedded edge-AI hardware, and 3D discrete-event production simulation.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{BASE_URL}/">
{FONT_HEAD}
  <link rel="stylesheet" href="assets/style.css?v={CSS_VER}">
</head>
<body>
  <header class="topbar">
    <div class="container topbar-inner">
      <a class="brand" href="#top">Zhikang Xu</a>
      <nav class="nav-links" aria-label="Primary Navigation">
        <a href="#work">Work</a>
        <a href="https://github.com/Coderplayer66" target="_blank" rel="noopener">GitHub</a>
        <a href="https://www.linkedin.com/in/zhikang-xu" target="_blank" rel="noopener">LinkedIn</a>
        <a href="mailto:zhikangxu66@gmail.com">Email</a>
      </nav>
    </div>
  </header>

  <main id="top">
    <section class="hub-hero">
      <div class="container">
        <span class="eyebrow">Hardware &middot; Machine Vision &middot; Smart Manufacturing</span>
        <h1>Machine vision, edge sensing, and production simulation.</h1>
        <p class="hub-lead">
          Selected engineering prototypes bridging physical sensing hardware, iterative optical inspection, and discrete-event factory modeling &mdash; backed by open code, offline tests, and reproducible benchmarks.
        </p>
        <div class="hub-actions">
          <a class="btn-pill" href="#work">Explore selected work &darr;</a>
          <a class="btn-subtle" href="https://github.com/Coderplayer66" target="_blank" rel="noopener">GitHub (@Coderplayer66) &nearr;</a>
        </div>
      </div>
    </section>

    <section id="work" class="projects-section" aria-labelledby="work-heading">
      <div class="container">
        <div class="section-bar">
          <h2 id="work-heading">Selected Work</h2>
        </div>

        <div class="flagship-stack">
          <!-- Case Study 01 -->
          <article class="flagship-card">
            <a class="flagship-media" href="projects/casting-vision-qa.html" aria-label="Read Case Study 01: Metal Surface AOI (V1 to V2)">
              <img src="assets/covers/cover_01_casting_vision.png" alt="Side-by-side optical inspection showing clean PASS and defective FAIL pump impeller localization">
            </a>
            <div class="flagship-body">
              <div>
                <div class="flagship-kicker">
                  <span class="flagship-index">01 &middot; Iterative Computer Vision</span>
                  <span class="flagship-stack-line">OpenCV &rarr; Anomalib v2 &middot; DeepSeek</span>
                </div>
                <h3><a href="projects/casting-vision-qa.html">Metal Surface AOI: From Polar Rules to Shape-Agnostic Anomaly Detection</a></h3>
                <p class="flagship-summary">
                  Preserved the 10.2 ms CPU polar baseline, audited dataset leakage, and engineered an isolated PatchCore/EfficientAD pipeline cutting miss rate to 0.38% and generalizing across 3 MPDD metal shapes.
                </p>
              </div>

              <div class="metric-strip" aria-label="Key Vision Metrics">
                <div>
                  <div class="metric-item-val">97.8%</div>
                  <div class="metric-item-lbl">V2 PatchCore F1</div>
                </div>
                <div>
                  <div class="metric-item-val">0.38%</div>
                  <div class="metric-item-lbl">Miss Rate (vs. 8.85% V1)</div>
                </div>
                <div>
                  <div class="metric-item-val">0.991</div>
                  <div class="metric-item-lbl">MPDD Pixel AUROC</div>
                </div>
              </div>

              <div class="flagship-foot">
                <a class="read-link" href="projects/casting-vision-qa.html">Read V1 &rarr; V2 study <span class="arrow">&rarr;</span></a>
                <div class="code-links">
                  <a href="https://github.com/Coderplayer66/industrial-vision-qc-v2" target="_blank" rel="noopener">V2 Code &nearr;</a>
                  <a href="https://github.com/Coderplayer66/industrial-vision-qc" target="_blank" rel="noopener">V1 Baseline &nearr;</a>
                </div>
              </div>
            </div>
          </article>

          <!-- Case Study 02 -->
          <article class="flagship-card">
            <a class="flagship-media" href="projects/raspberry-pi-edge-cps.html" aria-label="Read Case Study 02: Raspberry Pi 5 + Hailo-8L Prototype">
              <img src="assets/covers/cover_02_rpi_edge_hw.png" alt="Hardware bench showing Raspberry Pi 5 with Sense HAT v2 LED matrix, Hailo-8L PCIe NPU, and SPI PN532 NFC HAT">
            </a>
            <div class="flagship-body">
              <div>
                <div class="flagship-kicker">
                  <span class="flagship-index">02 &middot; Edge AI &amp; Embedded Sensing</span>
                  <span class="flagship-stack-line">Raspberry Pi 5 &middot; Hailo-8L &middot; SPI / I2C</span>
                </div>
                <h3><a href="projects/raspberry-pi-edge-cps.html">Raspberry Pi 5 + Hailo-8L Multi-Bus Sensing &amp; Edge NPU</a></h3>
                <p class="flagship-summary">
                  Modular hardware validation combining 30.01 FPS Hailo-8L PCIe/CSI-2 throughput benchmarking, I2C-to-SPI bus contention isolation on PN532 NFC, and hysteresis thermal control backed by mocked offline tests.
                </p>
              </div>

              <div class="metric-strip" aria-label="Key Embedded Metrics">
                <div>
                  <div class="metric-item-val">30.0 FPS</div>
                  <div class="metric-item-lbl">Hailo-8L Detection</div>
                </div>
                <div>
                  <div class="metric-item-val">SPI0</div>
                  <div class="metric-item-lbl">PN532 Bus Isolation</div>
                </div>
                <div>
                  <div class="metric-item-val">1.5&deg;C</div>
                  <div class="metric-item-lbl">0-Chatter Deadband</div>
                </div>
              </div>

              <div class="flagship-foot">
                <a class="read-link" href="projects/raspberry-pi-edge-cps.html">Read case study <span class="arrow">&rarr;</span></a>
                <div class="code-links">
                  <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/tree/main/raspberry-pi-cps/src" target="_blank" rel="noopener">Scripts &nearr;</a>
                  <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/raspberry-pi-cps/tests/test_cps_logic.py" target="_blank" rel="noopener">Tests &nearr;</a>
                </div>
              </div>
            </div>
          </article>

          <!-- Case Study 03 -->
          <article class="flagship-card">
            <a class="flagship-media" href="projects/flexsim-factory-des.html" aria-label="Read Case Study 03: FlexSim 3D DES Factory Model">
              <img src="assets/covers/cover_03_flexsim_des.png" alt="FlexSim 3D discrete-event factory model showing dual ASRS racks, robotic metal line, fabric line, and final assembly">
            </a>
            <div class="flagship-body">
              <div>
                <div class="flagship-kicker">
                  <span class="flagship-index">03 &middot; 3D Discrete-Event Simulation</span>
                  <span class="flagship-stack-line">FlexSim DES &middot; Dual-ASRS &middot; Queueing</span>
                </div>
                <h3><a href="projects/flexsim-factory-des.html">Folding-Frame Production Line 3D DES Model in FlexSim</a></h3>
                <p class="flagship-summary">
                  Digital-twin-ready 3D discrete-event factory model uniting tubular frame fabrication, fabric sewing, dual rack-dedicated ASRS cranes, and 7 stochastic stations across a 50,400 s operating window.
                </p>
              </div>

              <div class="metric-strip" aria-label="Key Simulation Metrics">
                <div>
                  <div class="metric-item-val">+{fin['simulated_operating_surplus']:,}</div>
                  <div class="metric-item-lbl">Sim. Surplus (Units)</div>
                </div>
                <div>
                  <div class="metric-item-val">0%</div>
                  <div class="metric-item-lbl">Source Blocking</div>
                </div>
                <div>
                  <div class="metric-item-val">61.7%</div>
                  <div class="metric-item-lbl">Direct Model Margin</div>
                </div>
              </div>

              <div class="flagship-foot">
                <a class="read-link" href="projects/flexsim-factory-des.html">Read case study <span class="arrow">&rarr;</span></a>
                <div class="code-links">
                  <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/flexsim-digital-twin/station_parameters_and_utilization.csv" target="_blank" rel="noopener">Station CSV &nearr;</a>
                  <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/flexsim-digital-twin/simulation_results_summary.json" target="_blank" rel="noopener">Ledger JSON &nearr;</a>
                </div>
              </div>
            </div>
          </article>
        </div>
      </div>
    </section>

    <section class="principles-section" aria-label="Engineering Principles">
      <div class="container">
        <div class="principles-grid">
          <div class="principle-item">
            <h3>Reproducible by default</h3>
            <p>Every reported metric maps directly to an executable Python script, hardware-agnostic unit test, or structured CSV/JSON ledger on GitHub.</p>
          </div>
          <div class="principle-item">
            <h3>Grounded in real artifacts</h3>
            <p>All visuals come straight from factory pump castings, MPDD metal parts, physical Raspberry Pi 5 + Hailo-8L benches, and FlexSim runs.</p>
          </div>
          <div class="principle-item">
            <h3>Honest about boundaries</h3>
            <p>Each study documents exact evaluation splits, false-positive root causes, and what remains before shop-floor deployment.</p>
          </div>
        </div>
      </div>
    </section>
  </main>

{render_footer("container")}
</body>
</html>
"""


def render_vision_page(
    vision_tbody: str,
    v1_v2_compact_tbody: str,
    v1_v2_full_tbody: str,
    mpdd_tbody: str,
) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Case Study 01: Metal Surface AOI (V1 &rarr; V2) | Zhikang Xu</title>
  <meta name="description" content="Engineering evolution from V1 OpenCV Polar AOI (90.21% F1, 8.85% FNR) to V2 shape-agnostic Anomalib PatchCore (97.78% F1, 0.38% FNR, MPDD cross-shape proof &amp; de-hallucinated QA).">
{FONT_HEAD}
  <link rel="stylesheet" href="../assets/style.css?v={CSS_VER}">
</head>
<body>
{render_subpage_header("casting-vision-qa")}

  <main>
    <section class="article-hero">
      <div class="editorial-container">
        <div class="article-hero-inner">
          <span class="eyebrow">Case Study 01 &middot; Iterative Industrial AOI</span>
          <h1>From circular polar rules to shape-agnostic anomaly detection.</h1>
          <p class="article-lead">
            I built a <code>10.2 ms</code> CPU polar-unwrap baseline for pump castings, diagnosed its four structural limits, and engineered an isolated <code>anomalib</code> v2 pipeline that cut miss rate by 95%, generalized to arbitrary metal shapes, and eliminated LLM metrology hallucination.
          </p>
        </div>

        <div class="hero-kpi-row" aria-label="V1 to V2 Delta">
          <div>
            <div class="hero-kpi-val">
              <span class="hero-kpi-from">8.85%</span>
              <span class="hero-kpi-arrow">&rarr;</span>
              <span>0.38%</span>
            </div>
            <div class="hero-kpi-lbl">Defect Miss Rate (FNR)</div>
            <div class="hero-kpi-sub">PatchCore 512: 1 missed defect / 265</div>
          </div>
          <div>
            <div class="hero-kpi-val">
              <span class="hero-kpi-from">90.2%</span>
              <span class="hero-kpi-arrow">&rarr;</span>
              <span>97.8%</span>
            </div>
            <div class="hero-kpi-lbl">Casting F1 Score</div>
            <div class="hero-kpi-sub">Overkill cut 21.6% &rarr; 8.3% at 256&times;256</div>
          </div>
          <div>
            <div class="hero-kpi-val">
              <span class="hero-kpi-from">1</span>
              <span class="hero-kpi-arrow">&rarr;</span>
              <span>4+ Shapes</span>
            </div>
            <div class="hero-kpi-lbl">Zero Geometry Rules</div>
            <div class="hero-kpi-sub">0.971&ndash;0.991 Pixel AUROC across MPDD</div>
          </div>
        </div>
      </div>
    </section>

    <div class="editorial-container">
      <nav class="mobile-toc" aria-label="Section Jump">
        <a href="#diagnosis">01 Diagnosis</a>
        <a href="#pivots">02 V1 &rarr; V2 Logic</a>
        <a href="#proof">03 Proof &amp; Discovery</a>
        <a href="#guardrail">04 Guardrail &amp; V3</a>
      </nav>

      <div class="editorial-layout">
        <aside class="rail" aria-label="On this page">
          <div class="rail-title">Contents</div>
          <nav class="rail-nav">
            <a href="#diagnosis" class="active">01 Diagnosis</a>
            <a href="#pivots">02 V1 &rarr; V2 Logic</a>
            <a href="#proof">03 Proof &amp; Discovery</a>
            <a href="#guardrail">04 Guardrail &amp; V3</a>
          </nav>
          <div class="rail-links">
            <div class="rail-title" style="margin-bottom:0.2rem;">Repositories</div>
            <a href="https://github.com/Coderplayer66/industrial-vision-qc-v2" target="_blank" rel="noopener"><span>V2 Codebase</span><span>&nearr;</span></a>
            <a href="https://github.com/Coderplayer66/industrial-vision-qc" target="_blank" rel="noopener"><span>V1 Baseline</span><span>&nearr;</span></a>
            <a href="https://coderplayer66.github.io/industrial-vision-qc/" target="_blank" rel="noopener"><span>V1 Live Demo</span><span>&nearr;</span></a>
          </div>
        </aside>

        <div class="editorial-main">
          <!-- 01 DIAGNOSIS -->
          <section id="diagnosis" class="chapter">
            <div class="chapter-eyebrow">01 &middot; Problem Diagnosis</div>
            <h2>Why the V1 polar baseline hit a wall</h2>

            <div class="split-visual">
              <figure class="figure-stage" style="margin:0;">
                <div class="artboard">
                  <img src="../assets/vision/fig1_real_casting_aoi_pipeline.png" alt="V1 four-stage OpenCV polar unwrap strip on defective pump casting cast_def_0_4026.jpeg" data-zoomable data-caption="V1 Baseline (Preserved Control): Dual-center polar unwrap strips concentric lathe grooves in 10.2 ms CPU (90.21% F1 on 800 held-out castings).">
                </div>
                <figcaption class="fig-caption">
                  <strong>Preserved V1 Control:</strong> Polar rotational-median filtering strips concentric lathe marks in <code>10.2 ms</code> CPU (<code>90.21% F1</code>, <code>n = 800</code>), but hits four structural ceilings.
                </figcaption>
              </figure>

              <ul class="clean-list">
                <li><strong>Accuracy ceiling:</strong> Asymmetric chamfer glare drove <strong>21.56% overkill</strong> (<code>58/269</code> OK parts), while narrow cracks (<code>&lt;2 px</code>) caused <strong>8.85% miss rate</strong>.</li>
                <li><strong>Circular lock-in:</strong> <code>warpPolar</code> only works on axisymmetric parts&mdash;it fails on stamped brackets, flat plates, or tube bundles.</li>
                <li><strong>Dataset leakage risk:</strong> Kaggle&apos;s pre-augmented <code>300&times;300</code> split mixes rotated/flipped copies across train and test; blind neural training inflates scores.</li>
                <li><strong>LLM hallucination:</strong> Uncalibrated pixel inputs prompted DeepSeek V1 to fabricate millimeter tolerances (<code>0.8 mm</code>) and foundry telemetry.</li>
              </ul>
            </div>

            <details class="appendix-drawer">
              <summary>Appendix A &middot; V1 800-casting confusion matrix &amp; 5-profile rim ablation</summary>
              <div class="appendix-body">
                <figure class="figure-stage">
                  <div class="artboard">
                    <img src="../assets/vision/fig2_casting_sensitivity_and_confusion.png" alt="V1 800-image held-out confusion matrix and 5-profile sensitivity and rim ablation chart" loading="lazy" data-zoomable data-caption="V1 Baseline Benchmark (n=800): Removing the outer-rim gate (A1) boosts precision to 97.18% but drops recall by 13.37 pp.">
                  </div>
                  <figcaption class="fig-caption">
                    Across 5 V1 operating profiles (<code>C1&ndash;C4</code> &amp; <code>A1</code>), suppressing chamfer glare severely degrades recall&mdash;confirming threshold tuning alone could not solve V1.
                  </figcaption>
                </figure>
                <div class="table-wrap" style="margin-bottom:0;">
                  <table aria-label="V1 800-Image Held-Out Threshold Sensitivity Table">
                    <thead>
                      <tr>
                        <th>V1 Profile (n = 800)</th>
                        <th class="num-right">TP</th>
                        <th class="num-right">FP</th>
                        <th class="num-right">TN</th>
                        <th class="num-right">FN</th>
                        <th class="num-right">Acc</th>
                        <th class="num-right">Prec</th>
                        <th class="num-right">Rec</th>
                        <th class="num-right">Spec</th>
                        <th class="num-right">F1</th>
                      </tr>
                    </thead>
                    <tbody>
                      {vision_tbody}
                    </tbody>
                  </table>
                </div>
              </div>
            </details>
          </section>

          <!-- 02 OPTIMIZATION LOGIC -->
          <section id="pivots" class="chapter">
            <div class="chapter-eyebrow">02 &middot; Optimization Logic</div>
            <h2>Three engineering pivots behind V2</h2>

            <div class="pivot-grid">
              <div class="pivot-item">
                <div class="pivot-kicker">Pivot 01 &middot; Data Integrity</div>
                <h3>Exposed 100% leakage &amp; fixed silhouette collisions</h3>
                <p>
                  D4 pHash proved Kaggle&apos;s <code>300&times;300</code> split had <strong>100% good / 98.7% defect leakage</strong> (rejected). On raw <code>512&times;512</code>, <code>dist &le; 6</code> falsely flagged <strong>95.5%</strong> of clean parts due to shared circular silhouettes&mdash;so a 4-tier sweep locked <code>clean_v2</code> at exact perceptual duplicates (<code>dist &le; 0</code>, <code>747</code> audited test parts).
                </p>
              </div>
              <div class="pivot-item">
                <div class="pivot-kicker">Pivot 02 &middot; Architecture</div>
                <h3>Raw Cartesian Anomalib v2 &mdash; one bank per part</h3>
                <p>
                  Replaced polar heuristics with unsupervised <code>Patchcore</code> &amp; <code>EfficientAd</code> trained on normal parts only. Enforced strict per-part isolation (<strong>one unmodified pipeline, separate memory bank per SKU</strong>) so distinct geometries never blur normal features.
                </p>
              </div>
              <div class="pivot-item">
                <div class="pivot-kicker">Pivot 03 &middot; Compute Frontier</div>
                <h3>Mapped the 256 vs. 512 safety-latency curve</h3>
                <p>
                  Benchmarked both resolutions directly: <code>256&times;256</code> hits <code>2.26% FNR</code> in <strong>39.6 ms / 3.25 GB</strong>; doubling to <code>512&times;512</code> cuts FNR 83% further to <strong>0.38%</strong> (1 miss / 265), trading <code>11.4&times;</code> latency and <code>4.0&times;</code> VRAM.
                </p>
              </div>
            </div>

            <div class="table-wrap" style="margin-bottom:0;">
              <table aria-label="V1 to V2 Architectural Delta Matrix">
                <thead>
                  <tr>
                    <th>Dimension</th>
                    <th>V1 Baseline (Preserved Control)</th>
                    <th>V2 Upgrade (Isolated <code>industrial-vision-qc-v2</code>)</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td><strong>Input Geometry</strong></td>
                    <td>Dual-center Hough + Polar unwrap (circular only)</td>
                    <td>Raw Cartesian images &mdash; zero geometric assumptions</td>
                  </tr>
                  <tr>
                    <td><strong>Defect Modeling</strong></td>
                    <td>1D angular median residual + hand-tuned rim gate</td>
                    <td>Unsupervised <code>anomalib</code> v2 (<code>Patchcore</code> / <code>EfficientAd</code>)</td>
                  </tr>
                  <tr>
                    <td><strong>Multi-Part Scaling</strong></td>
                    <td>Rewrite geometry rules per new part shape</td>
                    <td>Zero code edits; isolate one memory bank per SKU</td>
                  </tr>
                  <tr>
                    <td><strong>LLM QA Output</strong></td>
                    <td>Uncalibrated descriptors prone to mm hallucinations</td>
                    <td><code>mask_to_json.py</code> (<code>calibrated: false</code>) + regex guardrail</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>

          <!-- 03 QUANTITATIVE PROOF & VISUAL DISCOVERY -->
          <section id="proof" class="chapter">
            <div class="chapter-eyebrow">03 &middot; Proof &amp; Visual Discovery</div>
            <h2>Benchmark lift, border-padding discovery &amp; cross-shape proof</h2>

            <figure class="figure-stage">
              <div class="artboard">
                <img src="../assets/vision/fig3_v1_vs_v2_iteration_benchmark.png" alt="Two-panel chart comparing V1 Polar vs V2 Anomalib on circular castings and MPDD cross-shape AUROC" loading="lazy" data-zoomable data-caption="Left: Circular castings F1, FNR (miss), and FPR (overkill) across V1 and V2 models. Right: Zero-code-change MPDD Image and Pixel AUROC across three non-circular metal shapes.">
              </div>
              <figcaption class="fig-caption">
                <strong>Takeaway:</strong> Switching to Cartesian <code>Patchcore</code> cuts casting miss rate from <code>8.85% &rarr; 0.38%</code> and more than halves overkill, while sustaining <strong>97.1%&ndash;99.1% Pixel AUROC</strong> across three unseen MPDD geometries with zero code edits.
              </figcaption>
            </figure>

            <div class="table-wrap">
              <table aria-label="Compact V1 vs V2 Circular Casting Benchmark">
                <thead>
                  <tr>
                    <th>Model</th>
                    <th class="num-right">n_test</th>
                    <th class="num-right">F1</th>
                    <th class="num-right">FNR</th>
                    <th class="num-right">FPR</th>
                    <th class="num-right">Latency &middot; VRAM</th>
                  </tr>
                </thead>
                <tbody>
                  {v1_v2_compact_tbody}
                </tbody>
              </table>
            </div>
            <p class="disclosure-note">
              <strong>Split disclosure:</strong> V1 reflects the full <code>n = 800</code> held-out split; V2 reflects <code>n = 374</code> (<code>109 good + 265 defect</code>) from <code>anomalib</code> <code>Folder</code>&apos;s default <code>val_split_ratio = 0.5</code> on the <code>747</code> audited <code>clean_v2</code> images. <code>*ckpt</code>: EfficientAD evaluated from checkpoint without VRAM logging.
            </p>

            <figure class="figure-stage">
              <div class="artboard">
                <img src="../assets/vision/v2_casting_border_fp_insight.jpg" alt="PatchCore 512 false positive cast_ok_0_9591 showing cool blue zero anomaly on the casting surface while red activations appear strictly along outer border padding streaks" loading="lazy" data-zoomable data-caption="Root-Cause Discovery (cast_ok_0_9591, y_true=0, score=0.645): The machined casting surface itself stays cool blue (zero error); red activations sit strictly on outer background border-replication streaks.">
              </div>
              <figcaption class="fig-caption">
                <strong>What inspecting V2&apos;s false positives revealed:</strong> On <code>cast_ok_0_9591</code> (<code>y_true = 0</code>), the metal casting itself stays completely cool blue&mdash;every red alarm sits on top/bottom frame-edge padding streaks. A 5% border crop in V3 eliminates these background triggers without re-introducing shape rules.
              </figcaption>
            </figure>

            <div class="segmented-stage" data-tab-group="v2-gallery">
              <div class="segmented-head">
                <div class="segmented-title">Cross-shape visual proof</div>
                <div class="segmented-track" role="tablist" aria-label="Part geometry visual outputs">
                  <button class="seg-btn active" type="button" role="tab" aria-selected="true" data-tab="plate">Metal Plate</button>
                  <button class="seg-btn" type="button" role="tab" aria-selected="false" data-tab="tubes">Metal Tubes</button>
                  <button class="seg-btn" type="button" role="tab" aria-selected="false" data-tab="bracket">Black Bracket</button>
                  <button class="seg-btn" type="button" role="tab" aria-selected="false" data-tab="casting">Casting Cavity</button>
                </div>
              </div>

              <div class="tab-panel active" data-panel="plate" role="tabpanel">
                <div class="artboard">
                  <img src="../assets/vision/v2_mpdd_metal_plate.jpg" alt="PatchCore 256 localization on rectangular MPDD metal plate showing near-exact yellow ground truth and prediction overlap" loading="lazy" data-zoomable data-caption="MPDD metal_plate: 1.0000 Image AUROC, 0.9912 Pixel AUROC, 0.00% FPR, 1.41% FNR (16.7 ms GPU).">
                </div>
                <div class="stat-inline">
                  <span>Img AUROC <strong>1.0000</strong></span>
                  <span>Pixel AUROC <strong>0.9912</strong></span>
                  <span>FPR <strong>0.00%</strong></span>
                  <span>FNR <strong>1.41%</strong></span>
                  <span><strong>16.7 ms</strong> GPU</span>
                </div>
                <p class="fig-caption" style="margin-bottom:0;">
                  <strong>Rectangular painted steel (<code>metal_plate</code>):</strong> Near-complete yellow GT/Pred overlap across the rusted lower surface while ignoring the painted blue face and hanging wire.
                </p>
              </div>

              <div class="tab-panel" data-panel="tubes" role="tabpanel">
                <div class="artboard">
                  <img src="../assets/vision/v2_mpdd_tubes.jpg" alt="PatchCore 256 localization on MPDD metal tubes isolating one crushed cylinder among a scattered cluster" loading="lazy" data-zoomable data-caption="MPDD tubes: 0.9022 Image AUROC, 0.9884 Pixel AUROC, score=1.000 isolating the single crushed cylinder.">
                </div>
                <div class="stat-inline">
                  <span>Img AUROC <strong>0.9022</strong></span>
                  <span>Pixel AUROC <strong>0.9884</strong></span>
                  <span>F1 <strong>87.32%</strong></span>
                  <span><strong>25.4 ms</strong> GPU</span>
                </div>
                <p class="fig-caption" style="margin-bottom:0;">
                  <strong>Scattered cylinders (<code>tubes</code>):</strong> Isolates the single crushed metallic tube inside a multi-part pile on a textured conveyor mat with zero segmentation heuristics.
                </p>
              </div>

              <div class="tab-panel" data-panel="bracket" role="tabpanel">
                <div class="artboard">
                  <img src="../assets/vision/v2_mpdd_bracket_black.jpg" alt="PatchCore 256 localization on bent black steel bracket highlighting scratch and hole anomalies" loading="lazy" data-zoomable data-caption="MPDD bracket_black: 0.8856 Image AUROC, 0.9714 Pixel AUROC on bent sheet-metal bracket.">
                </div>
                <div class="stat-inline">
                  <span>Img AUROC <strong>0.8856</strong></span>
                  <span>Pixel AUROC <strong>0.9714</strong></span>
                  <span>F1 <strong>81.25%</strong></span>
                  <span><strong>42.0 ms</strong> GPU</span>
                </div>
                <p class="fig-caption" style="margin-bottom:0;">
                  <strong>Bent sheet-metal bracket (<code>bracket_black</code>):</strong> Localizes scratches and holes on a folded steel bracket where polar coordinates cannot exist.
                </p>
              </div>

              <div class="tab-panel" data-panel="casting" role="tabpanel">
                <div class="artboard">
                  <img src="../assets/vision/v2_casting_v1fn_caught.jpg" alt="PatchCore 512 localization on defective pump casting cast_def_0_4708 pinpointing flange cavity" loading="lazy" data-zoomable data-caption="Casting cast_def_0_4708.jpeg (PatchCore 512, score=0.785): Clean Cartesian localization ignoring concentric turning grooves.">
                </div>
                <div class="stat-inline">
                  <span>Score <strong>0.785 (FAIL)</strong></span>
                  <span>Model <strong>PatchCore 512&times;512</strong></span>
                  <span>Transform <strong>Raw Cartesian</strong></span>
                </div>
                <p class="fig-caption" style="margin-bottom:0;">
                  <strong>Machined pump casting (<code>cast_def_0_4708</code>):</strong> Implicitly suppresses circular lathe grooves via patch memory matching and isolates the flange cavity directly in Cartesian space.
                </p>
              </div>
            </div>

            <details class="appendix-drawer">
              <summary>Appendix B &middot; Full 10-column casting table &amp; complete MPDD metrics</summary>
              <div class="appendix-body">
                <div class="table-wrap">
                  <table aria-label="Full 10-Column V1 vs V2 Casting Benchmark">
                    <thead>
                      <tr>
                        <th>Model Configuration</th>
                        <th class="num-right">n</th>
                        <th class="num-right">Acc</th>
                        <th class="num-right">F1</th>
                        <th class="num-right">FNR</th>
                        <th class="num-right">FPR</th>
                        <th class="num-right">AUROC</th>
                        <th class="num-right">TP/TN/FP/FN</th>
                        <th class="num-right">Latency</th>
                        <th class="num-right">VRAM</th>
                      </tr>
                    </thead>
                    <tbody>
                      {v1_v2_full_tbody}
                    </tbody>
                  </table>
                </div>
                <div class="table-wrap" style="margin-bottom:0;">
                  <table aria-label="Full MPDD Cross-Shape PatchCore 256x256 Table">
                    <thead>
                      <tr>
                        <th>Isolated MPDD Category</th>
                        <th>Test Split</th>
                        <th class="num-right">Img AUROC</th>
                        <th class="num-right">Pixel AUROC</th>
                        <th class="num-right">Acc</th>
                        <th class="num-right">F1</th>
                        <th class="num-right">FNR</th>
                        <th class="num-right">FPR</th>
                        <th class="num-right">Latency</th>
                      </tr>
                    </thead>
                    <tbody>
                      {mpdd_tbody}
                    </tbody>
                  </table>
                </div>
              </div>
            </details>
          </section>

          <!-- 04 GUARDRAIL & V3 ROADMAP -->
          <section id="guardrail" class="chapter">
            <div class="chapter-eyebrow">04 &middot; Safety Guardrail &amp; V3 Roadmap</div>
            <h2>Closing LLM metrology hallucination &amp; honest limits</h2>

            <div class="guardrail-grid">
              <div class="guardrail-card blocked">
                <div class="guardrail-label">Blocked &middot; 5 Violations</div>
                <p class="guardrail-quote">&ldquo;Detected a 0.8 mm crack (&plusmn;0.1 mm tolerance); furnace temp 1420 &deg;C, sand moisture 4.2%.&rdquo;</p>
                <p class="guardrail-note">When <code>calibrated: false</code> (<code>mm_per_px: null</code>), <code>deepseek_qa_v2.py</code>&apos;s regex gate rejects fabricated dimensions, tolerances, and unmeasured foundry telemetry.</p>
              </div>
              <div class="guardrail-card passed">
                <div class="guardrail-label">Passed &middot; 0 Violations</div>
                <p class="guardrail-quote">&ldquo;FAIL (0.9421): 2 pixel regions totaling 352 px (0.54%) in lower_right &amp; upper_left. Unverified hypothesis: surface cavity.&rdquo;</p>
                <p class="guardrail-note"><code>mask_to_json.py</code> strips 1-px noise, reports strictly observed pixel geometry, and isolates root causes as unverified hypotheses (<strong>9/9 offline unit tests passing</strong>).</p>
              </div>
            </div>

            <div class="callout-quiet">
              <h3>Honest gaps &amp; V3 next steps</h3>
              <ul>
                <li><strong>MPDD small-sample threshold calibration:</strong> Default F1-adaptive thresholds on 32-image normal splits caused high FPR on <code>bracket_black</code> (<code>31.25%</code>) and <code>tubes</code> (<code>34.38%</code>) despite <code>0.971&ndash;0.988</code> Pixel AUROC &rarr; calibrate operating thresholds on a dedicated validation split.</li>
                <li><strong>Border-padding ROI crop:</strong> Masking the outer 5% frame border directly targets V2&apos;s casting FPs while preserving full shape generality.</li>
                <li><strong>Edge CPU deployment:</strong> V1 still leads pure CPU speed (<code>10.2 ms</code> vs. V2 GPU <code>39.6 ms</code>) &rarr; export <code>EfficientAd</code> to ONNX for CPU/edge latency benchmarking.</li>
              </ul>
            </div>

            <div class="repro-strip">
              <div><strong>Verify V2 offline:</strong> <code>python3 -m unittest discover -s tests -v</code> (9/9 passing)</div>
              <div class="code-links">
                <a href="https://github.com/Coderplayer66/industrial-vision-qc-v2" target="_blank" rel="noopener">V2 Repo &nearr;</a>
                <a href="https://github.com/Coderplayer66/industrial-vision-qc" target="_blank" rel="noopener">V1 Repo &nearr;</a>
                <a href="https://coderplayer66.github.io/industrial-vision-qc/" target="_blank" rel="noopener">V1 Demo &nearr;</a>
              </div>
            </div>

            <nav class="pager-nav" aria-label="Case Study Pagination">
              <a class="pager-link" href="../index.html">
                <div class="pager-dir">&larr; All Work</div>
                <div class="pager-title">Portfolio Overview</div>
              </a>
              <a class="pager-link next" href="raspberry-pi-edge-cps.html">
                <div class="pager-dir">Next Case Study &rarr;</div>
                <div class="pager-title">02 &middot; Raspberry Pi 5 + Hailo-8L CPS</div>
              </a>
            </nav>
          </section>
        </div>
      </div>
    </div>
  </main>

{render_footer("editorial-container")}
  <script src="../assets/lightbox.js?v={JS_VER}"></script>
</body>
</html>
"""


def render_rpi_page() -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Case Study 02: Raspberry Pi 5 + Hailo-8L Edge CPS | Zhikang Xu</title>
  <meta name="description" content="Multi-bus hardware validation on Raspberry Pi 5 + Hailo-8L AI HAT+ (30.01 FPS Model Zoo baseline), SPI-isolated PN532 NFC polling, 1.5 C hysteresis thermal control, and hardware-agnostic mock tests.">
{FONT_HEAD}
  <link rel="stylesheet" href="../assets/style.css?v={CSS_VER}">
</head>
<body>
{render_subpage_header("raspberry-pi-edge-cps")}

  <main>
    <section class="article-hero">
      <div class="editorial-container">
        <div class="article-hero-inner">
          <span class="eyebrow">Case Study 02 &middot; Edge AI &amp; Embedded Sensing</span>
          <h1>Multi-bus sensing &amp; edge NPU validation on Raspberry Pi 5.</h1>
          <p class="article-lead">
            Validated physical coexistence and real-time throughput across a stacked <strong>Raspberry Pi 5 + Hailo-8L AI HAT+</strong> bench: benchmarking <code>30.01 FPS</code> PCIe NPU offloading, resolving PN532 NFC I2C dropouts via 4-wire SPI isolation, and testing a <code>1.5&deg;C</code> hysteresis thermal FSM with hardware-agnostic mocks.
          </p>
        </div>

        <div class="hero-kpi-row cols-4" aria-label="Embedded Benchmarks">
          <div>
            <div class="hero-kpi-val">30.01 FPS</div>
            <div class="hero-kpi-lbl">Model Zoo Detection</div>
            <div class="hero-kpi-sub">Hailo-8L PCIe NPU (.hef)</div>
          </div>
          <div>
            <div class="hero-kpi-val">20.00 FPS</div>
            <div class="hero-kpi-lbl">Instance Segmentation</div>
            <div class="hero-kpi-sub">Live MIPI CSI-2 feed</div>
          </div>
          <div>
            <div class="hero-kpi-val">4-Wire SPI0</div>
            <div class="hero-kpi-lbl">PN532 NFC Isolation</div>
            <div class="hero-kpi-sub">CS=GPIO 4 &middot; RST=GPIO 20</div>
          </div>
          <div>
            <div class="hero-kpi-val">1.5&deg;C Band</div>
            <div class="hero-kpi-lbl">0-Chatter Thermal FSM</div>
            <div class="hero-kpi-sub">Mocked offline test suite</div>
          </div>
        </div>
      </div>
    </section>

    <div class="editorial-container">
      <nav class="mobile-toc" aria-label="Section Jump">
        <a href="#hardware-proof">01 Bench &amp; NPU</a>
        <a href="#debugging">02 Debugging</a>
        <a href="#topology">03 Bus Topology</a>
        <a href="#subsystems">04 Verification</a>
        <a href="#tradeoffs">05 Trade-offs</a>
      </nav>

      <div class="editorial-layout">
        <aside class="rail" aria-label="On this page">
          <div class="rail-title">Contents</div>
          <nav class="rail-nav">
            <a href="#hardware-proof" class="active">01 Bench &amp; NPU</a>
            <a href="#debugging">02 Debugging</a>
            <a href="#topology">03 Bus Topology</a>
            <a href="#subsystems">04 Verification</a>
            <a href="#tradeoffs">05 Trade-offs</a>
          </nav>
          <div class="rail-links">
            <div class="rail-title" style="margin-bottom:0.2rem;">Resources</div>
            <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/tree/main/raspberry-pi-cps/src" target="_blank" rel="noopener"><span>Python Scripts</span><span>&nearr;</span></a>
            <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/raspberry-pi-cps/tests/test_cps_logic.py" target="_blank" rel="noopener"><span>Mock Unit Tests</span><span>&nearr;</span></a>
          </div>
        </aside>

        <div class="editorial-main">
          <section id="hardware-proof" class="chapter">
            <div class="chapter-eyebrow">01 &middot; Hardware Evidence</div>
            <h2>Physical bench coexistence &amp; live Hailo-8L output</h2>

            <div class="gallery-2">
              <figure class="gallery-item">
                <div class="gallery-thumb">
                  <img src="../assets/rpi/rpi_hailo_bench.jpg" alt="Physical bench setup showing Raspberry Pi 5 with Hailo-8L AI HAT+, Sony IMX219 Camera V2, Sense HAT v2, and 13.56 MHz NFC tag" data-zoomable data-caption="Physical Hardware Stack: Raspberry Pi 5 + PCIe Hailo-8L AI HAT+ + MIPI CSI-2 Camera V2 + Sense HAT v2 + 13.56 MHz RFID/NFC tag.">
                </div>
                <figcaption><strong>Physical Bench Coexistence:</strong> Raspberry Pi 5 mounting the <code>HAILO-8L</code> PCIe AI HAT+ and CSI-2 Camera V2 alongside the Sense HAT v2 8&times;8 matrix and 13.56 MHz tag.</figcaption>
              </figure>
              <figure class="gallery-item">
                <div class="gallery-thumb">
                  <img src="../assets/rpi/rpi_hailo_detection_30fps.jpg" alt="Live Raspberry Pi 5 camera feed running pre-compiled Hailo Model Zoo object detection at 30.01 FPS on Hailo-8L NPU" data-zoomable data-caption="Baseline Edge NPU Throughput: Live 1640x1232 CSI-2 stream executing pre-compiled Hailo Model Zoo (.hef) object detection at 30.01 FPS on HAILO8L.">
                </div>
                <figcaption><strong>Baseline NPU Throughput:</strong> Live CSI-2 stream (<code>1640&times;1232</code>) benchmarking pre-compiled Hailo Model Zoo detection at <strong>30.01 FPS</strong> (frame <code>#822</code>) on <code>HAILO8L</code>.</figcaption>
              </figure>
            </div>

            <div class="gallery-3">
              <figure class="gallery-item">
                <div class="gallery-thumb">
                  <img src="../assets/rpi/rpi_pn532_hat.jpg" alt="Waveshare PN532 NFC HAT configured for 4-wire SPI via onboard DIP switches" loading="lazy" data-zoomable data-caption="SPI Bus Isolation: Waveshare PN532 NFC HAT DIP switches & jumper block set to 4-wire SPI (CS=GPIO 4, RST=GPIO 20).">
                </div>
                <figcaption><strong>SPI Bus Isolation:</strong> Waveshare PN532 DIP switches re-jumpered to 4-wire SPI (<code>CS=GPIO 4, RST=GPIO 20</code>) to eliminate I2C clock-stretching dropouts.</figcaption>
              </figure>
              <figure class="gallery-item">
                <div class="gallery-thumb">
                  <img src="../assets/rpi/rpi_nfc_uid_terminal.png" alt="Terminal output showing deterministic 13.56 MHz NFC tag UID switching" loading="lazy" data-zoomable data-caption="Deterministic SPI NFC Readout: Continuous multi-card UID switching (0x2b:75:5a:e6 & 0x3e:98:af:03) with zero bus lockups.">
                </div>
                <figcaption><strong>Deterministic UID Polling:</strong> Continuous passive-target switching between 13.56 MHz tags (<code>0x2b:75:5a:e6</code> &amp; <code>0x3e:98:af:03</code>) over SPI0.</figcaption>
              </figure>
              <figure class="gallery-item">
                <div class="gallery-thumb">
                  <img src="../assets/rpi/rpi_sensehat_v2.jpg" alt="Raspberry Pi Sense HAT v2 PCB mounted on 40-pin header showing sensors and 8x8 RGB LED matrix" loading="lazy" data-zoomable data-caption="Sense HAT v2 I2C1 Peripheral: HTS221/LPS25H/9-DoF IMU sensors and ATTINY88 8x8 RGB LED matrix.">
                </div>
                <figcaption><strong>Sense HAT v2 Peripheral:</strong> Onboard <code>HTS221</code>/<code>LPS25H</code>/9-DoF IMU and <code>ATTINY88</code> 8&times;8 matrix driven by the <code>1.5&deg;C</code> hysteresis FSM.</figcaption>
              </figure>
            </div>
          </section>

          <section id="debugging" class="chapter">
            <div class="chapter-eyebrow">02 &middot; Engineering Decisions</div>
            <h2>Bus-contention isolation, control stability &amp; mock CI</h2>
            <div class="two-col" style="margin-bottom:0;">
              <div class="prose">
                <h3>Hardware validation scope</h3>
                <p>
                  Shop-floor edge nodes must combine local item identification, stable environmental alerting, and real-time vision on a single board without peripheral bus contention across stacked HAT modules.
                </p>
                <ul>
                  <li><strong>Edge NPU baseline:</strong> Benchmarked Raspberry Pi 5 + Hailo-8L over single-lane PCIe with pre-compiled Model Zoo <code>.hef</code> models to measure real-time MIPI CSI-2 offloading off the Cortex-A76 CPU.</li>
                  <li><strong>Modular coexistence:</strong> Verified each sensing and identification subsystem cleanly on one shared 40-pin GPIO + PCIe + CSI-2 hardware stack.</li>
                </ul>
              </div>
              <div class="prose">
                <h3>Debugging &amp; offline verification</h3>
                <ul>
                  <li><strong>I2C clock-stretching &rarr; SPI0:</strong> Initial PN532 I2C polling hit intermittent timeouts on the shared I2C bus. Re-jumpering to <strong>4-wire SPI (<code>CS=GPIO 4, RST=GPIO 20</code>)</strong> isolated NFC traffic from I2C1 and delivered stable <code>0.5 s</code> UID reads.</li>
                  <li><strong>1.5&deg;C hysteresis deadband:</strong> Asymmetric cooldown thresholds (<code>30.0&deg;C</code> alarm / <code>&lt;28.5&deg;C</code> clear) prevent relay/LED chatter while logging transitions to CSV.</li>
                  <li><strong>Hardware-agnostic mock tests:</strong> Automated tests replay noisy thermal oscillations inside the deadband (0 chatter) and assert mocked <code>SenseHat.set_pixels()</code> calls on any host.</li>
                </ul>
              </div>
            </div>
          </section>

          <section id="topology" class="chapter">
            <div class="chapter-eyebrow">03 &middot; Hardware Architecture</div>
            <h2>Multi-bus subsystem topology</h2>
            <div class="svg-stage" style="margin-bottom:0;">
              <svg viewBox="0 0 960 190" role="img" aria-label="Raspberry Pi 5 multi-bus subsystem topology isolating PCIe Hailo-8L NPU, MIPI CSI-2 Camera V2, SPI0 PN532 NFC HAT, and I2C1 Sense HAT v2">
                <rect x="355" y="42" width="250" height="106" rx="10" fill="#191918" stroke="#191918"/>
                <text x="480" y="74" text-anchor="middle" font-size="13.5" font-weight="600" fill="#faf9f5">Raspberry Pi 5 (ARM64)</text>
                <text x="480" y="95" text-anchor="middle" font-size="11" fill="#e8b49f">Python 3.12 &middot; RP1 I/O Controller</text>
                <text x="480" y="114" text-anchor="middle" font-size="10.5" fill="#d4d0c5">Modular Subsystems &middot; Hysteresis FSM</text>
                <text x="480" y="132" text-anchor="middle" font-size="10.5" fill="#9c988f">Hardware-Agnostic Pytest / Mock CI</text>

                <rect x="16" y="16" width="246" height="68" rx="8" fill="#faf3ef" stroke="#c96442" stroke-width="1.4"/>
                <text x="139" y="41" text-anchor="middle" font-size="12" font-weight="600" fill="#191918">Hailo-8L AI HAT+ (Edge NPU)</text>
                <text x="139" y="59" text-anchor="middle" font-size="10.5" fill="#c96442">Model Zoo (.hef): 30.01 / 20.00 FPS</text>
                <text x="139" y="74" text-anchor="middle" font-size="10" fill="#4a4945">PCIe Offload Throughput Baseline</text>
                <line x1="262" y1="54" x2="355" y2="74" stroke="#c96442" stroke-width="1.8"/>
                <text x="308" y="54" text-anchor="middle" font-size="10" font-weight="600" fill="#c96442">PCIe Bus</text>

                <rect x="16" y="106" width="246" height="68" rx="8" fill="#faf9f5" stroke="#d4d0c5" stroke-width="1.4"/>
                <text x="139" y="131" text-anchor="middle" font-size="12" font-weight="600" fill="#191918">Camera Module V2 (IMX219)</text>
                <text x="139" y="149" text-anchor="middle" font-size="10.5" fill="#4a4945">1280&times;960 QR / Code-128 (pyzbar)</text>
                <text x="139" y="164" text-anchor="middle" font-size="10" fill="#7a7872">Live Video Feed for Hailo-8L NPU</text>
                <line x1="262" y1="138" x2="355" y2="116" stroke="#7a7872" stroke-width="1.8"/>
                <text x="308" y="142" text-anchor="middle" font-size="10" font-weight="600" fill="#4a4945">MIPI CSI-2</text>

                <rect x="698" y="16" width="246" height="68" rx="8" fill="#f0eee6" stroke="#7a7872" stroke-width="1.4"/>
                <text x="821" y="41" text-anchor="middle" font-size="12" font-weight="600" fill="#191918">Waveshare PN532 NFC HAT</text>
                <text x="821" y="59" text-anchor="middle" font-size="10.5" fill="#4a4945">13.56 MHz ISO14443A UID Polling</text>
                <text x="821" y="74" text-anchor="middle" font-size="10" fill="#7a7872">Isolated SPI: CS=GPIO 4 &middot; RST=GPIO 20</text>
                <line x1="605" y1="74" x2="698" y2="54" stroke="#7a7872" stroke-width="1.8"/>
                <text x="651" y="54" text-anchor="middle" font-size="10" font-weight="600" fill="#4a4945">4-Wire SPI0</text>

                <rect x="698" y="106" width="246" height="68" rx="8" fill="#faf9f5" stroke="#d4d0c5" stroke-width="1.4"/>
                <text x="821" y="131" text-anchor="middle" font-size="12" font-weight="600" fill="#191918">Sense HAT v2 + GPIO 17</text>
                <text x="821" y="149" text-anchor="middle" font-size="10.5" fill="#4a4945">HTS221 &middot; LPS25H &middot; 9-DoF IMU &middot; Color</text>
                <text x="821" y="164" text-anchor="middle" font-size="10" fill="#7a7872">ATTINY88 8&times;8 RGB LED Matrix</text>
                <line x1="605" y1="116" x2="698" y2="138" stroke="#7a7872" stroke-width="1.8"/>
                <text x="651" y="142" text-anchor="middle" font-size="10" font-weight="600" fill="#4a4945">I2C1 (GPIO 2/3)</text>
              </svg>
            </div>
          </section>

          <section id="subsystems" class="chapter">
            <div class="chapter-eyebrow">04 &middot; Verification Matrix</div>
            <h2>Subsystem modules &amp; offline coverage</h2>
            <div class="table-wrap" style="margin-bottom:0;">
              <table aria-label="Raspberry Pi 5 CPS Subsystems Verification Summary">
                <thead>
                  <tr>
                    <th>Subsystem</th>
                    <th>Interface</th>
                    <th>Verified Outcome</th>
                    <th>Script</th>
                  </tr>
                </thead>
                <tbody>
                  <tr class="highlight-row">
                    <td>Edge NPU Throughput Baseline</td>
                    <td>PCIe + CSI-2</td>
                    <td><strong>30.01 FPS</strong> detection &middot; <strong>20.00 FPS</strong> segmentation (<code>.hef</code>)</td>
                    <td><code>rpi-hailo-pipeline</code></td>
                  </tr>
                  <tr>
                    <td>Hysteresis Thermal FSM</td>
                    <td>I2C1 (GPIO 2/3)</td>
                    <td>4-tier alarm + <strong>1.5&deg;C deadband</strong> + 8&times;8 LED bar + CSV</td>
                    <td><code>sensehat_hysteresis_monitor.py</code></td>
                  </tr>
                  <tr>
                    <td>Industrial NFC UID Reader</td>
                    <td>SPI0 (CS 4 / RST 20)</td>
                    <td><code>0.5 s</code> polling timeout, zero I2C clock-stretch lockups</td>
                    <td><code>pn532_spi_uid_reader.py</code></td>
                  </tr>
                  <tr>
                    <td>Optical QR &amp; Barcode Scanner</td>
                    <td>MIPI CSI-2</td>
                    <td><code>1280&times;960</code> <code>Picamera2</code> + <code>pyzbar</code> + deduplication</td>
                    <td><code>camera_qr_barcode_scanner.py</code></td>
                  </tr>
                  <tr>
                    <td>Multi-Sensor Telemetry Logger</td>
                    <td>I2C1 (Sense HAT v2)</td>
                    <td>18-column CSV (Temp/Pres/Hum/9-DoF IMU/RGBC)</td>
                    <td><code>sensehat_telemetry_logger.py</code></td>
                  </tr>
                  <tr>
                    <td>Hardware-Agnostic Mock Tests</td>
                    <td>Offline Host CI</td>
                    <td>5/5 unit checks (deadband, 0-chatter sweep, mocked LED)</td>
                    <td><code>tests/test_cps_logic.py</code></td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>

          <section id="tradeoffs" class="chapter">
            <div class="chapter-eyebrow">05 &middot; Trade-offs &amp; Scope</div>
            <h2>Engineering trade-offs &amp; known limits</h2>
            <div class="callout-quiet">
              <h3>Verified boundaries</h3>
              <ul>
                <li><strong>Sense HAT self-heating bias:</strong> Stacking directly above the Pi 5 SoC and Hailo-8L elevates raw PCB temperature readings. The <code>1.5&deg;C</code> hysteresis FSM validates anti-chatter control logic rather than calibrated ambient metrology; field deployment requires ribbon-cable thermal isolation or CPU-temperature compensation.</li>
                <li><strong>NPU scope &amp; ROS 2 roadmap:</strong> The <code>30.01 FPS</code> / <code>20.00 FPS</code> figures benchmark pre-compiled Hailo Model Zoo models over live CSI-2 feeds. Deploying custom defect detectors adds an ONNX &rarr; INT8 quantization &amp; Hailo DFC step, while multi-node factory orchestration would migrate these scripts onto <strong>ROS 2</strong>.</li>
              </ul>
            </div>

            <div class="repro-strip">
              <div><strong>Run offline:</strong> <code>python3 -m unittest -v raspberry-pi-cps/tests/test_cps_logic.py</code></div>
              <div class="code-links">
                <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/tree/main/raspberry-pi-cps/src" target="_blank" rel="noopener">Scripts &nearr;</a>
                <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/raspberry-pi-cps/tests/test_cps_logic.py" target="_blank" rel="noopener">Unit Tests &nearr;</a>
              </div>
            </div>

            <nav class="pager-nav" aria-label="Case Study Pagination">
              <a class="pager-link" href="casting-vision-qa.html">
                <div class="pager-dir">&larr; Previous</div>
                <div class="pager-title">01 &middot; Metal Surface AOI (V1 &rarr; V2)</div>
              </a>
              <a class="pager-link next" href="flexsim-factory-des.html">
                <div class="pager-dir">Next Case Study &rarr;</div>
                <div class="pager-title">03 &middot; FlexSim 3D DES Factory Model</div>
              </a>
            </nav>
          </section>
        </div>
      </div>
    </div>
  </main>

{render_footer("editorial-container")}
  <script src="../assets/lightbox.js?v={JS_VER}"></script>
</body>
</html>
"""


def render_flexsim_page(fin: dict, flex_tbody: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Case Study 03: FlexSim 3D DES Factory Model | Zhikang Xu</title>
  <meta name="description" content="FlexSim 3D discrete-event production line simulation with dual ASRS cranes, 7 stochastic workstations, 0% source blocking, and +69,942 simulation currency units operating surplus across a 50,400 s dual-shift window.">
{FONT_HEAD}
  <link rel="stylesheet" href="../assets/style.css?v={CSS_VER}">
</head>
<body>
{render_subpage_header("flexsim-factory-des")}

  <main>
    <section class="article-hero">
      <div class="editorial-container">
        <div class="article-hero-inner">
          <span class="eyebrow">Case Study 03 &middot; 3D Discrete-Event Simulation</span>
          <h1>Folding-frame production line modeling &amp; bottleneck optimization.</h1>
          <p class="article-lead">
            Built a digital-twin-ready 3D discrete-event factory model in <strong>FlexSim</strong> uniting tubular metal fabrication, fabric sewing, dual-ASRS rack retrieval, and operator-dispatched assembly across a <strong>50,400 s (14-hr dual-shift)</strong> window&mdash;eliminating source blocking and evaluating tier economics.
          </p>
        </div>

        <div class="hero-kpi-row cols-4" aria-label="Simulation Benchmarks">
          <div>
            <div class="hero-kpi-val">+{fin['simulated_operating_surplus']:,}</div>
            <div class="hero-kpi-lbl">Sim. Operating Surplus</div>
            <div class="hero-kpi-sub">Simulation currency units</div>
          </div>
          <div>
            <div class="hero-kpi-val">{fin['model_operating_margin_pct']:.2f}%</div>
            <div class="hero-kpi-lbl">Direct Model Margin</div>
            <div class="hero-kpi-sub">Gross revenue {fin['gross_revenue']:,}</div>
          </div>
          <div>
            <div class="hero-kpi-val">0% Blocked</div>
            <div class="hero-kpi-lbl">All 3 Material Sources</div>
            <div class="hero-kpi-sub">100% productive state</div>
          </div>
          <div>
            <div class="hero-kpi-val">78.34%</div>
            <div class="hero-kpi-lbl">Peak Station Share</div>
            <div class="hero-kpi-sub">Painting bottleneck</div>
          </div>
        </div>
      </div>
    </section>

    <div class="editorial-container">
      <nav class="mobile-toc" aria-label="Section Jump">
        <a href="#simulation-view">01 3D Model</a>
        <a href="#strategy">02 Optimization</a>
        <a href="#topology">03 Material Flow</a>
        <a href="#stations">04 7-Station Table</a>
        <a href="#assumptions">05 Scope</a>
      </nav>

      <div class="editorial-layout">
        <aside class="rail" aria-label="On this page">
          <div class="rail-title">Contents</div>
          <nav class="rail-nav">
            <a href="#simulation-view" class="active">01 3D Model</a>
            <a href="#strategy">02 Optimization</a>
            <a href="#topology">03 Material Flow</a>
            <a href="#stations">04 7-Station Table</a>
            <a href="#assumptions">05 Scope</a>
          </nav>
          <div class="rail-links">
            <div class="rail-title" style="margin-bottom:0.2rem;">Ledgers</div>
            <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/flexsim-digital-twin/station_parameters_and_utilization.csv" target="_blank" rel="noopener"><span>Station CSV</span><span>&nearr;</span></a>
            <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/flexsim-digital-twin/simulation_results_summary.json" target="_blank" rel="noopener"><span>Shift Ledger JSON</span><span>&nearr;</span></a>
          </div>
        </aside>

        <div class="editorial-main">
          <section id="simulation-view" class="chapter">
            <div class="chapter-eyebrow">01 &middot; Simulation Evidence</div>
            <h2>3D factory layout, state telemetry &amp; model economics</h2>

            <figure class="figure-stage">
              <div class="artboard">
                <img src="../assets/flexsim/flexsim_3d_digital_twin.png" alt="FlexSim 3D discrete-event simulation view at 50,400 seconds showing dual ASRS racks, 100% productive state across Source 1 to 3, and 7-machine state bars" data-zoomable data-caption="FlexSim 3D DES Snapshot at t = 50,400 s (14-hr dual-shift window, 08:00-22:00): 100.00% productive state across Source 1-3 and per-station utilization bars.">
              </div>
              <figcaption class="fig-caption">
                <strong>3D DES layout at <code>t = 50,400 s</code>:</strong> All 7 stations at Level 3 keep <code>Source 1&ndash;3</code> at <strong>100.00% productive state</strong> (zero upstream blocking), while the state dashboard tracks active, idle, collecting, and transport-wait shares.
              </figcaption>
            </figure>

            <figure class="figure-stage" style="margin-bottom:0;">
              <div class="artboard">
                <img src="../assets/flexsim/fig2_flexsim_utilization_profit.png" alt="Two-panel chart showing 7-workstation active utilization percentages and 14-hour model economic outcome of +69,942 simulation currency units" loading="lazy" data-zoomable data-caption="7-Workstation Active Utilization & 14-Hr Model Economics: Painting (78.34%) and Final Assembly (67.86%) govern line throughput; +69,942 simulation currency units operating surplus.">
              </div>
              <figcaption class="fig-caption">
                <strong>Capacity &amp; direct-cost ledger:</strong> <code>Painting</code> (<code>78.34%</code>) and <code>Final Assembly</code> (<code>67.86%</code>) govern throughput while <code>Welding</code> (<code>29.45%</code>) retains headroom. Revenue (<code>{fin['gross_revenue']:,}</code>) minus tier fixed costs (<code>{fin['fixed_cost']:,}</code>) and variable material costs (<code>{fin['variable_cost']:,}</code>) yields <strong>+{fin['simulated_operating_surplus']:,}</strong> units.
              </figcaption>
            </figure>
          </section>

          <section id="strategy" class="chapter">
            <div class="chapter-eyebrow">02 &middot; Optimization Strategy</div>
            <h2>Dual-ASRS logistics &amp; buffer decoupling</h2>
            <div class="two-col" style="margin-bottom:0;">
              <div class="prose">
                <h3>Convergent material streams</h3>
                <ul>
                  <li><strong>Line A (Metal Frame):</strong> Steel tubing (<code>Source 1</code>) &rarr; robotic <code>Tube Cutting</code> &rarr; <code>Welding</code> &rarr; <code>Painting</code> &rarr; <code>Drying Rack</code>.</li>
                  <li><strong>Line B (Fabric Body):</strong> Textile rolls (<code>Source 2</code>) &rarr; <code>Fabric Cutting</code> &rarr; <code>Sewing</code>.</li>
                  <li><strong>ASRS &amp; Line C Assembly:</strong> Purchased hardware (<code>Source 3</code>) stored in high-bay racks feeding <code>Pre-Assembly</code> and 5-operator <code>Final Assembly</code>.</li>
                </ul>
              </div>
              <div class="prose">
                <h3>Bottleneck removal levers</h3>
                <ul>
                  <li><strong>Dual rack-dedicated cranes:</strong> Expanded from 1 shared crane to <strong>2 dedicated ASRS vehicles</strong> (<code>4.0 m/s</code>, <code>3.0 m/s&sup2;</code>), eliminating hardware starvation.</li>
                  <li><strong>Decoupling queues:</strong> Global buffers at <code>50</code>; rack-front staging queues doubled to <strong><code>100</code></strong> to absorb <code>pareto</code> and <code>exponential</code> arrival bursts.</li>
                  <li><strong>3-tier capital trade-off:</strong> Parameterized all 7 stations across Performance Levels 1&ndash;3 via trigger-linked cost tables.</li>
                </ul>
              </div>
            </div>
          </section>

          <section id="topology" class="chapter">
            <div class="chapter-eyebrow">03 &middot; Process Topology</div>
            <h2>Four-subsystem material flow &amp; buffers</h2>
            <div class="svg-stage" style="margin-bottom:0;">
              <svg viewBox="0 0 960 212" role="img" aria-label="FlexSim four-subsystem folding frame and fabric production line topology converging into Pre-Assembly and Final Assembly">
                <rect x="14" y="14" width="132" height="50" rx="6" fill="#faf9f5" stroke="#d4d0c5" stroke-width="1.4"/>
                <text x="80" y="36" text-anchor="middle" font-size="11" font-weight="600" fill="#191918">Source 1 (Tubes)</text>
                <text x="80" y="52" text-anchor="middle" font-size="9.5" fill="#c96442">lognormal2 &middot; 100%</text>

                <line x1="146" y1="39" x2="170" y2="39" stroke="#7a7872" stroke-width="1.6"/>
                <rect x="170" y="14" width="132" height="50" rx="6" fill="#faf9f5" stroke="#d4d0c5" stroke-width="1.4"/>
                <text x="236" y="36" text-anchor="middle" font-size="11" font-weight="600" fill="#191918">Cut &rarr; Weld</text>
                <text x="236" y="52" text-anchor="middle" font-size="9.5" fill="#4a4945">41.11% &middot; 29.45%</text>

                <line x1="302" y1="39" x2="326" y2="39" stroke="#c96442" stroke-width="1.6"/>
                <rect x="326" y="14" width="154" height="50" rx="6" fill="#faf3ef" stroke="#c96442" stroke-width="1.5"/>
                <text x="403" y="36" text-anchor="middle" font-size="11" font-weight="600" fill="#191918">Painting + Dry Rack</text>
                <text x="403" y="52" text-anchor="middle" font-size="9.5" font-weight="600" fill="#c96442">78.34% Active (Peak)</text>

                <rect x="14" y="82" width="132" height="50" rx="6" fill="#faf9f5" stroke="#d4d0c5" stroke-width="1.4"/>
                <text x="80" y="104" text-anchor="middle" font-size="11" font-weight="600" fill="#191918">Source 2 (Fabric)</text>
                <text x="80" y="120" text-anchor="middle" font-size="9.5" fill="#c96442">pareto(20,20) &middot; 100%</text>

                <line x1="146" y1="107" x2="170" y2="107" stroke="#7a7872" stroke-width="1.6"/>
                <rect x="170" y="82" width="150" height="50" rx="6" fill="#f0eee6" stroke="#d4d0c5" stroke-width="1.4"/>
                <text x="245" y="104" text-anchor="middle" font-size="11" font-weight="600" fill="#191918">Fabric Cutting</text>
                <text x="245" y="120" text-anchor="middle" font-size="9.5" fill="#4a4945">55.00% Active</text>

                <line x1="320" y1="107" x2="346" y2="107" stroke="#7a7872" stroke-width="1.6"/>
                <rect x="346" y="82" width="134" height="50" rx="6" fill="#faf9f5" stroke="#d4d0c5" stroke-width="1.4"/>
                <text x="413" y="104" text-anchor="middle" font-size="11" font-weight="600" fill="#191918">Sewing Station</text>
                <text x="413" y="120" text-anchor="middle" font-size="9.5" fill="#4a4945">poisson(8) &middot; 38.00%</text>

                <rect x="14" y="150" width="132" height="50" rx="6" fill="#faf9f5" stroke="#d4d0c5" stroke-width="1.4"/>
                <text x="80" y="172" text-anchor="middle" font-size="11" font-weight="600" fill="#191918">Source 3 (Parts)</text>
                <text x="80" y="188" text-anchor="middle" font-size="9.5" fill="#c96442">exponential(21) &middot; 100%</text>

                <line x1="146" y1="175" x2="170" y2="175" stroke="#c96442" stroke-width="1.6"/>
                <rect x="170" y="150" width="310" height="50" rx="6" fill="#f0eee6" stroke="#c96442" stroke-width="1.4"/>
                <text x="325" y="172" text-anchor="middle" font-size="11" font-weight="600" fill="#191918">Dual High-Bay Racks + 2 Dedicated ASRS Cranes</text>
                <text x="325" y="188" text-anchor="middle" font-size="9.5" fill="#4a4945">4.0 m/s, 3.0 m/s&sup2; &middot; Rack Staging Cap = 100</text>

                <line x1="480" y1="39" x2="544" y2="96" stroke="#7a7872" stroke-width="1.6"/>
                <line x1="480" y1="107" x2="544" y2="107" stroke="#7a7872" stroke-width="1.6"/>
                <line x1="480" y1="175" x2="544" y2="118" stroke="#c96442" stroke-width="1.6"/>

                <rect x="544" y="76" width="156" height="62" rx="8" fill="#faf9f5" stroke="#d4d0c5" stroke-width="1.4"/>
                <text x="622" y="102" text-anchor="middle" font-size="11.5" font-weight="600" fill="#191918">Pre-Assembly</text>
                <text x="622" y="120" text-anchor="middle" font-size="10" fill="#4a4945">normal(9,2) &middot; 43.80%</text>

                <line x1="700" y1="107" x2="730" y2="107" stroke="#191918" stroke-width="1.8"/>
                <polygon points="730,102 740,107 730,112" fill="#191918"/>

                <rect x="742" y="64" width="204" height="86" rx="8" fill="#191918" stroke="#191918"/>
                <text x="844" y="92" text-anchor="middle" font-size="12" font-weight="600" fill="#faf9f5">Final Assembly + 5 Operators</text>
                <text x="844" y="111" text-anchor="middle" font-size="10.5" fill="#e8b49f">67.86% Active &middot; Dispatcher1</text>
                <text x="844" y="130" text-anchor="middle" font-size="10.5" fill="#d4d0c5">Surplus: +{fin['simulated_operating_surplus']:,} ({fin['model_operating_margin_pct']:.2f}%)</text>
              </svg>
            </div>
          </section>

          <section id="stations" class="chapter">
            <div class="chapter-eyebrow">04 &middot; Parameter Ledger</div>
            <h2>7-workstation distributions &amp; active utilization</h2>
            <div class="table-wrap" style="margin-bottom:0;">
              <table aria-label="FlexSim 7-Workstation Stochastic Parameters and Utilization">
                <thead>
                  <tr>
                    <th>Workstation</th>
                    <th>Subsystem</th>
                    <th>Processing Time (s)</th>
                    <th class="num-right">Tier (Cost)</th>
                    <th class="num-right">Active</th>
                    <th>Diagnostic</th>
                  </tr>
                </thead>
                <tbody>
                  {flex_tbody}
                </tbody>
              </table>
            </div>
          </section>

          <section id="assumptions" class="chapter">
            <div class="chapter-eyebrow">05 &middot; Assumptions &amp; Scope</div>
            <h2>Modeling boundaries &amp; verification</h2>
            <div class="callout-quiet">
              <h3>Explicit model boundaries</h3>
              <ul>
                <li><strong>Offline DES &amp; direct-cost basis:</strong> Runs as an offline stochastic DES with standardized CSV/JSON ledgers (digital-twin-ready rather than live PLC/MES telemetry; closed-loop operation requires OPC-UA/MQTT ingestion). The <code>61.68%</code> margin (<code>+69,942</code> units) reflects direct tier fixed costs (<code>-13,710</code>) and variable material costs (<code>-29,748</code>), excluding plant overhead, payroll, utilities, and ASRS CapEx depreciation.</li>
                <li><strong>Statistical horizon:</strong> Reflects a single <code>50,400 s</code> (14-hr dual-shift) run without unscheduled breakdowns (MTBF/MTTR) or setup changeovers. Next iteration runs multi-seed Experimenter replications and evaluates mixed equipment tiers (e.g., relaxing <code>Welding</code> from Level 3 to Level 2).</li>
              </ul>
            </div>

            <div class="repro-strip">
              <div><strong>Verify ledger:</strong> <code>python3 -m unittest -v raspberry-pi-cps/tests/test_cps_logic.py</code></div>
              <div class="code-links">
                <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/flexsim-digital-twin/station_parameters_and_utilization.csv" target="_blank" rel="noopener">Station CSV &nearr;</a>
                <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/flexsim-digital-twin/simulation_results_summary.json" target="_blank" rel="noopener">Ledger JSON &nearr;</a>
              </div>
            </div>

            <nav class="pager-nav" aria-label="Case Study Pagination">
              <a class="pager-link" href="raspberry-pi-edge-cps.html">
                <div class="pager-dir">&larr; Previous</div>
                <div class="pager-title">02 &middot; Raspberry Pi 5 + Hailo-8L CPS</div>
              </a>
              <a class="pager-link next" href="../index.html">
                <div class="pager-dir">Overview &rarr;</div>
                <div class="pager-title">Back to All Work</div>
              </a>
            </nav>
          </section>
        </div>
      </div>
    </div>
  </main>

{render_footer("editorial-container")}
  <script src="../assets/lightbox.js?v={JS_VER}"></script>
</body>
</html>
"""


def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    PROJECTS_DIR.mkdir(parents=True, exist_ok=True)

    vision_rows = load_vision_rows()
    v2_bench, v2_mpdd = load_v2_data()
    flex_summary, flex_rows = load_flexsim_data()
    fin = flex_summary["financial_outcomes"]

    vision_tbody = build_vision_table(vision_rows)
    v1_v2_compact_tbody = build_v1_vs_v2_compact_table(v2_bench)
    v1_v2_full_tbody = build_v1_vs_v2_table(v2_bench)
    mpdd_tbody = build_mpdd_table(v2_mpdd)
    flex_tbody = build_flexsim_table(flex_rows)

    outputs = {
        DOCS_DIR / "index.html": render_index(fin),
        PROJECTS_DIR / "casting-vision-qa.html": render_vision_page(
            vision_tbody, v1_v2_compact_tbody, v1_v2_full_tbody, mpdd_tbody
        ),
        PROJECTS_DIR / "raspberry-pi-edge-cps.html": render_rpi_page(),
        PROJECTS_DIR / "flexsim-factory-des.html": render_flexsim_page(fin, flex_tbody),
    }

    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8")
        print(f"Built {path.relative_to(REPO_ROOT)} ({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
