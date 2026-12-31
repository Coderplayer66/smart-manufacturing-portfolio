"""Hardware-agnostic offline test suite for Raspberry Pi 5 CPS control logic
and FlexSim digital-twin simulation ledger integrity.

Compatible with both `pytest -q` and `python3 raspberry-pi-cps/tests/test_cps_logic.py`.
Runs on standard macOS/Linux hosts with zero physical GPIO/I2C/Sense HAT hardware.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import MagicMock

REPO_ROOT = Path(__file__).resolve().parents[2]
RPI_SRC = REPO_ROOT / "raspberry-pi-cps" / "src"
FLEX_DIR = REPO_ROOT / "flexsim-digital-twin"

sys.path.insert(0, str(RPI_SRC))

import sensehat_hysteresis_monitor as thermal  # noqa: E402


class TestHardwareAgnosticThermalController(unittest.TestCase):
    def test_four_tier_escalation_and_cooldown_boundaries(self) -> None:
        """Verify exact upward alarm thresholds (30/35/40 C) and 1.5 C cooldown floors (28.5/33.5/38.5 C)."""
        # Upward escalation
        self.assertEqual(thermal.determine_level(28.0, "NORMAL"), "NORMAL")
        self.assertEqual(thermal.determine_level(30.0, "NORMAL"), "CAUTION")
        self.assertEqual(thermal.determine_level(35.0, "CAUTION"), "WARNING")
        self.assertEqual(thermal.determine_level(40.0, "WARNING"), "DANGER")

        # Cooldown deadband hold (must NOT de-escalate at or above threshold - 1.5 C)
        self.assertEqual(thermal.determine_level(38.5, "DANGER"), "DANGER")
        self.assertEqual(thermal.determine_level(38.4, "DANGER"), "WARNING")
        self.assertEqual(thermal.determine_level(33.5, "WARNING"), "WARNING")
        self.assertEqual(thermal.determine_level(33.4, "WARNING"), "CAUTION")
        self.assertEqual(thermal.determine_level(28.5, "CAUTION"), "CAUTION")
        self.assertEqual(thermal.determine_level(28.4, "CAUTION"), "NORMAL")

        # Multi-tier recursive cooldown drop in a single step
        self.assertEqual(thermal.determine_level(27.0, "DANGER"), "NORMAL")

    def test_zero_chatter_under_oscillating_sensor_noise(self) -> None:
        """Replay a mocked noisy thermal stream oscillating inside the 28.5-30.0 C deadband."""
        # Ambient -> spike above 30 C -> noisy oscillation inside [28.6, 29.9] -> genuine cooldown below 28.5 C
        noisy_stream = [
            28.2, 29.4, 29.9,
            30.2,  # Escalates to CAUTION (Transition 1)
            29.6, 29.9, 28.9, 29.7, 28.6, 29.8, 28.7, 29.5,  # Inside 1.5 C deadband -> 0 chatter
            28.3,  # Clears deadband -> NORMAL (Transition 2)
            28.9, 29.4,
        ]
        state = "NORMAL"
        transitions: list[tuple[float, str, str]] = []
        for temp in noisy_stream:
            next_state = thermal.determine_level(temp, state)
            if next_state != state:
                transitions.append((temp, state, next_state))
                state = next_state

        self.assertEqual(
            transitions,
            [
                (30.2, "NORMAL", "CAUTION"),
                (28.3, "CAUTION", "NORMAL"),
            ],
        )

    def test_mocked_sensehat_driver_and_led_matrix_rendering(self) -> None:
        """Verify 64-pixel framebuffer generation and mocked Sense HAT hardware handoff."""
        mock_hat = MagicMock()
        mock_hat.get_temperature.side_effect = [25.0, 32.0, 42.0]

        # 1. NORMAL state: col 4 divider = WHITE, status dot (7,7) = GREEN
        t0 = mock_hat.get_temperature()
        s0 = thermal.determine_level(t0, "NORMAL")
        px_norm = thermal.build_matrix_display(t0, s0, is_on_phase=False)
        mock_hat.set_pixels(px_norm)
        self.assertEqual(len(px_norm), 64)
        self.assertEqual(px_norm[0 * 8 + 4], thermal.WHITE)
        self.assertEqual(px_norm[7 * 8 + 7], thermal.GREEN)
        self.assertEqual(px_norm[0 * 8 + 7], thermal.BLACK)

        # 2. CAUTION state: blink phase toggles right-side indicator block (cols 5..7)
        t1 = mock_hat.get_temperature()
        s1 = thermal.determine_level(t1, s0)
        px_on = thermal.build_matrix_display(t1, s1, is_on_phase=True)
        px_off = thermal.build_matrix_display(t1, s1, is_on_phase=False)
        mock_hat.set_pixels(px_on)
        self.assertEqual(px_on[3 * 8 + 6], thermal.YELLOW)
        self.assertEqual(px_off[3 * 8 + 6], thermal.BLACK)

        # 3. DANGER state: solid red indicator regardless of blink phase
        t2 = mock_hat.get_temperature()
        s2 = thermal.determine_level(t2, s1)
        px_danger = thermal.build_matrix_display(t2, s2, is_on_phase=False)
        mock_hat.set_pixels(px_danger)
        self.assertEqual(px_danger[2 * 8 + 5], thermal.RED)
        self.assertEqual(mock_hat.set_pixels.call_count, 3)

    def test_hardware_absent_safe_import(self) -> None:
        """Module must remain importable in CI/offline environments without sense-hat hardware."""
        self.assertTrue(callable(thermal.determine_level))
        self.assertTrue(callable(thermal.build_matrix_display))
        self.assertEqual(thermal.HYSTERESIS, 1.5)


class TestFlexSimDESArtifacts(unittest.TestCase):
    def test_operating_window_financial_reconciliation_and_workstations(self) -> None:
        summary = json.loads((FLEX_DIR / "simulation_results_summary.json").read_text(encoding="utf-8"))
        fin = summary["financial_outcomes"]
        self.assertEqual(
            fin["gross_revenue"] + fin["fixed_cost"] + fin["variable_cost"],
            fin["simulated_operating_surplus"],
        )
        self.assertEqual(fin["simulated_operating_surplus"], 69942)
        self.assertAlmostEqual(
            100.0 * fin["simulated_operating_surplus"] / fin["gross_revenue"],
            fin["model_operating_margin_pct"],
            places=2,
        )
        self.assertEqual(summary["source_productive_pct"]["blocked_events"], 0)

        with (FLEX_DIR / "station_parameters_and_utilization.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 7)
        utils = {r["station"]: float(r["active_utilization_pct"]) for r in rows}
        self.assertAlmostEqual(utils["Painting"], 78.34, places=2)
        self.assertAlmostEqual(utils["Final Assembly"], 67.86, places=2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
