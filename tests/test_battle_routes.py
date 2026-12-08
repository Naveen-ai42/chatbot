import http.cookiejar
import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest.mock import patch

import main


class BattleRouteTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.auth_path = Path(self.temporary_directory.name) / ".test_auth.json"
        self.auth_patch = patch.object(main, "AUTH_FILE", self.auth_path)
        self.auth_patch.start()
        with main.AUTH_LOCK:
            main.SESSIONS.clear()

        self.server = main.ThreadingHTTPServer(("127.0.0.1", 0), main.ChatHandler)
        self.port = self.server.server_port
        self.server_thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.server_thread.start()

        self.cookie_jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cookie_jar))

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.server_thread.join(timeout=2)
        with main.AUTH_LOCK:
            main.SESSIONS.clear()
        self.auth_patch.stop()
        self.temporary_directory.cleanup()

    def get(self, path: str):
        request = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}")
        return self.opener.open(request)

    def post_json(self, path: str, payload: dict):
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}",
            data=data,
            headers={"Content-Type": "application/json"},
        )
        return self.opener.open(request)

    def test_presets_route_returns_presets_and_agents(self):
        res = self.get("/api/battle/presets")
        self.assertEqual(res.status, 200)
        data = json.loads(res.read().decode("utf-8"))
        self.assertIn("presets", data)
        self.assertIn("agents", data)
        self.assertGreaterEqual(len(data["presets"]), 3)
        self.assertEqual(len(data["agents"]), 5)

    def test_guest_session_creation(self):
        res = self.post_json("/api/auth/guest", {})
        self.assertEqual(res.status, 200)
        data = json.loads(res.read().decode("utf-8"))
        self.assertTrue(data.get("ok"))
        self.assertTrue(data.get("guest"))

        # Verify access to protected root with session cookie
        root_res = self.get("/")
        self.assertEqual(root_res.status, 200)

    def test_battle_run_endpoint_laptop_preset(self):
        # Authenticate first via guest
        self.post_json("/api/auth/guest", {})

        payload = {
            "scenario_title": "Laptop under 55k for coding",
            "scenario_description": "Testing battle run",
            "budget": "₹55,000",
            "options": main.PRESETS[0]["options"],
            "weights": {"cost": 0.3, "performance": 0.3, "reliability": 0.2, "practical": 0.2, "risk": 0.0},
        }
        res = self.post_json("/api/battle/run", payload)
        self.assertEqual(res.status, 200)
        data = json.loads(res.read().decode("utf-8"))
        self.assertEqual(data["scenario_title"], "Laptop under 55k for coding")
        self.assertIn("arbiter_verdict", data)
        self.assertIn("agent_pitches", data)
        self.assertIn("clash_rebuttals", data)
        self.assertIn("composite_scores", data)

    def test_battle_generate_options_endpoint(self):
        payload = {"prompt": "Best smartphone under 25000", "budget": "₹25,000"}
        res = self.post_json("/api/battle/generate-options", payload)
        self.assertEqual(res.status, 200)
        data = json.loads(res.read().decode("utf-8"))
        self.assertIn("options", data)
        self.assertGreaterEqual(len(data["options"]), 2)

    def test_battle_export_endpoint(self):
        battle_payload = {
            "scenario_title": "Laptop Under ₹55,000",
            "scenario_description": "Test description",
            "budget": "₹55,000",
            "options": main.PRESETS[0]["options"],
            "criteria": [],
            "agent_pitches": [],
            "clash_rebuttals": [],
            "composite_scores": [{"name": "Acer Swift", "price": "₹54,990", "composite_score": 86.5, "cost_score": 82, "performance_score": 89, "reliability_score": 79, "practical_score": 93, "risk_score": 80}],
            "arbiter_verdict": {
                "winner_option_id": "acer-swift",
                "winner_option_name": "Acer Swift Go 14 OLED",
                "winner_score": 86.5,
                "confidence_level": "Decisive",
                "verdict_summary": "Top choice",
                "key_reasons": ["Reason 1"],
                "best_alternative_id": "lenovo",
                "best_alternative_name": "Lenovo ThinkBook 15",
                "alternative_condition": "If you want durability",
                "trade_off_analysis": [],
                "who_should_pick_what": [{"persona": "Coder", "recommendation": "Acer", "why": "OLED screen"}],
            },
        }
        res = self.post_json("/api/battle/export", {"battle": battle_payload})
        self.assertEqual(res.status, 200)
        data = json.loads(res.read().decode("utf-8"))
        self.assertIn("markdown", data)
        self.assertIn("AI Decision Battle Report", data["markdown"])


if __name__ == "__main__":
    unittest.main()
