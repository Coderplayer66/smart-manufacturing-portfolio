"""Offline unit tests for Raspberry Pi 5 CPS control/reconstruction modules
and FlexSim digital-twin simulation ledger integrity.

Runs on standard macOS/Linux Python without requiring physical Sense HAT or GPIO buses.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
RPI_SRC = REPO_ROOT / "raspberry-pi-cps" / "src"
FLEX_DIR = REPO_ROOT / "flexsim-digital-twin"

sys.path.insert(0, str(RPI_SRC))

import sensehat_hysteresis_monitor as thermal  # noqa: E402
import multiview_sift_3d_reconstruct as sfm  # noqa: E402


class TestRaspberryPiHysteresisController(unittest.TestCase):
    def test_four_level_escalation_and_hysteresis_deadband(self) -> None:
        # 1. Normal ambient baseline (< 30.0 C)
        self.assertEqual(thermal.determine_level(28.0, "NORMAL"), "NORMAL")

        # 2. Immediate escalation at threshold (>= 30.0 C -> CAUTION)
        self.assertEqual(thermal.determine_level(30.1, "NORMAL"), "CAUTION")

        # 3. Hysteresis anti-chatter: cooling to 29.0 C stays CAUTION (floor is 30.0 - 1.5 = 28.5 C)
        self.assertEqual(thermal.determine_level(29.0, "CAUTION"), "CAUTION")
        self.assertEqual(thermal.determine_level(28.5, "CAUTION"), "CAUTION")

        # 4. De-escalation once strictly below 28.5 C
        self.assertEqual(thermal.determine_level(28.4, "CAUTION"), "NORMAL")

        # 5. Multi-level escalation to DANGER (>= 40.0 C) and recursive cooldown
        self.assertEqual(thermal.determine_level(40.5, "CAUTION"), "DANGER")
        self.assertEqual(thermal.determine_level(39.0, "DANGER"), "DANGER")  # above 38.5 C floor
        self.assertEqual(thermal.determine_level(36.0, "DANGER"), "WARNING")
        self.assertEqual(thermal.determine_level(27.0, "DANGER"), "NORMAL")

    def test_led_matrix_layout_64_pixels(self) -> None:
        # NORMAL state: 64 RGB tuples, col 4 divider = WHITE, status pixel (7, 7) = GREEN
        pixels_norm = thermal.build_matrix_display(25.0, "NORMAL", is_on_phase=False)
        self.assertEqual(len(pixels_norm), 64)
        self.assertEqual(pixels_norm[0 * 8 + 4], thermal.WHITE)
        self.assertEqual(pixels_norm[7 * 8 + 7], thermal.GREEN)
        self.assertEqual(pixels_norm[0 * 8 + 7], thermal.BLACK)

        # CAUTION blink toggle on right-hand indicator block (cols 5..7)
        pixels_on = thermal.build_matrix_display(32.0, "CAUTION", is_on_phase=True)
        pixels_off = thermal.build_matrix_display(32.0, "CAUTION", is_on_phase=False)
        self.assertEqual(pixels_on[3 * 8 + 6], thermal.YELLOW)
        self.assertEqual(pixels_off[3 * 8 + 6], thermal.BLACK)

        # DANGER solid red indicator regardless of phase
        pixels_danger = thermal.build_matrix_display(42.0, "DANGER", is_on_phase=False)
        self.assertEqual(pixels_danger[2 * 8 + 5], thermal.RED)


class TestMultiview3DReconstructionHelpers(unittest.TestCase):
    def test_ply_export_header_and_vertices(self) -> None:
        pts = np.array([[1.25, -0.5, 4.0], [0.0, 2.0, 5.5], [-1.0, 1.0, 3.25]], dtype=np.float64)
        with tempfile.TemporaryDirectory() as tmp:
            out_ply = Path(tmp) / "mesh_cloud" / "test_cloud.ply"
            sfm.save_ply(str(out_ply), pts)
            self.assertTrue(out_ply.exists())
            lines = out_ply.read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(lines[0], "ply")
            self.assertIn("element vertex 3", lines)
            self.assertEqual(lines[lines.index("end_header") + 1], "1.25 -0.5 4.0")

    def test_lowe_ratio_feature_matching(self) -> None:
        rng = np.random.default_rng(42)
        desc1 = rng.uniform(0, 255, size=(12, 128)).astype(np.float32)
        # Create clear nearest neighbors for first 8 descriptors, ambiguous for last 4
        desc2 = desc1.copy()
        desc2[8:] = desc2[8]  # identical rows force m.distance == n.distance -> rejected by 0.75 ratio
        good = sfm.match_features(desc1, desc2)
        self.assertEqual(len(good), 8)


class TestFlexSimDigitalTwinArtifacts(unittest.TestCase):
    def test_shift_financial_reconciliation_and_workstations(self) -> None:
        summary = json.loads((FLEX_DIR / "simulation_results_summary.json").read_text(encoding="utf-8"))
        fin = summary["financial_outcomes"]
        self.assertEqual(
            fin["gross_revenue"] + fin["fixed_cost"] + fin["variable_cost"],
            fin["net_profit"],
        )
        self.assertEqual(fin["net_profit"], 69942)
        self.assertEqual(summary["source_productive_pct"]["blocked_events"], 0)

        with (FLEX_DIR / "station_parameters_and_utilization.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 7)
        utils = {r["station"]: float(r["active_utilization_pct"]) for r in rows}
        self.assertAlmostEqual(utils["Painting"], 78.34, places=2)
        self.assertAlmostEqual(utils["Final Assembly"], 67.86, places=2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
