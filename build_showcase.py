"""Deterministic 4-page static HTML generator for the Smart Manufacturing, Edge AI
& Machine Vision Engineering Portfolio:
  - docs/index.html                         (Focused 2-screen landing hub with horizontal showcase cards)
  - docs/projects/casting-vision-qa.html    (Case Study 01: Metal Casting AOI & DeepSeek AI Agent)
  - docs/projects/raspberry-pi-edge-cps.html(Case Study 02: Raspberry Pi 5 + Hailo-8L Multi-Bus CPS)
  - docs/projects/flexsim-factory-des.html  (Case Study 03: FlexSim 3D DES Factory Model)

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
PROJECTS_DIR = DOCS_DIR / "projects"
VISION_DIR = DOCS_DIR / "assets" / "vision"
VISION_CSV = VISION_DIR / "sensitivity_800_heldout.csv"
V2_BENCH_JSON = VISION_DIR / "v1_vs_v2_casting_benchmark_merged.json"
V2_MPDD_JSON = VISION_DIR / "mpdd_cross_shape_summary.json"
FLEX_JSON = REPO_ROOT / "flexsim-digital-twin" / "simulation_results_summary.json"
FLEX_CSV = REPO_ROOT / "flexsim-digital-twin" / "station_parameters_and_utilization.csv"
BASE_URL = "https://coderplayer66.github.io/smart-manufacturing-portfolio"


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


def build_v1_vs_v2_table(bench: dict) -> str:
    display_names = {
        "V1_OpenCV_Polar_C2_Baseline": "V1: OpenCV Polar C2 (Preserved Baseline)",
        "V2_Patchcore_256x256": "V2: PatchCore 256×256 (Balanced Edge)",
        "V2_Patchcore_512x512": "V2: PatchCore 512×512 (Safety-First Recall)",
        "V2_EfficientAd_256x256": "V2: EfficientAD 256×256 (Checkpoint Eval)",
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


def render_footer() -> str:
    return """  <footer id="contact" class="site-footer">
    <div class="container footer-inner">
      <div class="footer-copy">
        <strong>Zhikang Xu</strong> &middot; Hardware, Machine Vision &amp; Smart Manufacturing Portfolio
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
    <div class="article-container topbar-inner">
      <a class="back-link" href="../index.html">&larr; All Projects</a>
      <nav class="nav-links" aria-label="Case Study Navigation">
        {link("casting-vision-qa", "01 Vision QA")}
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
  <meta name="description" content="Focused engineering portfolio of Zhikang Xu featuring iterative industrial AOI (V1 OpenCV Polar to V2 Anomalib PatchCore 97.78% F1 / 0.38% FNR + MPDD cross-shape proof), Raspberry Pi 5 + Hailo-8L multi-bus edge sensing, and FlexSim 3D DES factory modeling.">
  <meta property="og:title" content="Zhikang Xu | Machine Vision, Edge AI Hardware &amp; Factory Simulation">
  <meta property="og:description" content="Three verifiable engineering case studies across computer-vision inspection, embedded edge-AI hardware, and 3D discrete-event production simulation.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{BASE_URL}/">
  <link rel="stylesheet" href="assets/style.css">
</head>
<body>
  <header class="topbar">
    <div class="container topbar-inner">
      <a class="brand" href="#top">
        <span>Zhikang Xu</span>
        <span class="brand-sub">/ Engineering Portfolio</span>
      </a>
      <nav class="nav-links" aria-label="Primary Navigation">
        <a href="#projects">Projects</a>
        <a href="https://github.com/Coderplayer66/smart-manufacturing-portfolio" target="_blank" rel="noopener">GitHub</a>
        <a href="https://www.linkedin.com/in/zhikang-xu" target="_blank" rel="noopener">LinkedIn</a>
        <a href="mailto:zhikangxu66@gmail.com">Email</a>
      </nav>
    </div>
  </header>

  <main id="top">
    <section class="hub-hero">
      <div class="container">
        <span class="eyebrow">Hardware &middot; Computer Vision &middot; Smart Manufacturing</span>
        <h1>Machine Vision, Edge AI Hardware &amp; Factory Simulation</h1>
        <p class="hub-lead">
          Selected engineering prototypes bridging physical sensing hardware, automated optical inspection, and discrete-event production modeling &mdash; each backed by executable code, offline tests, and reproducible benchmarks.
        </p>
        <div class="hub-actions">
          <a class="btn btn-primary" href="#projects">View 3 Case Studies &darr;</a>
          <a class="btn" href="https://github.com/Coderplayer66" target="_blank" rel="noopener">GitHub (@Coderplayer66)</a>
          <a class="btn" href="https://www.linkedin.com/in/zhikang-xu" target="_blank" rel="noopener">LinkedIn</a>
          <a class="btn" href="mailto:zhikangxu66@gmail.com">zhikangxu66@gmail.com</a>
        </div>
      </div>
    </section>

    <section id="projects" class="projects-section" aria-labelledby="projects-heading">
      <div class="container">
        <div class="section-bar">
          <h2 id="projects-heading">Selected Case Studies</h2>
          <p>Click any project to inspect system schematics, full test tables, and engineering trade-offs.</p>
        </div>

        <div class="flagship-stack">
          <!-- Card 01 -->
          <article class="flagship-card">
            <a class="flagship-media" href="projects/casting-vision-qa.html" aria-label="Open Case Study 01: Iterative Metal Surface AOI (V1 to V2)">
              <img src="assets/covers/cover_01_casting_vision.png" alt="Side-by-side optical inspection comparison showing PASS clean pump impeller and FAIL pinhole defect localization">
            </a>
            <div class="flagship-body">
              <div>
                <div class="flagship-meta">
                  <span class="flagship-index">01 &middot; Iterative Machine Vision (V1 &rarr; V2)</span>
                  <span class="flagship-scope">Casting AOI + 3 MPDD Shapes</span>
                </div>
                <h3><a href="projects/casting-vision-qa.html">Metal Surface AOI &amp; De-Hallucinated QA Agent (OpenCV &rarr; Anomalib v2)</a></h3>
                <p class="flagship-summary">
                  Preserved V1 polar-unwrap CPU baseline (90.21% F1, 10.2 ms), audited dataset leakage, and built an isolated shape-agnostic V2 PatchCore/EfficientAD pipeline cutting miss rate to 0.38% and generalizing across 3 MPDD metal shapes.
                </p>
              </div>

              <div class="metric-strip" aria-label="Key Vision Metrics">
                <div>
                  <div class="metric-item-val">97.78%</div>
                  <div class="metric-item-lbl">V2 PatchCore F1</div>
                </div>
                <div>
                  <div class="metric-item-val">0.38% FNR</div>
                  <div class="metric-item-lbl">vs. 8.85% in V1</div>
                </div>
                <div>
                  <div class="metric-item-val">0.991</div>
                  <div class="metric-item-lbl">MPDD Pixel AUROC</div>
                </div>
              </div>

              <div>
                <div class="tag-row">
                  <span class="tag">OpenCV (V1)</span>
                  <span class="tag">Anomalib v2</span>
                  <span class="tag">PatchCore</span>
                  <span class="tag">MPDD Cross-Shape</span>
                  <span class="tag">DeepSeek Guardrail</span>
                </div>
                <div class="flagship-cta" style="margin-top:0.7rem;">
                  <a class="btn btn-primary" href="projects/casting-vision-qa.html">Read V1 &rarr; V2 Study &rarr;</a>
                  <a class="btn btn-ghost" href="https://github.com/Coderplayer66/industrial-vision-qc-v2" target="_blank" rel="noopener">V2 Code &nearr;</a>
                  <a class="btn btn-ghost" href="https://github.com/Coderplayer66/industrial-vision-qc" target="_blank" rel="noopener">V1 Baseline &nearr;</a>
                </div>
              </div>
            </div>
          </article>

          <!-- Card 02 -->
          <article class="flagship-card">
            <a class="flagship-media" href="projects/raspberry-pi-edge-cps.html" aria-label="Open Case Study 02: Raspberry Pi 5 + Hailo-8L Prototype">
              <img src="assets/covers/cover_02_rpi_edge_hw.png" alt="Macro hardware bento showing Raspberry Pi 5 with lit Sense HAT v2 RGB LED matrix, Hailo-8L PCIe NPU chip, and SPI PN532 NFC HAT">
            </a>
            <div class="flagship-body">
              <div>
                <div class="flagship-meta">
                  <span class="flagship-index">02 &middot; Edge AI &amp; Embedded Sensing</span>
                  <span class="flagship-scope">Multi-Bus Hardware Validation</span>
                </div>
                <h3><a href="projects/raspberry-pi-edge-cps.html">Raspberry Pi 5 + Hailo-8L Multi-Bus Sensing &amp; Edge NPU</a></h3>
                <p class="flagship-summary">
                  Modular hardware validation combining Hailo-8L Model Zoo PCIe/CSI-2 throughput benchmarking, I2C-to-SPI bus contention isolation on PN532 NFC, QR/Barcode decoding, and hysteresis thermal control backed by mocked offline tests.
                </p>
              </div>

              <div class="metric-strip" aria-label="Key Embedded Metrics">
                <div>
                  <div class="metric-item-val">30.01 FPS</div>
                  <div class="metric-item-lbl">Model Zoo NPU</div>
                </div>
                <div>
                  <div class="metric-item-val">SPI0 Bus</div>
                  <div class="metric-item-lbl">NFC Isolation</div>
                </div>
                <div>
                  <div class="metric-item-val">1.5&deg;C Band</div>
                  <div class="metric-item-lbl">Hysteresis + Mock CI</div>
                </div>
              </div>

              <div>
                <div class="tag-row">
                  <span class="tag">Raspberry Pi 5</span>
                  <span class="tag">Hailo-8L NPU</span>
                  <span class="tag">SPI / I2C / GPIO</span>
                  <span class="tag">Sense HAT v2</span>
                  <span class="tag">Mock Unit Tests</span>
                </div>
                <div class="flagship-cta" style="margin-top:0.7rem;">
                  <a class="btn btn-primary" href="projects/raspberry-pi-edge-cps.html">Read Case Study &rarr;</a>
                  <a class="btn btn-ghost" href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/tree/main/raspberry-pi-cps/src" target="_blank" rel="noopener">Scripts &nearr;</a>
                  <a class="btn btn-ghost" href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/raspberry-pi-cps/tests/test_cps_logic.py" target="_blank" rel="noopener">Tests &nearr;</a>
                </div>
              </div>
            </div>
          </article>

          <!-- Card 03 -->
          <article class="flagship-card">
            <a class="flagship-media" href="projects/flexsim-factory-des.html" aria-label="Open Case Study 03: FlexSim 3D DES Factory Model">
              <img src="assets/covers/cover_03_flexsim_des.png" alt="Clean FlexSim 3D discrete-event factory viewport showing dual ASRS racks, robotic metal line, fabric line, and final assembly">
            </a>
            <div class="flagship-body">
              <div>
                <div class="flagship-meta">
                  <span class="flagship-index">03 &middot; 3D Discrete-Event Simulation</span>
                  <span class="flagship-scope">50,400 s Dual-Shift Window</span>
                </div>
                <h3><a href="projects/flexsim-factory-des.html">Folding-Frame Production Line 3D DES Model in FlexSim</a></h3>
                <p class="flagship-summary">
                  Digital-twin-ready 3D discrete-event factory model uniting tubular frame fabrication, fabric sewing, dual rack-dedicated ASRS cranes, and 7 stochastic workstations to eliminate blocking and evaluate cost-capacity tiers.
                </p>
              </div>

              <div class="metric-strip" aria-label="Key Simulation Metrics">
                <div>
                  <div class="metric-item-val">+{fin['simulated_operating_surplus']:,}</div>
                  <div class="metric-item-lbl">Sim. Surplus (Units)</div>
                </div>
                <div>
                  <div class="metric-item-val">0% Blocked</div>
                  <div class="metric-item-lbl">All 3 Material Sources</div>
                </div>
                <div>
                  <div class="metric-item-val">61.68%</div>
                  <div class="metric-item-lbl">Direct Model Margin</div>
                </div>
              </div>

              <div>
                <div class="tag-row">
                  <span class="tag">FlexSim 3D DES</span>
                  <span class="tag">Dual-ASRS Cranes</span>
                  <span class="tag">Stochastic Queueing</span>
                  <span class="tag">Bottleneck Analysis</span>
                </div>
                <div class="flagship-cta" style="margin-top:0.7rem;">
                  <a class="btn btn-primary" href="projects/flexsim-factory-des.html">Read Case Study &rarr;</a>
                  <a class="btn btn-ghost" href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/flexsim-digital-twin/station_parameters_and_utilization.csv" target="_blank" rel="noopener">Station CSV &nearr;</a>
                  <a class="btn btn-ghost" href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/flexsim-digital-twin/simulation_results_summary.json" target="_blank" rel="noopener">Ledger JSON &nearr;</a>
                </div>
              </div>
            </div>
          </article>
        </div>
      </div>
    </section>

    <section class="principles-section" aria-label="Engineering Evidence Standards">
      <div class="container">
        <div class="principles-grid">
          <div class="principle-item">
            <h3>Reproducible Benchmarks</h3>
            <p>Every reported metric maps directly to an executable Python script, hardware-agnostic unit test, or structured CSV/JSON ledger in GitHub.</p>
          </div>
          <div class="principle-item">
            <h3>Hardware &amp; Plant Evidence</h3>
            <p>All visuals come directly from real submersible pump castings, physical Raspberry Pi 5 + Hailo-8L hardware benches, and FlexSim simulation runs.</p>
          </div>
          <div class="principle-item">
            <h3>Explicit Scope &amp; Trade-offs</h3>
            <p>Each case study states exact benchmark boundaries, false-positive failure modes, and what is required for factory-floor deployment.</p>
          </div>
        </div>
      </div>
    </section>
  </main>

{render_footer()}
</body>
</html>
"""


def render_vision_page(vision_tbody: str, v1_v2_tbody: str, mpdd_tbody: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Case Study 01: Metal Surface AOI &amp; V1 &rarr; V2 Iteration | Zhikang Xu</title>
  <meta name="description" content="Iterative industrial AOI upgrade from V1 OpenCV polar unwrap (90.21% F1, 10.2 ms CPU) to V2 shape-agnostic Anomalib v2 PatchCore/EfficientAD (97.78% F1, 0.38% FNR, MPDD cross-shape proof &amp; de-hallucinated DeepSeek QA).">
  <link rel="stylesheet" href="../assets/style.css">
</head>
<body>
{render_subpage_header("casting-vision-qa")}

  <main>
    <section class="article-hero">
      <div class="article-container">
        <div class="article-kicker">
          <span class="eyebrow" style="margin:0;">Case Study 01 &middot; Iterative Automated Optical Inspection (V1 &rarr; V2)</span>
          <span class="flagship-scope">Preserved V1 Control + Isolated V2 Repo &middot; 2026</span>
        </div>
        <h1>Metal Surface AOI &amp; De-Hallucinated QA Agent (V1 Polar OpenCV &rarr; V2 Anomalib)</h1>
        <div class="verdict-callout">
          <strong>30-Second Evolution Verdict:</strong> Built an explainable <strong>V1 rule-based polar-unwrap OpenCV baseline</strong> (<code>90.21% F1</code>, <code>8.85% FNR</code>, <code>21.56% FPR</code>, <code>10.24 ms CPU</code> on 800 pump castings), diagnosed its four structural ceilings, and engineered an isolated <strong>V2 shape-agnostic <code>anomalib</code> v2 pipeline</strong> (<code>Patchcore</code> &amp; <code>EfficientAd</code> on raw Cartesian images). V2 lifted F1 to <strong>97.19%&ndash;97.78%</strong>, slashed miss rate from <strong>8.85% down to 0.38%</strong> (1 missed defect out of 265), generalized unchanged across 3 non-circular <strong>MPDD</strong> metal parts (<strong>0.9714&ndash;0.9912 Pixel AUROC</strong>), and closed LLM metrology hallucination with an automated <code>calibrated: false</code> guardrail.
        </div>

        <div class="article-metrics">
          <div class="article-metric-box">
            <div class="article-metric-val">97.78% F1</div>
            <div class="article-metric-lbl">V2 PatchCore 512 (vs. 90.21% V1)</div>
          </div>
          <div class="article-metric-box">
            <div class="article-metric-val">0.38% FNR</div>
            <div class="article-metric-lbl">Miss Rate Cut 8.85% &rarr; 0.38%</div>
          </div>
          <div class="article-metric-box">
            <div class="article-metric-val">0.971&ndash;0.991</div>
            <div class="article-metric-lbl">MPDD Cross-Shape Pixel AUROC</div>
          </div>
          <div class="article-metric-box">
            <div class="article-metric-val">10.24 ms</div>
            <div class="article-metric-lbl">Preserved V1 Single-CPU Control</div>
          </div>
        </div>

        <div class="toc-bar">
          <div class="toc-links">
            <a href="#v1-baseline">1. V1 Baseline</a>
            <a href="#iteration-thinking">2. V1 &rarr; V2 Thinking</a>
            <a href="#v1-v2-results">3. V1 vs. V2 Results</a>
            <a href="#mpdd-cross-shape">4. MPDD Cross-Shape</a>
            <a href="#agent">5. De-Hallucinated QA</a>
            <a href="#tradeoffs">6. Limitations</a>
          </div>
          <div class="flagship-cta">
            <a class="btn btn-primary" href="https://github.com/Coderplayer66/industrial-vision-qc-v2" target="_blank" rel="noopener">V2 Repository &nearr;</a>
            <a class="btn" href="https://github.com/Coderplayer66/industrial-vision-qc" target="_blank" rel="noopener">V1 Baseline &nearr;</a>
            <a class="btn" href="https://coderplayer66.github.io/industrial-vision-qc/" target="_blank" rel="noopener">V1 Live Demo &nearr;</a>
          </div>
        </div>
      </div>
    </section>

    <div class="article-body">
    <!-- SECTION 1: V1 PRESERVED BASELINE -->
    <section id="v1-baseline" class="article-section">
      <div class="article-container">
        <div class="section-label">Stage 01 &middot; Preserved Control Group &amp; Bottleneck Diagnosis</div>
        <h2>V1 OpenCV Polar Baseline: Fast &amp; Explainable, Yet Bounded by Four Ceilings</h2>

        <div class="two-col" style="margin-bottom:1.5rem;">
          <div class="prose">
            <h3>What V1 Solved Well (Preserved Untouched)</h3>
            <p>
              Machined grey-iron pump impellers carry strong concentric lathe grooves that trigger false contours under standard Cartesian Canny/Otsu filters. V1 exploited rotational symmetry via dual-center Hough localization and <code>(&theta;, r)</code> polar unwrapping so 1D angular median subtraction erased 360&deg; lathe rings in <strong>10.24 ms/img on a single CPU core</strong> with zero neural weights.
            </p>
            <ul>
              <li><strong>Zero-Leakage V1 Split:</strong> Tuned on first 250 images/class; evaluated on <strong>800 held-out <code>512&times;512</code> castings</strong> (<code>269 ok</code>, <code>531 defect</code>), reaching <code>86.88% Acc</code> / <code>91.15% Recall</code> / <code>90.21% F1</code>.</li>
              <li><strong>Ablation Evidence:</strong> Removing the outer-rim notch gate (<code>A1</code>) pushed specificity to <code>95.54%</code> but dropped recall by <code>13.37 pp</code> (<code>91.15% &rarr; 77.78%</code>).</li>
            </ul>
          </div>
          <div class="prose">
            <h3>Four Structural Ceilings Motivating V2</h3>
            <ul>
              <li><strong>Precision/Recall Ceiling:</strong> Asymmetric outer-chamfer glare triggered <strong>21.56% overkill</strong> (<code>58/269</code> OK castings), while narrow hairline cracks (<code>&lt;2 px</code>) caused <strong>8.85% miss rate</strong> (<code>47/531</code> defects).</li>
              <li><strong>Hard Circular Geometry Lock-In:</strong> <code>warpPolar</code> fails completely on non-axisymmetric stamped brackets, flat metal plates, or tube bundles.</li>
              <li><strong>Dataset Leakage Hazard:</strong> Kaggle&apos;s pre-augmented <code>300&times;300</code> casting split uses rotated/flipped copies; training neural models without a leakage audit invalidates accuracy numbers.</li>
              <li><strong>LLM Metrology Hallucination:</strong> Passing uncalibrated pixel descriptors to DeepSeek caused fabricated physical dimensions (e.g., <code>0.8 mm</code>) and unmeasured sand moisture percentages.</li>
            </ul>
          </div>
        </div>

        <figure class="figure-stage">
          <div class="figure-frame">
            <img src="../assets/vision/fig1_real_casting_aoi_pipeline.png" alt="V1 four-stage OpenCV polar unwrap inspection strip on defective pump casting cast_def_0_4026.jpeg" data-zoomable data-caption="V1 Baseline Pipeline (cast_def_0_4026.jpeg): Raw casting -> Dual-center polar unwrap -> 1D angular median lathe removal -> 4 localized defects at 10.24 ms CPU.">
            <span class="zoom-hint">Click to enlarge</span>
          </div>
          <figcaption class="fig-caption">
            <strong>V1 Control Group Baseline:</strong> Unwrapping <code>cast_def_0_4026.jpeg</code> into polar space strips concentric machining marks cleanly at <code>10.24 ms</code> CPU, serving as our preserved comparison anchor for V2.
          </figcaption>
        </figure>

        <figure class="figure-stage">
          <div class="figure-frame">
            <img src="../assets/vision/fig2_casting_sensitivity_and_confusion.png" alt="V1 800-image held-out confusion matrix and 5-configuration operating threshold sensitivity and rim ablation chart" loading="lazy" data-zoomable data-caption="V1 Quantitative Diagnosis (n=800): Confusion matrix under C2 balanced defaults plus 5-profile sensitivity sweep and rim-gate ablation.">
            <span class="zoom-hint">Click to enlarge</span>
          </div>
          <figcaption class="fig-caption">
            <strong>Why Threshold Tuning Alone Wasn&apos;t Enough:</strong> Across 5 V1 operating profiles (<code>C1&ndash;C4</code> &amp; <code>A1</code>), suppressing chamfer glare sharply degrades defect recall, proving that overcoming V1&apos;s ceiling required switching from hand-tuned radial rules to unsupervised patch representation learning.
          </figcaption>
        </figure>

        <details style="margin-bottom:0.4rem;">
          <summary style="cursor:pointer;font-size:0.86rem;font-weight:700;color:var(--accent);padding:0.35rem 0;">Expand V1 5-Configuration Threshold Sensitivity &amp; Rim Ablation Table (n = 800)</summary>
          <div class="table-wrap" style="margin-top:0.65rem;margin-bottom:0;">
            <table aria-label="V1 800-Image Held-Out Threshold Sensitivity and Ablation Table">
              <thead>
                <tr>
                  <th>V1 Operating Profile (n = 800 Held-Out)</th>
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
        </details>
      </div>
    </section>

    <!-- SECTION 2: V1 -> V2 PERSONAL ITERATION THINKING -->
    <section id="iteration-thinking" class="article-section">
      <div class="article-container">
        <div class="section-label">Stage 02 &middot; Engineering Iteration &amp; Design Reasoning</div>
        <h2>How I Engineered V2: Data Governance, Architecture Shift &amp; Guardrails</h2>
        <p style="margin:0 0 1.35rem;font-size:0.93rem;color:var(--ink-secondary);">
          To keep the V1 baseline intact for fair side-by-side evaluation, I created an isolated V2 codebase (<code>industrial-vision-qc-v2</code>) built on <strong><code>anomalib</code> v2 APIs</strong> (<code>Patchcore</code> &amp; <code>EfficientAd</code>) using raw Cartesian images (no polar unwrapping) and enforcing the shop-floor principle: <strong>one unmodified codebase, one isolated memory bank per part geometry</strong>.
        </p>

        <div class="decision-grid">
          <div class="decision-card">
            <div class="decision-step">Decision 01 &middot; Data Audit &amp; pHash Pitfall</div>
            <h3>Exposed Kaggle 300&times;300 Leakage &amp; Fixed Silhouette Collisions</h3>
            <p>
              Running D4 rotation/flip-invariant 64-bit DCT pHash proved that Kaggle&apos;s pre-augmented <code>300&times;300</code> split suffers <strong>100.0%</strong> (<code>262/262</code>) good and <strong>98.68%</strong> (<code>447/453</code>) defect train/test leakage&mdash;so it was rejected outright. On raw <code>512&times;512</code>, I uncovered a subtle failure mode: global pHash at <code>dist &le; 6</code> flagged <strong>95.54%</strong> (<code>257/269</code>) of distinct good castings because circular ring silhouettes share nearly identical low-frequency DCT hashes. A 4-tier sweep (<code>dist = 0, 2, 4, 6</code>) resolved this by quarantining exact perceptual duplicates (<code>dist &le; 0</code>: 51 good + 2 defect), yielding <code>747</code> audited test parts.
            </p>
          </div>
          <div class="decision-card">
            <div class="decision-step">Decision 02 &middot; Compute-vs-Safety Frontier</div>
            <h3>Quantified the 256&times;256 vs. 512&times;512 Resolution Trade-Off</h3>
            <p>
              At <code>256&times;256</code>, Cartesian <code>Patchcore</code> cut casting miss rate from <code>8.85%</code> to <strong>2.26%</strong> in <code>39.55 ms</code> using <code>3.25 GB</code> VRAM (<code>97.19% F1</code>). Doubling input resolution to <code>512&times;512</code> crushed miss rate by another 83% to <strong>0.38%</strong> (just 1 missed defect out of 265, scoring <code>0.496</code> right on the <code>0.50</code> threshold), at the cost of <strong>11.4&times; latency</strong> (<code>450.16 ms</code>) and <strong>4.0&times; VRAM</strong> (<code>12.94 GB</code>)&mdash;giving manufacturing engineers a clear edge-vs-safety operating curve.
            </p>
          </div>
          <div class="decision-card">
            <div class="decision-step">Decision 03 &middot; Zero-Rule Cross-Shape Transfer</div>
            <h3>Proved Generalization Without Mixing Part Geometries</h3>
            <p>
              Mixing heterogeneous parts into one memory bank blurs normal feature boundaries. Instead, I kept the exact same Cartesian <code>Patchcore 256&times;256</code> code unchanged and fit strictly separate memory banks for 3 non-circular <strong>MPDD</strong> metal parts&mdash;achieving <strong>1.0000 Image AUROC / 0.00% FPR</strong> on <code>metal_plate</code> and <strong>0.9714&ndash;0.9912 Pixel AUROC</strong> across all three shapes.
            </p>
          </div>
          <div class="decision-card">
            <div class="decision-step">Decision 04 &middot; Metrology De-Hallucination</div>
            <h3>Pixel-Grounded JSON Schema + Regex Hallucination Blocker</h3>
            <p>
              <code>mask_to_json.py</code> extracts connected components from <code>pred_mask</code> &amp; <code>anomaly_map</code>, filters 1-px noise specks, and emits explicit <code>calibrated: false, mm_per_px: null, unit: &quot;px&quot;</code> metadata. <code>deepseek_qa_v2.py</code> pairs strict uncalibrated system prompts with a regex validator that blocks fabricated <code>mm</code>, <code>&plusmn;</code> tolerances, furnace <code>&deg;C</code>, and sand moisture <code>%</code>.
            </p>
          </div>
        </div>

        <div class="svg-stage">
          <svg viewBox="0 0 960 132" role="img" aria-label="V2 shape-agnostic anomaly detection architecture from audited raw Cartesian image through Anomalib v2 PatchCore or EfficientAD, OpenCV connected-component JSON bridge, and de-hallucinated DeepSeek QA validator">
            <rect x="8" y="20" width="154" height="88" rx="8" fill="#ffffff" stroke="#d4d0c5" stroke-width="1.5"/>
            <text x="85" y="46" text-anchor="middle" font-size="11.5" font-weight="700" fill="#161615">1. Audited Input</text>
            <text x="85" y="65" text-anchor="middle" font-size="10" fill="#43423e">Raw Cartesian Image</text>
            <text x="85" y="81" text-anchor="middle" font-size="9.5" fill="#76746e">No Polar Unwrap &middot; D4 Audit</text>
            <text x="85" y="96" text-anchor="middle" font-size="9.5" fill="#c2410c">Isolated Per-Part SKU</text>

            <line x1="162" y1="64" x2="186" y2="64" stroke="#c2410c" stroke-width="2"/>
            <polygon points="186,59 196,64 186,69" fill="#c2410c"/>

            <rect x="198" y="20" width="194" height="88" rx="8" fill="#fff7ed" stroke="#c2410c" stroke-width="1.6"/>
            <text x="295" y="46" text-anchor="middle" font-size="11.5" font-weight="700" fill="#161615">2. Anomalib v2 Model</text>
            <text x="295" y="65" text-anchor="middle" font-size="10" fill="#c2410c">Patchcore (256/512) / EfficientAd</text>
            <text x="295" y="81" text-anchor="middle" font-size="9.5" fill="#43423e">Normal-Only Memory Bank</text>
            <text x="295" y="96" text-anchor="middle" font-size="9.5" fill="#76746e">batch.anomaly_map + pred_mask</text>

            <line x1="392" y1="64" x2="416" y2="64" stroke="#c2410c" stroke-width="2"/>
            <polygon points="416,59 426,64 416,69" fill="#c2410c"/>

            <rect x="428" y="20" width="186" height="88" rx="8" fill="#ffffff" stroke="#d4d0c5" stroke-width="1.5"/>
            <text x="521" y="46" text-anchor="middle" font-size="11.5" font-weight="700" fill="#161615">3. mask_to_json.py</text>
            <text x="521" y="65" text-anchor="middle" font-size="10" fill="#43423e">Connected Components (OpenCV)</text>
            <text x="521" y="81" text-anchor="middle" font-size="9.5" fill="#76746e">BBox &middot; Area Ratio &middot; Quadrant</text>
            <text x="521" y="96" text-anchor="middle" font-size="9.5" fill="#b45309">calibrated: false &middot; unit: px</text>

            <line x1="614" y1="64" x2="638" y2="64" stroke="#141413" stroke-width="2"/>
            <polygon points="638,59 648,64 638,69" fill="#141413"/>

            <rect x="650" y="20" width="302" height="88" rx="8" fill="#141413" stroke="#141413" stroke-width="1.5"/>
            <text x="801" y="46" text-anchor="middle" font-size="11.5" font-weight="700" fill="#f5f4ef">4. deepseek_qa_v2.py (De-Hallucinated)</text>
            <text x="801" y="65" text-anchor="middle" font-size="10" fill="#fed7aa">Blocks fabricated mm / &plusmn; tol / &deg;C / moisture %</text>
            <text x="801" y="81" text-anchor="middle" font-size="9.5" fill="#d4d0c5">Regex Post-Check + Unverified Hypothesis Tag</text>
            <text x="801" y="96" text-anchor="middle" font-size="9.5" fill="#a8a29e">Env DEEPSEEK_API_KEY &middot; 9/9 Unit Tests</text>
          </svg>
        </div>
      </div>
    </section>

    <!-- SECTION 3: V1 VS V2 BENCHMARK & VISUAL FAILURE DISCOVERY -->
    <section id="v1-v2-results" class="article-section">
      <div class="article-container">
        <div class="section-label">Stage 03 &middot; Quantitative Comparison &amp; Failure-Case Discovery</div>
        <h2>V1 vs. V2 Casting Benchmark &amp; What Inspecting V2 Errors Revealed</h2>

        <figure class="figure-stage">
          <div class="figure-frame">
            <img src="../assets/vision/fig3_v1_vs_v2_iteration_benchmark.png" alt="Two-panel chart comparing V1 OpenCV Polar against V2 EfficientAD and PatchCore on circular castings, and MPDD cross-shape Image and Pixel AUROC" loading="lazy" data-zoomable data-caption="V1 vs. V2 Iteration Benchmark: Left compares F1, FNR (miss rate), and FPR (overkill) across V1 Polar and V2 Anomalib models; Right shows zero-rule MPDD cross-shape Image &amp; Pixel AUROC.">
            <span class="zoom-hint">Click to enlarge</span>
          </div>
          <figcaption class="fig-caption">
            <strong>What this tells you:</strong> Replacing circular heuristics with Cartesian <code>Patchcore</code> lifts F1 from <code>90.2%</code> to <code>97.2%&ndash;97.8%</code>, cuts FNR from <code>8.85%</code> down to <code>0.38%</code>, and more than halves FPR, while transferring unchanged to three non-circular MPDD shapes above <code>97.1%</code> Pixel AUROC.
          </figcaption>
        </figure>

        <div class="table-wrap">
          <table aria-label="V1 vs V2 Circular Casting Unified Benchmark Table">
            <thead>
              <tr>
                <th>Model Configuration</th>
                <th class="num-right">n_test</th>
                <th class="num-right">Acc</th>
                <th class="num-right">F1</th>
                <th class="num-right">FNR (Miss)</th>
                <th class="num-right">FPR (Overkill)</th>
                <th class="num-right">Img AUROC</th>
                <th class="num-right">TP/TN/FP/FN</th>
                <th class="num-right">Latency</th>
                <th class="num-right">Peak VRAM</th>
              </tr>
            </thead>
            <tbody>
              {v1_v2_tbody}
            </tbody>
          </table>
        </div>
        <p class="disclosure-note">
          <strong>Required Split &amp; Hardware Disclosures:</strong> (1) V1 reflects the full <code>n = 800</code> held-out split (<code>269 good + 531 defect</code>). After quarantining 53 exact D4 perceptual duplicates (<code>747</code> images remaining), <code>anomalib</code> <code>Folder</code>&apos;s default <code>val_split_ratio = 0.5</code> produced <code>n = 374</code> (<code>109 good + 265 defect</code>) for V2 test evaluation. (2) <code>*V2 EfficientAD 256&times;256</code> was evaluated from a saved Lightning checkpoint (peak VRAM was not logged during checkpoint-only eval).
        </p>

        <figure class="figure-stage panel-card">
          <div class="figure-frame">
            <img src="../assets/vision/v2_casting_v1fn_caught.jpg" alt="PatchCore 512 three-panel output on defective casting cast_def_0_4708.jpeg pinpointing the flange cavity with score 0.785" loading="lazy" data-zoomable data-caption="V2 PatchCore 512x512 on cast_def_0_4708.jpeg (score=0.785): Clean Cartesian localization on the flange cavity with zero polar unwrapping.">
            <span class="zoom-hint">Click to enlarge</span>
          </div>
          <figcaption class="fig-caption">
            <strong>Defect Localization Without Polar Rules (<code>cast_def_0_4708.jpeg</code>, <code>score = 0.785</code>):</strong> Raw Cartesian <code>Patchcore 512&times;512</code> suppresses concentric turning marks implicitly via patch memory matching and isolates the flange cavity cleanly.
          </figcaption>
        </figure>

        <figure class="figure-stage panel-card">
          <div class="figure-frame">
            <img src="../assets/vision/v2_casting_border_fp_insight.jpg" alt="PatchCore 512 false positive cast_ok_0_9591.jpeg showing cool blue zero anomaly on the casting surface while red activations appear strictly along top and bottom border padding streaks" loading="lazy" data-zoomable data-caption="Root-Cause Insight on V2 False Positives (cast_ok_0_9591.jpeg, y_true=0, score=0.645): The machined casting surface itself stays cool blue (zero error); red false activations sit strictly on outer background border-replication streaks.">
            <span class="zoom-hint">Click to enlarge</span>
          </div>
          <figcaption class="fig-caption">
            <strong>Key Diagnostic Discovery Behind V2&apos;s Remaining FPR (<code>cast_ok_0_9591.jpeg</code>, <code>y_true = 0</code>, <code>score = 0.645</code>):</strong> Inspecting V2 false positives revealed <strong>zero anomaly heat on the metal casting itself</strong>&mdash;every red activation sits along top/bottom background border-replication streaks introduced during frame shifts. Adding a simple 5% border crop or foreground ROI mask in V3 eliminates these background triggers without re-introducing circular geometry assumptions.
          </figcaption>
        </figure>
      </div>
    </section>

    <!-- SECTION 4: MPDD CROSS-SHAPE GENERALIZATION -->
    <section id="mpdd-cross-shape" class="article-section">
      <div class="article-container">
        <div class="section-label">Stage 04 &middot; Cross-Shape Generalization Proof</div>
        <h2>Zero-Code-Change Validation Across 3 Non-Circular MPDD Metal Parts</h2>
        <p style="margin:0 0 1.25rem;font-size:0.93rem;color:var(--ink-secondary);">
          To prove V2 truly escaped V1&apos;s circular lock-in, the exact same Cartesian <code>Patchcore 256&times;256</code> routine ran independently on three isolated <strong>MPDD</strong> industrial metal geometries (separate memory bank per SKU, 100% pixel ground-truth mask parity):
        </p>

        <div class="table-wrap">
          <table aria-label="MPDD Cross-Shape PatchCore 256x256 Verification Table">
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
                <th class="num-right">Latency (GPU)</th>
              </tr>
            </thead>
            <tbody>
              {mpdd_tbody}
            </tbody>
          </table>
        </div>

        <figure class="figure-stage panel-card">
          <div class="figure-frame">
            <img src="../assets/vision/v2_mpdd_metal_plate.jpg" alt="PatchCore 256 localization on rectangular painted MPDD metal plate showing near-exact yellow ground truth and prediction overlap over rusted lower surface" loading="lazy" data-zoomable data-caption="MPDD metal_plate (1.0000 Image AUROC, 0.9912 Pixel AUROC, 0.00% FPR): Near-complete yellow GT/Prediction overlap over the corroded region while ignoring painted blue metal and mounting wire.">
            <span class="zoom-hint">Click to enlarge</span>
          </div>
          <figcaption class="fig-caption">
            <strong>1. Painted Steel Plate (<code>metal_plate</code> &mdash; 1.0000 Image AUROC, 0.9912 Pixel AUROC, 0.00% FPR):</strong> Near-complete yellow ground-truth/prediction overlap across the rusted lower region while ignoring the blue painted face and hanging wire.
          </figcaption>
        </figure>

        <div class="panel-grid-2">
          <figure class="figure-stage panel-card" style="margin:0;">
            <div class="figure-frame">
              <img src="../assets/vision/v2_mpdd_tubes.jpg" alt="PatchCore 256 localization on MPDD metal tubes isolating one crushed cylinder among a scattered cluster with score 1.000" loading="lazy" data-zoomable data-caption="MPDD tubes (0.9884 Pixel AUROC, score=1.000): Pinpoints the single crushed metallic tube inside a scattered multi-part pile on a textured mat.">
              <span class="zoom-hint">Click to enlarge</span>
            </div>
            <figcaption class="fig-caption">
              <strong>2. Scattered Metal Tubes (<code>tubes</code> &mdash; 0.9884 Pixel AUROC, <code>score = 1.000</code>):</strong> Isolates the single crushed cylinder among 10+ overlapping tubes on a ribbed conveyor surface.
            </figcaption>
          </figure>
          <figure class="figure-stage panel-card" style="margin:0;">
            <div class="figure-frame">
              <img src="../assets/vision/v2_mpdd_bracket_black.jpg" alt="PatchCore 256 localization on bent black steel bracket in MPDD highlighting scratch and deformation defects" loading="lazy" data-zoomable data-caption="MPDD bracket_black (0.9714 Pixel AUROC, score=0.948): Localizes surface scratches and hole defects on a folded black sheet-metal bracket.">
              <span class="zoom-hint">Click to enlarge</span>
            </div>
            <figcaption class="fig-caption">
              <strong>3. Bent Sheet-Metal Bracket (<code>bracket_black</code> &mdash; 0.9714 Pixel AUROC, <code>score = 0.948</code>):</strong> Localizes scratches/deformations on a folded steel bracket where polar coordinates cannot exist.
            </figcaption>
          </figure>
        </div>
      </div>
    </section>

    <!-- SECTION 5: DE-HALLUCINATED QA LAYER -->
    <section id="agent" class="article-section">
      <div class="article-container">
        <div class="section-label">Stage 05 &middot; Grounded LLM Decision Layer</div>
        <h2>Closing Metrology Hallucination: <code>mask_to_json.py</code> &rarr; <code>deepseek_qa_v2.py</code></h2>
        <p style="margin:0;font-size:0.92rem;color:var(--ink-secondary);">
          In V1, passing uncalibrated pixel descriptors to DeepSeek occasionally generated fabricated millimeter tolerances (<code>&gt;0.8 mm</code>) and unmeasured sand-moisture targets. V2 enforces a two-layer contract verified by automated unit tests:
        </p>
        <div class="memo-grid">
          <div class="memo-item">
            <strong>1. Pixel-Grounded JSON Bridge</strong>
            <code>mask_to_json.py</code> extracts connected regions from <code>pred_mask</code> &amp; <code>anomaly_map</code>, filters 1-px noise specks, sorts by peak score, and emits explicit <code>calibrated: false</code>, <code>mm_per_px: null</code>, <code>unit: &quot;px&quot;</code> metadata.
          </div>
          <div class="memo-item">
            <strong>2. Hallucinated Draft (Blocked)</strong>
            Any uncalibrated response mentioning <code>&quot;0.8 mm (&plusmn;0.1 mm), furnace temp 1420 &deg;C, sand moisture 4.2%&quot;</code> is rejected by <code>validate_qa_response()</code> with <strong><code>passed: false</code> (5 violations)</strong>.
          </div>
          <div class="memo-item">
            <strong>3. Grounded Triage Note (Passed)</strong>
            Restricts numbers strictly to observed pixel area, frame ratio, spatial quadrant, and score, framing causes explicitly as <em>&ldquo;unverified shop-floor hypotheses requiring physical inspection&rdquo;</em> (<strong><code>passed: true</code>, 0 violations</strong>).
          </div>
        </div>
      </div>
    </section>

    <!-- SECTION 6: HONEST LIMITATIONS & REPRODUCIBILITY -->
    <section id="tradeoffs" class="article-section">
      <div class="article-container">
        <div class="section-label">Engineering Honesty &amp; Reproducibility</div>
        <h2>Honest Limitations &amp; V3 Production Roadmap</h2>
        <div class="tradeoff-box" style="margin-bottom:1.35rem;">
          <strong>Verified Gaps &amp; Next Engineering Steps:</strong>
          <ul>
            <li><strong>Uncalibrated Default Thresholds on Small MPDD Good Splits:</strong> Despite <code>0.9714&ndash;0.9884</code> Pixel AUROC, default F1-adaptive thresholding on just 32 normal test images yielded <code>31.25%</code> FPR on <code>bracket_black</code> and <code>34.38%</code> on <code>tubes</code>. Production deployment requires fixing operating thresholds on a dedicated validation split at a target FPR ceiling.</li>
            <li><strong>Background Border Padding Streaks on Castings:</strong> Inspecting V2 false positives showed the casting metal itself was clean while outer border-replication padding fired alarms; adding a lightweight foreground/border ROI crop in V3 directly addresses the remaining <code>8.26%&ndash;10.09%</code> FPR.</li>
            <li><strong>Edge CPU Deployment Parity:</strong> V1 still leads raw CPU speed (<code>10.24 ms</code> vs. V2 GPU <code>39.55 ms</code>); exporting <code>EfficientAd</code> to ONNX/TensorRT and evaluating a two-stage V1-trigger &rarr; V2-verifier cascade is the next latency optimization milestone.</li>
          </ul>
        </div>

        <div class="repro-bar">
          <div class="repro-cmd">
            <strong>Verify V2 Offline (9/9 Tests):</strong> <code>git clone https://github.com/Coderplayer66/industrial-vision-qc-v2.git &amp;&amp; python3 -m unittest discover -s tests -v</code>
          </div>
          <div class="flagship-cta">
            <a class="btn btn-primary" href="https://github.com/Coderplayer66/industrial-vision-qc-v2" target="_blank" rel="noopener">V2 Repository &nearr;</a>
            <a class="btn" href="https://github.com/Coderplayer66/industrial-vision-qc" target="_blank" rel="noopener">V1 Baseline &nearr;</a>
            <a class="btn" href="https://coderplayer66.github.io/industrial-vision-qc/" target="_blank" rel="noopener">V1 Live Demo &nearr;</a>
          </div>
        </div>

        <nav class="pager-nav" aria-label="Case Study Pagination">
          <a class="pager-link" href="../index.html">
            <div class="pager-dir">&larr; Back</div>
            <div class="pager-title">All Engineering Projects</div>
          </a>
          <a class="pager-link next" href="raspberry-pi-edge-cps.html">
            <div class="pager-dir">Next Case Study &rarr;</div>
            <div class="pager-title">02 &middot; Raspberry Pi 5 + Hailo-8L Multi-Bus CPS</div>
          </a>
        </nav>
      </div>
    </section>
    </div>
  </main>

{render_footer()}
  <script src="../assets/lightbox.js"></script>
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
  <link rel="stylesheet" href="../assets/style.css">
</head>
<body>
{render_subpage_header("raspberry-pi-edge-cps")}

  <main>
    <section class="article-hero">
      <div class="article-container">
        <div class="article-kicker">
          <span class="eyebrow" style="margin:0;">Case Study 02 &middot; Edge AI, Embedded Buses &amp; Multi-Sensor CPS</span>
          <span class="flagship-scope">PolyU Hardware R&amp;D Prototype &middot; Bench-Verified (2026)</span>
        </div>
        <h1>Raspberry Pi 5 + Hailo-8L Multi-Bus Sensing &amp; Edge NPU Prototype</h1>
        <div class="verdict-callout">
          <strong>30-Second Verdict:</strong> Validated multi-bus physical coexistence and edge-AI throughput on <strong>Raspberry Pi 5 (ARM64 Linux, Python 3.12)</strong> across modular Python subsystems: a <strong>PCIe Hailo-8L AI HAT+ NPU</strong> (benchmarking <strong>30.01 FPS</strong> detection &amp; <strong>20.00 FPS</strong> segmentation with pre-compiled Hailo Model Zoo <code>.hef</code> models), an <strong>SPI-isolated Waveshare PN532 13.56 MHz NFC reader</strong>, <strong>1280&times;960 Picamera2 QR/Barcode decoding</strong>, and a <strong>4-tier 1.5&deg;C hysteresis thermal controller</strong> verified by hardware-agnostic mocked unit tests.
        </div>

        <div class="article-metrics">
          <div class="article-metric-box">
            <div class="article-metric-val">30.01 FPS</div>
            <div class="article-metric-lbl">Model Zoo Detection (NPU)</div>
          </div>
          <div class="article-metric-box">
            <div class="article-metric-val">20.00 FPS</div>
            <div class="article-metric-lbl">Model Zoo Segmentation</div>
          </div>
          <div class="article-metric-box">
            <div class="article-metric-val">4-Wire SPI0</div>
            <div class="article-metric-lbl">PN532 NFC Bus Isolation</div>
          </div>
          <div class="article-metric-box">
            <div class="article-metric-val">1.5&deg;C Band</div>
            <div class="article-metric-lbl">0-Chatter Mock-Tested FSM</div>
          </div>
        </div>

        <div class="toc-bar">
          <div class="toc-links">
            <a href="#hardware-proof">Bench &amp; Live NPU</a>
            <a href="#debugging">Debugging &amp; Testing</a>
            <a href="#topology">Bus Topology</a>
            <a href="#subsystems">Verification Table</a>
            <a href="#tradeoffs">Trade-offs</a>
          </div>
          <div class="flagship-cta">
            <a class="btn btn-primary" href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/tree/main/raspberry-pi-cps/src" target="_blank" rel="noopener">Python Scripts &nearr;</a>
            <a class="btn" href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/raspberry-pi-cps/tests/test_cps_logic.py" target="_blank" rel="noopener">Mock Tests &nearr;</a>
          </div>
        </div>
      </div>
    </section>

    <div class="article-body">
    <section id="hardware-proof" class="article-section">
      <div class="article-container">
        <div class="section-label">Hardware Evidence &middot; Click Any Photo to Enlarge</div>
        <h2>Physical Bench Coexistence &amp; Live Hailo-8L Pipeline Output</h2>

        <div class="gallery-2" aria-label="Raspberry Pi 5 Hardware Bench and Live Hailo-8L NPU Inference">
          <figure class="gallery-item">
            <div class="gallery-thumb">
              <img src="../assets/rpi/rpi_hailo_bench.jpg" alt="Physical bench setup showing Raspberry Pi 5 with Hailo-8L AI HAT+, Sony IMX219 Camera V2, Sense HAT v2, and 13.56 MHz NFC tag" data-zoomable data-caption="Physical Hardware Stack: Raspberry Pi 5 + PCIe Hailo-8L AI HAT+ + MIPI CSI-2 Camera V2 + Sense HAT v2 + 13.56 MHz RFID/NFC tag.">
              <span class="zoom-hint">Click to enlarge</span>
            </div>
            <figcaption><strong>Physical Bench Coexistence:</strong> Raspberry Pi 5 mounting the <code>HAILO-8L</code> PCIe AI HAT+ and CSI-2 Camera V2 alongside the Sense HAT v2 8&times;8 RGB LED matrix and 13.56 MHz transponder.</figcaption>
          </figure>
          <figure class="gallery-item">
            <div class="gallery-thumb">
              <img src="../assets/rpi/rpi_hailo_detection_30fps.jpg" alt="Live Raspberry Pi 5 camera feed running pre-compiled Hailo Model Zoo object detection at 30.01 FPS on Hailo-8L NPU" data-zoomable data-caption="Baseline Edge NPU Throughput: Live 1640x1232 CSI-2 stream executing pre-compiled Hailo Model Zoo (.hef) object detection at 30.01 FPS on HAILO8L.">
              <span class="zoom-hint">Click to enlarge</span>
            </div>
            <figcaption><strong>Baseline NPU Pipeline Throughput:</strong> Live CSI-2 stream (<code>1640&times;1232</code> sensor mode) benchmarking pre-compiled Hailo Model Zoo (<code>.hef</code>) detection at <strong>30.01 FPS</strong> (frame <code>#822</code>) on <code>HAILO8L</code>.</figcaption>
          </figure>
        </div>

        <div class="gallery-3" aria-label="NFC SPI Hardware, UID Terminal Output, and Sense HAT v2 Peripheral">
          <figure class="gallery-item">
            <div class="gallery-thumb">
              <img src="../assets/rpi/rpi_pn532_hat.jpg" alt="Waveshare PN532 NFC HAT configured for 4-wire SPI via onboard DIP switches" loading="lazy" data-zoomable data-caption="SPI Bus Isolation: Waveshare PN532 NFC HAT DIP switches & jumper block set to 4-wire SPI (CS=GPIO 4, RST=GPIO 20).">
            </div>
            <figcaption><strong>SPI Bus Contention Isolation:</strong> Waveshare PN532 DIP switches re-jumpered to 4-wire SPI (<code>CS=GPIO 4, RST=GPIO 20</code>) to eliminate I2C clock-stretching timeouts.</figcaption>
          </figure>
          <figure class="gallery-item">
            <div class="gallery-thumb">
              <img src="../assets/rpi/rpi_nfc_uid_terminal.png" alt="Terminal output showing deterministic 13.56 MHz NFC tag UID switching" loading="lazy" data-zoomable data-caption="Deterministic SPI NFC Readout: Continuous multi-card UID switching (0x2b:75:5a:e6 & 0x3e:98:af:03) with zero bus lockups.">
            </div>
            <figcaption><strong>Deterministic UID Polling:</strong> Continuous passive-target switching between 13.56 MHz tags (<code>0x2b:75:5a:e6</code> &amp; <code>0x3e:98:af:03</code>) over SPI0 with zero lockups.</figcaption>
          </figure>
          <figure class="gallery-item">
            <div class="gallery-thumb">
              <img src="../assets/rpi/rpi_sensehat_v2.jpg" alt="Raspberry Pi Sense HAT v2 PCB mounted on 40-pin header showing sensors and 8x8 RGB LED matrix" loading="lazy" data-zoomable data-caption="Sense HAT v2 I2C1 Peripheral: HTS221/LPS25H/9-DoF IMU sensors and ATTINY88 8x8 RGB LED matrix.">
            </div>
            <figcaption><strong>Sense HAT v2 I2C Peripheral:</strong> Onboard <code>HTS221</code>/<code>LPS25H</code>/9-DoF IMU and <code>ATTINY88</code> 8&times;8 RGB matrix driven by the <code>1.5&deg;C</code> hysteresis controller.</figcaption>
          </figure>
        </div>
      </div>
    </section>

    <section id="debugging" class="article-section">
      <div class="article-container">
        <div class="section-label">Engineering Decisions</div>
        <h2>Bus-Contention Isolation, Control Stability &amp; Hardware-Agnostic Testing</h2>
        <div class="two-col">
          <div class="prose">
            <h3>1. Hardware Validation Scope</h3>
            <p>
              Industrial edge workstations must combine local item identification, reliable environmental alerting, and real-time visual inference on one low-power board without peripheral bus contention across stacked HAT modules.
            </p>
            <ul>
              <li><strong>Baseline Edge NPU Pipeline Throughput:</strong> Benchmarked Raspberry Pi 5 + Hailo-8L AI HAT+ over single-lane PCIe with pre-compiled Hailo Model Zoo models to measure real-time MIPI CSI-2 offloading ceilings off the Cortex-A76 CPU.</li>
              <li><strong>Multi-Bus Subsystem Validation &amp; Bus-Contention Isolation:</strong> Verified each sensing and identification peripheral as an independent Python subsystem on a shared 40-pin GPIO + PCIe + CSI-2 hardware stack.</li>
            </ul>
          </div>
          <div class="prose">
            <h3>2. Debugging &amp; Offline CI Verification</h3>
            <ul>
              <li><strong>I2C Clock-Stretching &rarr; SPI0 Migration:</strong> Initial PN532 I2C polling hit intermittent timeouts on the shared I2C bus. Re-configuring DIP switches to <strong>4-wire SPI (<code>CS=GPIO 4, Reset=GPIO 20</code>)</strong> isolated NFC traffic from I2C1 and achieved reliable <code>0.5 s</code> UID reads.</li>
              <li><strong>1.5&deg;C Hysteresis Anti-Chatter FSM:</strong> Asymmetric cooldown deadband (<code>30.0&deg;C</code> alarm / <code>&lt;28.5&deg;C</code> clear) prevents relay/LED oscillation near thresholds while logging state transitions to CSV.</li>
              <li><strong>Hardware-Agnostic Testing (Mocked Sensors + Pytest):</strong> Decoupled control and 64-pixel framebuffer rendering from physical Sense HAT imports; automated tests replay noisy thermal oscillations inside the deadband (verifying zero chatter) and assert mocked <code>SenseHat.set_pixels()</code> calls on any host.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section id="topology" class="article-section">
      <div class="article-container">
        <div class="section-label">Hardware Architecture</div>
        <h2>Multi-Bus Subsystem Topology (Raspberry Pi 5 Host)</h2>
        <div class="svg-stage">
          <svg viewBox="0 0 960 190" role="img" aria-label="Raspberry Pi 5 multi-bus subsystem topology isolating PCIe Hailo-8L NPU, MIPI CSI-2 Camera V2, SPI0 PN532 NFC HAT, and I2C1 Sense HAT v2">
            <rect x="355" y="42" width="250" height="106" rx="10" fill="#161615" stroke="#161615"/>
            <text x="480" y="74" text-anchor="middle" font-size="13.5" font-weight="700" fill="#ffffff">Raspberry Pi 5 (ARM64)</text>
            <text x="480" y="95" text-anchor="middle" font-size="11" fill="#fed7aa">Python 3.12 &middot; RP1 I/O Controller</text>
            <text x="480" y="114" text-anchor="middle" font-size="10.5" fill="#cbd5e1">Modular Subsystems &middot; Hysteresis FSM</text>
            <text x="480" y="132" text-anchor="middle" font-size="10.5" fill="#94a3b8">Hardware-Agnostic Pytest / Mock CI</text>

            <rect x="16" y="16" width="246" height="68" rx="8" fill="#fff7ed" stroke="#c2410c" stroke-width="1.6"/>
            <text x="139" y="41" text-anchor="middle" font-size="12" font-weight="700" fill="#161615">Hailo-8L AI HAT+ (Edge NPU)</text>
            <text x="139" y="59" text-anchor="middle" font-size="10.5" fill="#c2410c">Model Zoo (.hef): 30.01 / 20.00 FPS</text>
            <text x="139" y="74" text-anchor="middle" font-size="10" fill="#475569">PCIe Offload Throughput Baseline</text>
            <line x1="262" y1="54" x2="355" y2="74" stroke="#c2410c" stroke-width="2"/>
            <text x="308" y="54" text-anchor="middle" font-size="10" font-weight="700" fill="#c2410c">PCIe Bus</text>

            <rect x="16" y="106" width="246" height="68" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>
            <text x="139" y="131" text-anchor="middle" font-size="12" font-weight="700" fill="#161615">Camera Module V2 (IMX219)</text>
            <text x="139" y="149" text-anchor="middle" font-size="10.5" fill="#475569">1280&times;960 QR / Code-128 (pyzbar)</text>
            <text x="139" y="164" text-anchor="middle" font-size="10" fill="#64748b">Live Video Feed for Hailo-8L NPU</text>
            <line x1="262" y1="138" x2="355" y2="116" stroke="#475569" stroke-width="2"/>
            <text x="308" y="142" text-anchor="middle" font-size="10" font-weight="700" fill="#475569">MIPI CSI-2</text>

            <rect x="698" y="16" width="246" height="68" rx="8" fill="#fffbeb" stroke="#d97706" stroke-width="1.5"/>
            <text x="821" y="41" text-anchor="middle" font-size="12" font-weight="700" fill="#161615">Waveshare PN532 NFC HAT</text>
            <text x="821" y="59" text-anchor="middle" font-size="10.5" fill="#b45309">13.56 MHz ISO14443A UID Polling</text>
            <text x="821" y="74" text-anchor="middle" font-size="10" fill="#475569">Isolated SPI: CS=GPIO 4 &middot; RST=GPIO 20</text>
            <line x1="605" y1="74" x2="698" y2="54" stroke="#d97706" stroke-width="2"/>
            <text x="651" y="54" text-anchor="middle" font-size="10" font-weight="700" fill="#b45309">4-Wire SPI0</text>

            <rect x="698" y="106" width="246" height="68" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>
            <text x="821" y="131" text-anchor="middle" font-size="12" font-weight="700" fill="#161615">Sense HAT v2 + GPIO 17</text>
            <text x="821" y="149" text-anchor="middle" font-size="10.5" fill="#475569">HTS221 &middot; LPS25H &middot; 9-DoF IMU &middot; Color</text>
            <text x="821" y="164" text-anchor="middle" font-size="10" fill="#64748b">ATTINY88 8&times;8 RGB LED Matrix</text>
            <line x1="605" y1="116" x2="698" y2="138" stroke="#475569" stroke-width="2"/>
            <text x="651" y="142" text-anchor="middle" font-size="10" font-weight="700" fill="#475569">I2C1 (GPIO 2/3)</text>
          </svg>
        </div>
      </div>
    </section>

    <section id="subsystems" class="article-section">
      <div class="article-container">
        <div class="section-label">Verification Matrix</div>
        <h2>Subsystem Modules &amp; Offline Test Coverage</h2>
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
                <td>Offline Host (<code>unittest.mock</code> / <code>pytest</code>)</td>
                <td>Mocked sensor stream verifying deadband boundaries, 0-chatter noise sweep &amp; LED matrix</td>
                <td>All offline checks pass with zero physical GPIO dependencies</td>
                <td><code>tests/test_cps_logic.py</code></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section id="tradeoffs" class="article-section">
      <div class="article-container">
        <div class="section-label">Engineering Honesty &amp; Reproducibility</div>
        <h2>Engineering Trade-offs &amp; Known Limitations</h2>
        <div class="tradeoff-box" style="margin-bottom:1.35rem;">
          <ul>
            <li><strong>Thermal Coupling Bias (Sense HAT Self-Heating):</strong> Because the Sense HAT stacks directly above the Raspberry Pi 5 SoC and Hailo-8L NPU, raw temperature readings are elevated by PCB self-heating. The <code>1.5&deg;C</code> hysteresis state machine (<code>30.0&deg;C</code> alarm / <code>28.5&deg;C</code> clear) validates anti-chatter control logic rather than calibrated ambient metrology; production deployment requires physical thermal isolation via a ribbon cable or a CPU-temperature compensation model.</li>
            <li><strong>NPU Benchmark Scope &amp; Middleware Roadmap:</strong> The <code>30.01 FPS</code> detection and <code>20.00 FPS</code> instance segmentation figures represent hardware pipeline throughput baselines using pre-compiled Hailo Model Zoo (<code>.hef</code>) models over live MIPI CSI-2 streams. Deploying custom industrial defect models requires an additional ONNX &rarr; INT8 quantization and Hailo Dataflow Compiler (DFC) workflow with accuracy-drop validation, and production-scale multi-subsystem orchestration would migrate these modular Python scripts onto <strong>ROS 2</strong> for asynchronous node decoupling.</li>
          </ul>
        </div>

        <div class="repro-bar">
          <div class="repro-cmd">
            <strong>Hardware-Agnostic Verification:</strong> <code>python3 -m unittest -v raspberry-pi-cps/tests/test_cps_logic.py</code> (pytest-compatible, 0 GPIO deps)
          </div>
          <div class="flagship-cta">
            <a class="btn btn-primary" href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/tree/main/raspberry-pi-cps/src" target="_blank" rel="noopener">Browse Scripts &nearr;</a>
            <a class="btn" href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/raspberry-pi-cps/tests/test_cps_logic.py" target="_blank" rel="noopener">View Unit Tests &nearr;</a>
          </div>
        </div>

        <nav class="pager-nav" aria-label="Case Study Pagination">
          <a class="pager-link" href="casting-vision-qa.html">
            <div class="pager-dir">&larr; Previous Case Study</div>
            <div class="pager-title">01 &middot; Metal Casting Optical Inspection &amp; AI Agent</div>
          </a>
          <a class="pager-link next" href="flexsim-factory-des.html">
            <div class="pager-dir">Next Case Study &rarr;</div>
            <div class="pager-title">03 &middot; Folding-Frame Production Line 3D DES Model</div>
          </a>
        </nav>
      </div>
    </section>
    </div>
  </main>

{render_footer()}
  <script src="../assets/lightbox.js"></script>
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
  <meta name="description" content="FlexSim 3D discrete-event production line simulation (digital-twin-ready architecture) with dual ASRS cranes, 7 stochastic workstations, 0% source blocking, and +69,942 simulation currency units operating surplus across a 50,400 s dual-shift window.">
  <link rel="stylesheet" href="../assets/style.css">
</head>
<body>
{render_subpage_header("flexsim-factory-des")}

  <main>
    <section class="article-hero">
      <div class="article-container">
        <div class="article-kicker">
          <span class="eyebrow" style="margin:0;">Case Study 03 &middot; 3D Discrete-Event Simulation (DES) &amp; Bottleneck Optimization</span>
          <span class="flagship-scope">PolyU Industrial Engineering Simulation &middot; 50,400 s (14-Hr Dual-Shift Window)</span>
        </div>
        <h1>Folding Chair / Frame Production Line 3D DES &amp; Digital-Twin-Ready Factory Model</h1>
        <div class="verdict-callout">
          <strong>30-Second Verdict:</strong> Built and optimized a 3D discrete-event simulation (<strong>DES</strong>) model with a digital-twin-ready telemetry layer in <strong>FlexSim</strong> covering tubular metal frame fabrication, fabric cutting/sewing, dual-ASRS automated rack retrieval, and operator-dispatched final assembly across a <strong>50,400 s (14-hr dual-shift operating window, 08:00&ndash;22:00)</strong>. Upgrading ASRS logistics and workstation tiers eliminated upstream blocking (<strong>100.00% productive state across all 3 material sources</strong>) and achieved <strong>+{fin['simulated_operating_surplus']:,} simulation currency units in operating surplus ({fin['model_operating_margin_pct']:.2f}% model margin on {fin['gross_revenue']:,} gross revenue, direct tier &amp; variable cost basis)</strong>.
        </div>

        <div class="article-metrics">
          <div class="article-metric-box">
            <div class="article-metric-val">+{fin['simulated_operating_surplus']:,}</div>
            <div class="article-metric-lbl">Sim. Operating Surplus (Units)</div>
          </div>
          <div class="article-metric-box">
            <div class="article-metric-val">{fin['model_operating_margin_pct']:.2f}%</div>
            <div class="article-metric-lbl">Model Margin (Direct Cost Basis)</div>
          </div>
          <div class="article-metric-box">
            <div class="article-metric-val">0% Blocked</div>
            <div class="article-metric-lbl">All 3 Stochastic Sources</div>
          </div>
          <div class="article-metric-box">
            <div class="article-metric-val">78.34% Peak</div>
            <div class="article-metric-lbl">Painting Bottleneck Active Share</div>
          </div>
        </div>

        <div class="toc-bar">
          <div class="toc-links">
            <a href="#simulation-view">3D Model &amp; Economics</a>
            <a href="#strategy">Optimization Strategy</a>
            <a href="#topology">Material Flow</a>
            <a href="#stations">7-Station Parameters</a>
            <a href="#assumptions">Assumptions &amp; Scope</a>
          </div>
          <div class="flagship-cta">
            <a class="btn btn-primary" href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/flexsim-digital-twin/station_parameters_and_utilization.csv" target="_blank" rel="noopener">Station CSV &nearr;</a>
            <a class="btn" href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/flexsim-digital-twin/simulation_results_summary.json" target="_blank" rel="noopener">Ledger JSON &nearr;</a>
          </div>
        </div>
      </div>
    </section>

    <div class="article-body">
    <section id="simulation-view" class="article-section">
      <div class="article-container">
        <div class="section-label">Simulation Evidence &middot; Click Any Figure to Enlarge</div>
        <h2>3D Factory Layout, State Telemetry &amp; 14-Hr Model Economics</h2>

        <figure class="figure-stage">
          <div class="figure-frame">
            <img src="../assets/flexsim/flexsim_3d_digital_twin.png" alt="FlexSim 3D discrete-event simulation view at 50,400 seconds showing dual ASRS racks, 100% productive state across Source 1 to 3, and 7-machine state bars" data-zoomable data-caption="FlexSim 3D DES Snapshot at t = 50,400 s (14-hr dual-shift window, 08:00-22:00): 100.00% productive state across Source 1-3 and per-station utilization bars.">
            <span class="zoom-hint">Click to enlarge</span>
          </div>
          <figcaption class="fig-caption">
            <strong>What this tells you (3D DES Layout &amp; State Telemetry):</strong> End-of-window snapshot at <code>t = 50,400 s</code> (<code>14-hr dual-shift window, 08:00&ndash;22:00</code>) with all 7 machines at Performance Level 3. <code>State Bar 1</code> confirms <strong>100.00% productive state across Source 1, Source 2, and Source 3</strong> (zero upstream blocking), while the lower <code>State Bar</code> breaks down active, idle, collecting, and transport-wait shares.
          </figcaption>
        </figure>

        <figure class="figure-stage">
          <div class="figure-frame">
            <img src="../assets/flexsim/fig2_flexsim_utilization_profit.png" alt="Two-panel chart showing 7-workstation active utilization percentages and 14-hour model economic outcome of +69,942 simulation currency units" loading="lazy" data-zoomable data-caption="7-Workstation Active Utilization & 14-Hr Model Economics: Painting (78.34%) and Final Assembly (67.86%) govern line throughput; +69,942 simulation currency units operating surplus (61.68% direct margin).">
            <span class="zoom-hint">Click to enlarge</span>
          </div>
          <figcaption class="fig-caption">
            <strong>What this tells you (Capacity &amp; Model Economic Ledger):</strong> <code>Painting</code> (<code>78.34%</code>) and <code>Final Assembly</code> (<code>67.86%</code>) govern line throughput, whereas <code>Welding</code> (<code>29.45%</code>) and <code>Sewing</code> (<code>38.00%</code>) retain substantial surge capacity. Gross model revenue of <code>{fin['gross_revenue']:,}</code> minus parameterized machine-tier fixed costs (<code>{fin['fixed_cost']:,}</code>) and variable material costs (<code>{fin['variable_cost']:,}</code>) yields <strong>+{fin['simulated_operating_surplus']:,} simulation currency units in operating surplus ({fin['model_operating_margin_pct']:.2f}% model margin, direct cost basis)</strong>.
          </figcaption>
        </figure>
      </div>
    </section>

    <section id="strategy" class="article-section">
      <div class="article-container">
        <div class="section-label">Industrial Engineering Logic</div>
        <h2>Bottleneck Problem &amp; Dual-ASRS Optimization Strategy</h2>
        <div class="two-col">
          <div class="prose">
            <h3>1. Convergent Material Streams</h3>
            <p>
              Folding frame-and-fabric products require tight synchronization across three heterogeneous streams converging into final assembly:
            </p>
            <ul>
              <li><strong>Line A (Tubular Metal Frame):</strong> Steel tubing (<code>Source 1</code>) &rarr; robotic <code>Tube Cutting</code> &rarr; robotic <code>Welding</code> &rarr; operator-tended <code>Painting</code> &rarr; <code>Drying Rack</code>.</li>
              <li><strong>Line B (Sewn Fabric Body):</strong> Textile roll input (<code>Source 2</code>) &rarr; <code>Fabric Cutting</code> &rarr; <code>Sewing</code>.</li>
              <li><strong>ASRS Hardware &amp; Line C Assembly:</strong> Hubs and fasteners (<code>Source 3</code>) stored in high-bay racks feeding <code>Pre-Assembly</code> and 5-operator <code>Final Assembly</code>. Under baseline single-crane logistics, retrieval latency starved downstream assembly.</li>
            </ul>
          </div>
          <div class="prose">
            <h3>2. Logistics &amp; Cost-Capacity Levers</h3>
            <ul>
              <li><strong>Dual Rack-Dedicated ASRS Cranes:</strong> Expanded automated retrieval from 1 shared vehicle to <strong>2 dedicated ASRS cranes</strong> (1 per aisle) tuned to <code>v_max = 4.0 m/s</code> and <code>a = 3.0 m/s&sup2;</code>.</li>
              <li><strong>Decoupling Buffer Allocation:</strong> Set global buffer queues to capacity <code>50</code> while doubling rack-front staging buffers (<code>Queue_Hubs</code>, <code>Queue_Hardware</code>) to <strong>capacity <code>100</code></strong> to absorb stochastic <code>pareto</code> and <code>exponential</code> arrival bursts.</li>
              <li><strong>3-Tier Equipment Cost Trade-Off:</strong> Parameterized all 7 workstations across Performance Levels 1&ndash;3 via trigger-linked cost tables to evaluate feasibility (0% blocking) and economic surplus jointly.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section id="topology" class="article-section">
      <div class="article-container">
        <div class="section-label">Process Topology</div>
        <h2>Four-Subsystem Convergent Material Flow &amp; Buffers</h2>
        <div class="svg-stage">
          <svg viewBox="0 0 960 212" role="img" aria-label="FlexSim four-subsystem folding frame and fabric production line topology converging into Pre-Assembly and Final Assembly">
            <rect x="14" y="14" width="132" height="50" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.4"/>
            <text x="80" y="36" text-anchor="middle" font-size="11" font-weight="700" fill="#161615">Source 1 (Tubes)</text>
            <text x="80" y="52" text-anchor="middle" font-size="9.5" fill="#c2410c">lognormal2 &middot; 100% Prod.</text>

            <line x1="146" y1="39" x2="170" y2="39" stroke="#475569" stroke-width="1.8"/>
            <rect x="170" y="14" width="132" height="50" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.4"/>
            <text x="236" y="36" text-anchor="middle" font-size="11" font-weight="700" fill="#161615">Cut &rarr; Weld</text>
            <text x="236" y="52" text-anchor="middle" font-size="9.5" fill="#475569">41.11% &middot; 29.45% Active</text>

            <line x1="302" y1="39" x2="326" y2="39" stroke="#d97706" stroke-width="1.8"/>
            <rect x="326" y="14" width="154" height="50" rx="6" fill="#fffbeb" stroke="#d97706" stroke-width="1.6"/>
            <text x="403" y="36" text-anchor="middle" font-size="11" font-weight="700" fill="#161615">Painting + Dry Rack</text>
            <text x="403" y="52" text-anchor="middle" font-size="9.5" font-weight="700" fill="#b45309">78.34% Active (Peak)</text>

            <rect x="14" y="82" width="132" height="50" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.4"/>
            <text x="80" y="104" text-anchor="middle" font-size="11" font-weight="700" fill="#161615">Source 2 (Fabric)</text>
            <text x="80" y="120" text-anchor="middle" font-size="9.5" fill="#c2410c">pareto(20,20) &middot; 100%</text>

            <line x1="146" y1="107" x2="170" y2="107" stroke="#475569" stroke-width="1.8"/>
            <rect x="170" y="82" width="150" height="50" rx="6" fill="#fff7ed" stroke="#c2410c" stroke-width="1.4"/>
            <text x="245" y="104" text-anchor="middle" font-size="11" font-weight="700" fill="#161615">Fabric Cutting</text>
            <text x="245" y="120" text-anchor="middle" font-size="9.5" fill="#c2410c">55.00% Active</text>

            <line x1="320" y1="107" x2="346" y2="107" stroke="#475569" stroke-width="1.8"/>
            <rect x="346" y="82" width="134" height="50" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.4"/>
            <text x="413" y="104" text-anchor="middle" font-size="11" font-weight="700" fill="#161615">Sewing Station</text>
            <text x="413" y="120" text-anchor="middle" font-size="9.5" fill="#475569">poisson(8) &middot; 38.00%</text>

            <rect x="14" y="150" width="132" height="50" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.4"/>
            <text x="80" y="172" text-anchor="middle" font-size="11" font-weight="700" fill="#161615">Source 3 (Parts)</text>
            <text x="80" y="188" text-anchor="middle" font-size="9.5" fill="#c2410c">exponential(21) &middot; 100%</text>

            <line x1="146" y1="175" x2="170" y2="175" stroke="#c2410c" stroke-width="1.8"/>
            <rect x="170" y="150" width="310" height="50" rx="6" fill="#fff7ed" stroke="#c2410c" stroke-width="1.5"/>
            <text x="325" y="172" text-anchor="middle" font-size="11" font-weight="700" fill="#161615">Dual High-Bay Racks + 2 Dedicated ASRS Cranes</text>
            <text x="325" y="188" text-anchor="middle" font-size="9.5" fill="#c2410c">4.0 m/s, 3.0 m/s&sup2; &middot; Rack Staging Queues Cap = 100</text>

            <line x1="480" y1="39" x2="544" y2="96" stroke="#475569" stroke-width="1.8"/>
            <line x1="480" y1="107" x2="544" y2="107" stroke="#475569" stroke-width="1.8"/>
            <line x1="480" y1="175" x2="544" y2="118" stroke="#c2410c" stroke-width="1.8"/>

            <rect x="544" y="76" width="156" height="62" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>
            <text x="622" y="102" text-anchor="middle" font-size="11.5" font-weight="700" fill="#161615">Pre-Assembly</text>
            <text x="622" y="120" text-anchor="middle" font-size="10" fill="#475569">normal(9,2) &middot; 43.80% Active</text>

            <line x1="700" y1="107" x2="730" y2="107" stroke="#d97706" stroke-width="2"/>
            <polygon points="730,102 740,107 730,112" fill="#d97706"/>

            <rect x="742" y="64" width="204" height="86" rx="8" fill="#161615" stroke="#161615"/>
            <text x="844" y="92" text-anchor="middle" font-size="12" font-weight="700" fill="#ffffff">Final Assembly + 5 Operators</text>
            <text x="844" y="111" text-anchor="middle" font-size="10.5" fill="#fcd34d">67.86% Active &middot; Dispatcher1</text>
            <text x="844" y="130" text-anchor="middle" font-size="10.5" fill="#fed7aa">Sim. Surplus: +{fin['simulated_operating_surplus']:,} units ({fin['model_operating_margin_pct']:.2f}%)</text>
          </svg>
        </div>
      </div>
    </section>

    <section id="stations" class="article-section">
      <div class="article-container">
        <div class="section-label">Model Parameter Table</div>
        <h2>7-Workstation Stochastic Distributions, Tier Costs &amp; Utilization</h2>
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
      </div>
    </section>

    <section id="assumptions" class="article-section">
      <div class="article-container">
        <div class="section-label">Engineering Honesty &amp; Verification</div>
        <h2>Modeling Assumptions &amp; Scope</h2>
        <div class="tradeoff-box" style="margin-bottom:1.35rem;">
          <ul>
            <li><strong>Offline DES &amp; Financial Basis:</strong> This model runs as an offline stochastic discrete-event simulation with standardized CSV/JSON outputs (digital-twin-ready architecture rather than live PLC/MES telemetry; closed-loop deployment requires OPC-UA/MQTT ingestion). The reported <code>61.68%</code> model operating margin (<code>+69,942</code> simulation currency units) reflects direct parameterized machine-tier fixed costs (<code>-13,710</code>) and variable material costs (<code>-29,748</code>), excluding plant overhead, labor payroll, utilities, and dual-ASRS CapEx depreciation.</li>
            <li><strong>Operational &amp; Statistical Boundaries:</strong> Zero source blocking depends on the configured inter-station buffer capacities (<code>50</code> global / <code>100</code> rack-front) over a single <code>50,400 s</code> (14-hr dual-shift) run without unscheduled breakdowns (MTBF/MTTR) or setup changeovers. Future work can run multi-seed replications via FlexSim Experimenter and evaluate mixed equipment tiers (e.g., stepping down <code>Welding</code> from Level 3 to Level 2) to establish confidence bounds and refine capital efficiency.</li>
          </ul>
        </div>

        <div class="repro-bar">
          <div class="repro-cmd">
            <strong>Verify Ledger Integrity:</strong> <code>python3 -m unittest -v raspberry-pi-cps/tests/test_cps_logic.py</code> (validates economic reconciliation &amp; 7-station CSV)
          </div>
          <div class="flagship-cta">
            <a class="btn btn-primary" href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/flexsim-digital-twin/station_parameters_and_utilization.csv" target="_blank" rel="noopener">Station CSV &nearr;</a>
            <a class="btn" href="https://github.com/Coderplayer66/smart-manufacturing-portfolio/blob/main/flexsim-digital-twin/simulation_results_summary.json" target="_blank" rel="noopener">Ledger JSON &nearr;</a>
          </div>
        </div>

        <nav class="pager-nav" aria-label="Case Study Pagination">
          <a class="pager-link" href="raspberry-pi-edge-cps.html">
            <div class="pager-dir">&larr; Previous Case Study</div>
            <div class="pager-title">02 &middot; Raspberry Pi 5 + Hailo-8L Multi-Bus CPS</div>
          </a>
          <a class="pager-link next" href="../index.html">
            <div class="pager-dir">Overview &rarr;</div>
            <div class="pager-title">Back to All Projects</div>
          </a>
        </nav>
      </div>
    </section>
    </div>
  </main>

{render_footer()}
  <script src="../assets/lightbox.js"></script>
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
    v1_v2_tbody = build_v1_vs_v2_table(v2_bench)
    mpdd_tbody = build_mpdd_table(v2_mpdd)
    flex_tbody = build_flexsim_table(flex_rows)

    outputs = {
        DOCS_DIR / "index.html": render_index(fin),
        PROJECTS_DIR / "casting-vision-qa.html": render_vision_page(vision_tbody, v1_v2_tbody, mpdd_tbody),
        PROJECTS_DIR / "raspberry-pi-edge-cps.html": render_rpi_page(),
        PROJECTS_DIR / "flexsim-factory-des.html": render_flexsim_page(fin, flex_tbody),
    }

    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8")
        print(f"Built {path.relative_to(REPO_ROOT)} ({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
