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


class BattleEngineTests(unittest.TestCase):
    def test_presets_exist_and_include_laptop_problem_statement(self):
        self.assertGreaterEqual(len(PRESETS), 3)
        laptop_preset = next((p for p in PRESETS if p["id"] == "laptop-55k"), None)
        self.assertIsNotNone(laptop_preset)
        self.assertIn("55,000", laptop_preset["budget"])
        self.assertIn("Acer Swift Go 14 OLED", [o["name"] for o in laptop_preset["options"]])
        self.assertIn("Lenovo ThinkBook 15 Gen 5", [o["name"] for o in laptop_preset["options"]])

    def test_weight_normalization(self):
        raw = {"cost": 50, "performance": 50, "reliability": 0, "practical": 0, "risk": 0}
        norm = normalize_weights(raw)
        self.assertAlmostEqual(sum(norm.values()), 1.0, places=2)
        self.assertEqual(norm["cost"], 0.5)
        self.assertEqual(norm["performance"], 0.5)

    def test_option_score_calculation(self):
        spec = OptionSpec(
            id="test-opt",
            name="Test Option",
            price="₹10,000",
            tagline="Fast and cheap",
            key_features=["Feature 1"],
            cost_score=100.0,
            performance_score=80.0,
            reliability_score=60.0,
            practical_score=70.0,
            risk_score=90.0,
        )
        weights = {"cost": 0.3, "performance": 0.3, "reliability": 0.2, "practical": 0.1, "risk": 0.1}
        score = calculate_option_score(spec, weights)
        # Expected: 100*0.3 + 80*0.3 + 60*0.2 + 70*0.1 + 90*0.1 = 30 + 24 + 12 + 7 + 9 = 82.0
        self.assertEqual(score, 82.0)

    def test_run_battle_laptop_scenario(self):
        preset = PRESETS[0]
        result = run_battle(
            scenario_title=preset["title"],
            scenario_description=preset["description"],
            budget=preset["budget"],
            raw_options=preset["options"],
            raw_weights=preset["user_weights"],
        )
        self.assertEqual(result.budget, "₹55,000")
        self.assertGreaterEqual(len(result.agent_pitches), 4)
        self.assertGreaterEqual(len(result.clash_rebuttals), 1)
        self.assertGreaterEqual(len(result.composite_scores), 3)

        # Check Arbiter Verdict
        verdict = result.arbiter_verdict
        self.assertIn("winner_option_name", verdict)
        self.assertIn("verdict_summary", verdict)
        self.assertIn("who_should_pick_what", verdict)
        self.assertTrue(len(verdict["who_should_pick_what"]) >= 2)

    def test_export_battle_markdown(self):
        preset = PRESETS[0]
        result = run_battle(
            scenario_title=preset["title"],
            scenario_description=preset["description"],
            budget=preset["budget"],
            raw_options=preset["options"],
        )
        md = export_battle_markdown(result)
        self.assertIn("# 🥊 AI Decision Battle Report", md)
        self.assertIn("Grand Arbiter Verdict", md)
        self.assertIn("Scoreboard", md)
        self.assertIn("Agent Stand & Pitches", md)
        self.assertIn("Cross-Fire Debate & Rebuttals", md)

    def test_heuristic_generator_laptop_prompt(self):
        generated = generate_custom_battle_options("I need a laptop for programming under 60k")
        self.assertIn("Laptop", generated["title"])
        self.assertGreaterEqual(len(generated["options"]), 3)

    def test_heuristic_generator_custom_generic_prompt(self):
        generated = generate_custom_battle_options("Which mechanical keyboard should I buy?", "₹8,000")
        self.assertIn("options", generated)
        self.assertEqual(len(generated["options"]), 3)
        self.assertIn("budget", generated)

    def test_battle_error_on_single_option(self):
        with self.assertRaises(ValueError):
            run_battle("Title", "Desc", "$100", [{"name": "Single Option"}])

    def test_different_inputs_produce_different_contenders_and_outputs(self):
        # Scenario 1: Web Frameworks
        res_frameworks = generate_custom_battle_options("React vs Angular vs Vue")
        framework_names = [o["name"] for o in res_frameworks["options"]]
        self.assertTrue(any("React" in n for n in framework_names))
        self.assertTrue(any("Angular" in n for n in framework_names))
        self.assertTrue(any("Vue" in n for n in framework_names))

        # Scenario 2: Transportation
        res_cars = generate_custom_battle_options("Electric car vs Petrol car for 50km daily commute", "₹15 Lakhs")
        self.assertIn("Electric Vehicle (EV)", [o["name"] for o in res_cars["options"]])
        self.assertIn("Petrol / ICE Vehicle", [o["name"] for o in res_cars["options"]])

        # Scenario 3: Backend Languages
        res_languages = generate_custom_battle_options("Python vs Go for backend microservices")
        self.assertIn("Python", [o["name"] for o in res_languages["options"]])
        self.assertIn("Go (Golang)", [o["name"] for o in res_languages["options"]])

        # Assert they are completely different across outputs
        names_frameworks = set(o["name"] for o in res_frameworks["options"])
        names_cars = set(o["name"] for o in res_cars["options"])
        names_languages = set(o["name"] for o in res_languages["options"])

        self.assertFalse(names_frameworks.intersection(names_cars))
        self.assertFalse(names_frameworks.intersection(names_languages))
        self.assertFalse(names_cars.intersection(names_languages))

        # Run actual battle simulations for two different scenarios
        battle_cars = run_battle(
            res_cars["title"],
            res_cars["description"],
            res_cars["budget"],
            res_cars["options"],
        )
        battle_languages = run_battle(
            res_languages["title"],
            res_languages["description"],
            res_languages["budget"],
            res_languages["options"],
        )

        # Winner names and scoreboards must differ
        winner_cars = battle_cars.arbiter_verdict["winner_option_name"]
        winner_languages = battle_languages.arbiter_verdict["winner_option_name"]
        self.assertNotEqual(winner_cars, winner_languages)
        self.assertIn("EV", winner_cars)
        self.assertIn("Go", winner_languages)

        # Verdict text must be tailored without hardcoded laptop mentions
        self.assertNotIn("compiling speed", battle_cars.arbiter_verdict["verdict_summary"])
        self.assertNotIn("screen vibrance", battle_cars.arbiter_verdict["verdict_summary"])


if __name__ == "__main__":
    unittest.main()
