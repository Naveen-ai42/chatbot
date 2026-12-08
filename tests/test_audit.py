import math
import unittest
from battle_engine import (
    AGENTS,
    PRESETS,
    OptionSpec,
    calculate_option_score,
    export_battle_markdown,
    generate_custom_battle_options,
    normalize_weights,
    run_battle,
)


class SystemAuditTests(unittest.TestCase):
    def test_all_presets_execute_cleanly(self):
        for preset in PRESETS:
            res = run_battle(
                scenario_title=preset["title"],
                scenario_description=preset["description"],
                budget=preset["budget"],
                raw_options=preset["options"],
                raw_weights=preset.get("user_weights"),
            )
            self.assertTrue(res.arbiter_verdict["winner_option_name"])
            self.assertGreaterEqual(res.arbiter_verdict["winner_score"], 50.0)
            self.assertTrue(len(res.composite_scores) >= 2)
            self.assertTrue(len(res.agent_pitches) == 5)
            self.assertTrue(len(res.clash_rebuttals) >= 1)

    def test_edge_case_nan_inf_weights(self):
        weird_weights = {
            "cost": float("nan"),
            "performance": float("inf"),
            "reliability": -10.0,
            "practical": None,
            "risk": "invalid",
        }
        normalized = normalize_weights(weird_weights)
        self.assertAlmostEqual(sum(normalized.values()), 1.0, places=2)
        for val in normalized.values():
            self.assertFalse(math.isnan(val))
            self.assertFalse(math.isinf(val))
            self.assertGreaterEqual(val, 0.0)

    def test_edge_case_missing_option_fields(self):
        sparse_options = [
            {"name": "Option Minimum 1"},
            {"name": "Option Minimum 2"},
        ]
        res = run_battle("Sparse Scenario", "Sparse Desc", "$100", sparse_options)
        self.assertEqual(len(res.composite_scores), 2)
        self.assertTrue(res.arbiter_verdict["winner_option_name"])

    def test_edge_case_invalid_option_types(self):
        with self.assertRaises(ValueError):
            run_battle("Title", "Desc", "$100", "not a list")

        with self.assertRaises(ValueError):
            run_battle("Title", "Desc", "$100", ["not a dict", "also not a dict"])

    def test_edge_case_empty_prompt_in_generator(self):
        with self.assertRaises(ValueError):
            generate_custom_battle_options("   ")


if __name__ == "__main__":
    unittest.main()
