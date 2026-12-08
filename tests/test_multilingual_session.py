"""Comprehensive Tests for Multilingual Support, Context Retention, Session Isolation,
Clarification, Spell/Transliteration Tolerance, Multi-Request, Corrections, and Session Lifecycle.
"""

import http.cookiejar
import json
import threading
import unittest
import urllib.request
from datetime import datetime, timedelta, timezone

import main
from multilingual_session import (
    ChatbotConfig,
    MultilingualConversationManager,
    analyze_message,
    extract_all_entities,
)
from indian_language_support import INDIAN_LANGUAGE_NAMES


class TestMultilingualAndMixedSwitching(unittest.TestCase):
    """Verify 3+ additional languages, mixed-language messages, and mid-conversation switching."""

    def setUp(self):
        self.cfg = ChatbotConfig()
        self.mgr = MultilingualConversationManager(self.cfg)
        self.t0 = datetime(2026, 11, 1, 10, 0, 0, tzinfo=timezone.utc)

    def test_supports_spanish_french_german_hindi_beyond_english(self):
        cases = [
            ("Hola, donde esta mi pedido ORD-1001?", "es", "order_status"),
            ("Bonjour, je veux annuler ma commande ORD-1002.", "fr", "cancel_order"),
            ("Hallo, ich moechte eine Rueckerstattung fuer Bestellung ORD-1003.", "de", "refund_request"),
            ("Namaste, mera order ORD-1004 kab aayega?", "hi", "order_status"),
        ]
        for idx, (msg, expected_lang, expected_intent) in enumerate(cases):
            res = self.mgr.handle_message(f"cust_lang_{idx}", msg, current_time=self.t0)
            self.assertEqual(res["language"], expected_lang, f"Failed for: {msg}")
            self.assertEqual(res["intent"], expected_intent, f"Failed intent for: {msg}")
            self.assertFalse(res["needs_clarification"], f"Unexpected clarification for: {msg}")

    def test_mixed_language_message_detection_and_understanding(self):
        res = self.mgr.handle_message(
            "cust_mix",
            "Hola, where is mi pedido ORD-4521? Necesito help por favor.",
            current_time=self.t0,
        )
        self.assertTrue(res["is_mixed_language"])
        self.assertIn("es", res["detected_languages"])
        self.assertIn("en", res["detected_languages"])
        self.assertIn("ORD-4521", res["entities"]["order_ids"])
        self.assertIn(res["intent"], {"order_status", "technical_support"})

    def test_language_switching_preserves_entities_and_context(self):
        t = self.t0
        # Turn 1: English with name, order ID, product code, date
        r1 = self.mgr.handle_message(
            "cust_switch",
            "Hello, my name is Carlos Mendez. Please check order ORD-7788 for SKU-440X scheduled for 2026-12-20.",
            current_time=t,
        )
        self.assertEqual(r1["language"], "en")
        self.assertEqual(r1["entities"]["customer_name"], "Carlos Mendez")
        self.assertEqual(r1["entities"]["active_order_id"], "ORD-7788")
        self.assertEqual(r1["entities"]["active_product_code"], "SKU-440X")
        self.assertEqual(r1["entities"]["active_date"], "2026-12-20")

        # Turn 2: Switch to Spanish
        t += timedelta(minutes=2)
        r2 = self.mgr.handle_message(
            "cust_switch",
            "Gracias, quiero cambiar la fecha de entrega al 2026-12-25.",
            current_time=t,
        )
        self.assertEqual(r2["language"], "es")
        self.assertEqual(r2["intent"], "delivery_update")
        self.assertEqual(r2["entities"]["customer_name"], "Carlos Mendez")
        self.assertEqual(r2["entities"]["active_order_id"], "ORD-7788")
        self.assertEqual(r2["entities"]["active_product_code"], "SKU-440X")
        self.assertEqual(r2["entities"]["active_date"], "2026-12-25")

        # Turn 3: Switch to French follow-up using "la commande" / status
        t += timedelta(minutes=2)
        r3 = self.mgr.handle_message(
            "cust_switch",
            "Bonjour, quel est le statut de ma commande ?",
            current_time=t,
        )
        self.assertEqual(r3["language"], "fr")
        self.assertEqual(r3["intent"], "order_status")
        self.assertIn("ORD-7788", r3["reply"])

    def test_selected_response_language_works_for_all_scheduled_languages(self):
        for language in INDIAN_LANGUAGE_NAMES:
            result = self.mgr.handle_message(
                f"selected_{language}",
                "Please check order ORD-2201.",
                current_time=self.t0,
                preferred_language=language,
            )
            self.assertEqual(result["response_language"], language)
            self.assertEqual(result["intent"], "order_status")
            self.assertIn("ORD-2201", result["reply"])
            self.assertNotIn("current status", result["reply"])

    def test_selected_language_classifies_basic_native_script_request(self):
        result = self.mgr.handle_message(
            "tamil_native",
            "என் ஆர்டர் நிலை என்ன?",
            current_time=self.t0,
            preferred_language="ta",
        )
        self.assertEqual(result["language"], "ta")
        self.assertEqual(result["intent"], "order_status")
        self.assertIn("ஆர்டர் நிலை", result["reply"])

        auto_result = self.mgr.handle_message(
            "tamil_auto",
            "என் ஆர்டர் நிலை என்ன?",
            current_time=self.t0,
        )
        self.assertEqual(auto_result["language"], "ta")
        self.assertEqual(auto_result["intent"], "order_status")
        self.assertIn("ஆர்டர் நிலை", auto_result["reply"])

    def test_selected_language_still_clarifies_an_unknown_request(self):
        result = self.mgr.handle_message(
            "unknown_tamil",
            "unrecognized words",
            current_time=self.t0,
            preferred_language="ta",
        )
        self.assertTrue(result["needs_clarification"])
        self.assertEqual(result["clarification_reason"], "low_intent_confidence")
        self.assertNotIn("English, Spanish", result["reply"])


class TestEntityPreservationContextAndIsolation(unittest.TestCase):
    """Test exact entity preservation, >=10 message context retention, and session isolation."""

    def setUp(self):
        self.cfg = ChatbotConfig(max_context_messages=15)
        self.mgr = MultilingualConversationManager(self.cfg)
        self.t0 = datetime(2026, 11, 1, 10, 0, 0, tzinfo=timezone.utc)

    def test_retains_at_least_10_messages_and_entities_across_long_conversation(self):
        t = self.t0
        self.mgr.handle_message(
            "cust_long",
            "Hi, my name is Elena Rostova. My order ORD-5511 has product code PROD-99A for 2026-11-30.",
            current_time=t,
        )
        # Send 11 more follow-up messages (total 12 user turns = 24 stored messages)
        for i in range(11):
            t += timedelta(minutes=1)
            res = self.mgr.handle_message(
                "cust_long",
                f"Checking status update number {i + 1} please.",
                current_time=t,
            )

        # Should retain >= 10 turns (20 user+assistant entries) and all entities from turn 1
        self.assertGreaterEqual(res["context_message_count"], 20)
        self.assertEqual(res["entities"]["customer_name"], "Elena Rostova")
        self.assertEqual(res["entities"]["active_order_id"], "ORD-5511")
        self.assertEqual(res["entities"]["active_product_code"], "PROD-99A")
        self.assertEqual(res["entities"]["active_date"], "2026-11-30")

    def test_simultaneous_customer_sessions_are_completely_isolated(self):
        t = self.t0
        # Customer Alice in English
        r_a1 = self.mgr.handle_message(
            "alice",
            "My name is Alice Green, order ORD-1111 for SKU-101.",
            current_time=t,
        )
        # Customer Bob in Spanish concurrently
        r_b1 = self.mgr.handle_message(
            "bob",
            "Hola, me llamo Roberto Diaz, mi pedido es ORD-2222 producto SKU-202.",
            current_time=t + timedelta(seconds=5),
        )
        # Alice asks status
        r_a2 = self.mgr.handle_message(
            "alice",
            "What is the status of it?",
            current_time=t + timedelta(seconds=10),
        )
        # Bob asks cancellation
        r_b2 = self.mgr.handle_message(
            "bob",
            "Quiero cancelar ese pedido.",
            current_time=t + timedelta(seconds=15),
        )

        self.assertEqual(r_a2["language"], "en")
        self.assertEqual(r_a2["entities"]["customer_name"], "Alice Green")
        self.assertEqual(r_a2["entities"]["order_ids"], ["ORD-1111"])
        self.assertNotIn("ORD-2222", r_a2["reply"])

        self.assertEqual(r_b2["language"], "es")
        self.assertEqual(r_b2["entities"]["customer_name"], "Roberto Diaz")
        self.assertEqual(r_b2["entities"]["order_ids"], ["ORD-2222"])
        self.assertNotIn("ORD-1111", r_b2["reply"])


class TestClarificationAndAmbiguousFollowups(unittest.TestCase):
    """Test low language/intent confidence clarification and ambiguous follow-up resolution."""

    def setUp(self):
        self.cfg = ChatbotConfig(
            language_confidence_threshold=0.55,
            intent_confidence_threshold=0.50,
        )
        self.mgr = MultilingualConversationManager(self.cfg)
        self.t0 = datetime(2026, 11, 1, 10, 0, 0, tzinfo=timezone.utc)

    def test_gibberish_triggers_low_language_confidence_clarification(self):
        res = self.mgr.handle_message("cust_gib", "xzqv plmokn blorp", current_time=self.t0)
        self.assertTrue(res["needs_clarification"])
        self.assertEqual(res["clarification_reason"], "low_language_confidence")
        self.assertLess(res["language_confidence"], 0.55)

    def test_unconfigured_language_triggers_clarification(self):
        # Finnish is not in default supported_languages
        res = self.mgr.handle_message("cust_fi", "Missä on minun tilaukseni nyt?", current_time=self.t0)
        self.assertTrue(res["needs_clarification"])
        self.assertEqual(res["clarification_reason"], "low_language_confidence")

    def test_vague_message_triggers_low_intent_clarification(self):
        res = self.mgr.handle_message("cust_vague", "hello what?", current_time=self.t0)
        self.assertTrue(res["needs_clarification"])
        self.assertEqual(res["clarification_reason"], "low_intent_confidence")

    def test_ambiguous_followup_with_multiple_orders_requests_clarification_then_resolves(self):
        t = self.t0
        self.mgr.handle_message("cust_ambig", "Check order ORD-101 and order ORD-202.", current_time=t)

        # Ambiguous pronoun "it" when 2 orders are active in context
        t += timedelta(minutes=1)
        r_amb = self.mgr.handle_message("cust_ambig", "Please cancel it.", current_time=t)
        self.assertTrue(r_amb["needs_clarification"])
        self.assertEqual(r_amb["clarification_reason"], "ambiguous_followup")
        self.assertIn("ORD-101", r_amb["reply"])
        self.assertIn("ORD-202", r_amb["reply"])

        # Customer clarifies with exact order ID
        t += timedelta(minutes=1)
        r_res = self.mgr.handle_message("cust_ambig", "ORD-202", current_time=t)
        self.assertFalse(r_res["needs_clarification"])
        self.assertEqual(r_res["intent"], "cancel_order")
        self.assertIn("ORD-202", r_res["reply"])

    def test_anaphoric_request_with_no_prior_entities_triggers_clarification(self):
        r = self.mgr.handle_message(
            "cust_no_ref",
            "Check the status of it please.",
            current_time=self.t0,
        )
        self.assertTrue(r["needs_clarification"])
        self.assertEqual(r["clarification_reason"], "ambiguous_followup")

    def test_preserves_hyphenated_names_and_slash_dates(self):
        r = self.mgr.handle_message(
            "cust_hyph",
            "Hello, my name is Sarah O'Connor, check order AB-9088 product SKU-550 on 2026/12/24.",
            current_time=self.t0,
        )
        self.assertEqual(r["entities"]["customer_name"], "Sarah O'Connor")
        self.assertIn("2026/12/24", r["entities"]["dates"])
        self.assertIn("SKU-550", r["entities"]["product_codes"])


class TestSpellingTransliterationMultiRequestCorrections(unittest.TestCase):
    """Test spelling errors, transliterated inputs, multiple requests, and corrected info."""

    def setUp(self):
        self.cfg = ChatbotConfig()
        self.mgr = MultilingualConversationManager(self.cfg)
        self.t0 = datetime(2026, 11, 1, 10, 0, 0, tzinfo=timezone.utc)

    def test_spelling_errors_corrected_while_preserving_order_and_product_codes(self):
        res = self.mgr.handle_message(
            "cust_spell",
            "Wher is my orderr ORD-3001? I need a refnud for prodcut SKU-77B.",
            current_time=self.t0,
        )
        self.assertFalse(res["needs_clarification"])
        self.assertIn("ORD-3001", res["entities"]["order_ids"])
        self.assertIn("SKU-77B", res["entities"]["product_codes"])
        self.assertTrue(len(res["spell_corrections"]) >= 2)
        intents = [sr["intent"] for sr in res["sub_requests"]]
        self.assertIn("order_status", intents)
        self.assertIn("refund_request", intents)

    def test_transliterated_hinglish_and_unaccented_inputs(self):
        r_hi = self.mgr.handle_message(
            "cust_tr_hi",
            "Paise wapas chahiye order ORD-701 ke liye, bahut pareshani hai.",
            current_time=self.t0,
        )
        self.assertEqual(r_hi["language"], "hi")
        self.assertEqual(r_hi["intent"], "refund_request")
        self.assertIn("ORD-701", r_hi["entities"]["order_ids"])

        r_es = self.mgr.handle_message(
            "cust_tr_es",
            "Quiero devolucion para pedido ORD-801 por favor.",
            current_time=self.t0,
        )
        self.assertEqual(r_es["language"], "es")
        self.assertEqual(r_es["intent"], "return_exchange")
        self.assertIn("ORD-801", r_es["entities"]["order_ids"])

    def test_multiple_requests_in_single_message(self):
        res = self.mgr.handle_message(
            "cust_multi",
            "Please check status of ORD-101 and cancel ORD-202 and update delivery date to 2026-12-30.",
            current_time=self.t0,
        )
        intents = [sr["intent"] for sr in res["sub_requests"]]
        self.assertIn("order_status", intents)
        self.assertIn("cancel_order", intents)
        self.assertIn("delivery_update", intents)
        self.assertIn("ORD-101", res["reply"])
        self.assertIn("ORD-202", res["reply"])
        self.assertIn("2026-12-30", res["reply"])

    def test_corrected_information_updates_entities_cleanly(self):
        t = self.t0
        self.mgr.handle_message(
            "cust_corr",
            "Check order ORD-111 for SKU-100 on 2026-11-10.",
            current_time=t,
        )
        t += timedelta(minutes=2)
        r2 = self.mgr.handle_message(
            "cust_corr",
            "Sorry, I meant ORD-222 instead of ORD-111, and actually change the date to 2026-11-25.",
            current_time=t,
        )
        self.assertTrue(r2["is_correction"])
        self.assertEqual(r2["entities"]["active_order_id"], "ORD-222")
        self.assertNotIn("ORD-111", r2["entities"]["order_ids"])
        self.assertEqual(r2["entities"]["active_date"], "2026-11-25")
        self.assertTrue(len(r2["entities"]["correction_log"]) >= 2)
        self.assertIn("ORD-222", r2["reply"])


class TestSessionExpiryAndSummaryRestoration(unittest.TestCase):
    """Test 30-minute inactivity termination and 24-hour summary restoration vs fresh start."""

    def setUp(self):
        self.cfg = ChatbotConfig(
            inactivity_timeout_seconds=1800.0,   # 30 minutes
            summary_retention_seconds=86400.0,   # 24 hours
        )
        self.mgr = MultilingualConversationManager(self.cfg)
        self.t0 = datetime(2026, 11, 1, 9, 0, 0, tzinfo=timezone.utc)

    def test_session_active_before_30_minutes_and_ends_after_30_minutes(self):
        r1 = self.mgr.handle_message(
            "cust_exp",
            "Hello, my name is Priya Nair, checking order ORD-555 for SKU-90.",
            current_time=self.t0,
        )
        sess_id = r1["session_id"]

        # After 20 minutes: still ACTIVE
        t_20 = self.t0 + timedelta(minutes=20)
        st_20 = self.mgr.get_session_status("cust_exp", current_time=t_20)
        self.assertEqual(st_20["status"], "ACTIVE")
        self.assertEqual(st_20["session_id"], sess_id)

        # After 31 minutes: ENDED due to inactivity
        t_31 = self.t0 + timedelta(minutes=31)
        st_31 = self.mgr.get_session_status("cust_exp", current_time=t_31)
        self.assertEqual(st_31["status"], "ENDED")
        self.assertEqual(st_31["ended_reason"], "inactivity_timeout")
        self.assertIn("ORD-555", st_31["summary"])
        self.assertIn("Priya Nair", st_31["summary"])

    def test_return_within_24_hours_restores_conversation_summary(self):
        r1 = self.mgr.handle_message(
            "cust_ret",
            "Hello, my name is Marco Silva. Order ORD-880 product SKU-55.",
            current_time=self.t0,
        )
        first_session_id = r1["session_id"]

        # Customer returns after 5 hours (between 30m and 24h)
        t_5h = self.t0 + timedelta(hours=5)
        r2 = self.mgr.handle_message(
            "cust_ret",
            "Hi, checking the status again.",
            current_time=t_5h,
        )
        self.assertNotEqual(r2["session_id"], first_session_id)
        self.assertEqual(r2["session_status"], "RESTORED_FROM_SUMMARY")
        self.assertTrue(r2["restored_from_summary"])
        self.assertIsNotNone(r2["restored_summary"])
        self.assertIn("ORD-880", r2["restored_summary"])
        self.assertIn("Marco Silva", r2["restored_summary"])
        self.assertIn("ORD-880", r2["reply"])

    def test_return_after_24_hours_begins_fresh_new_session(self):
        r1 = self.mgr.handle_message(
            "cust_fresh",
            "Hello, my name is Julia Adams, checking order ORD-990.",
            current_time=self.t0,
        )
        first_session_id = r1["session_id"]

        # Customer returns after 25 hours (> 24h)
        t_25h = self.t0 + timedelta(hours=25)
        r2 = self.mgr.handle_message(
            "cust_fresh",
            "Hello!",
            current_time=t_25h,
        )
        self.assertNotEqual(r2["session_id"], first_session_id)
        self.assertEqual(r2["session_status"], "NEW")
        self.assertFalse(r2["restored_from_summary"])
        self.assertIsNone(r2["restored_summary"])
        self.assertIsNone(r2["entities"]["customer_name"])
        self.assertEqual(r2["entities"]["order_ids"], [])


class TestConfigurableSettingsAndHTTPEndpoints(unittest.TestCase):
    """Test configurable languages/thresholds/timings and HTTP endpoints."""

    @classmethod
    def setUpClass(cls):
        cls.server = main.ThreadingHTTPServer(("127.0.0.1", 0), main.ChatHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.port}"

        jar = http.cookiejar.CookieJar()
        cls.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
        req = urllib.request.Request(
            f"{cls.base_url}/api/auth/guest",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        cls.opener.open(req)

    @classmethod
    def tearDownClass(cls):
        # Reset global config back to defaults after tests
        main.CHAT_CONFIG.update(
            supported_languages=["en", "es", "fr", "de", "hi"],
            language_confidence_threshold=0.55,
            intent_confidence_threshold=0.50,
            inactivity_timeout_seconds=1800.0,
            summary_retention_seconds=86400.0,
        )
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def _get(self, path):
        resp = self.opener.open(f"{self.base_url}{path}")
        return json.loads(resp.read().decode("utf-8"))

    def _post(self, path, data):
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=json.dumps(data).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        resp = self.opener.open(req)
        return json.loads(resp.read().decode("utf-8"))

    def test_runtime_config_and_custom_language_pack(self):
        cfg = self._post("/api/chat/config", {
            "inactivity_timeout_seconds": 120,
            "summary_retention_seconds": 600,
            "custom_language_packs": {
                "pt": {
                    "indicators": ["ola", "meu", "pedido", "onde", "obrigado", "cancelar"],
                    "intents": {
                        "order_status": ["onde esta", "pedido"],
                        "cancel_order": ["cancelar"],
                    },
                }
            },
        })
        self.assertTrue(cfg["ok"])
        self.assertIn("pt", cfg["config"]["supported_languages"])
        self.assertEqual(cfg["config"]["inactivity_timeout_seconds"], 120.0)

        # Query using newly configured language 'pt'
        res = self._post("/api/chat/message", {
            "customer_id": "http_pt_user",
            "message": "Ola, onde esta meu pedido ORD-331?",
        })
        self.assertEqual(res["language"], "pt")
        self.assertEqual(res["intent"], "order_status")
        self.assertIn("ORD-331", res["entities"]["order_ids"])

    def test_chat_message_route_applies_selected_response_language(self):
        response = self._post("/api/chat/message", {
            "customer_id": "http_language_user",
            "message": "Please check order ORD-440.",
            "response_language": "ta",
        })
        self.assertEqual(response["response_language"], "ta")
        self.assertIn("ஆர்டர் நிலை", response["reply"])
        self.assertIn("ORD-440", response["reply"])

    def test_http_simulated_session_expiry_and_restore(self):
        self._post("/api/chat/config", {
            "inactivity_timeout_seconds": 1800,
            "summary_retention_seconds": 86400,
        })
        self._post("/api/chat/session/reset", {"customer_id": "http_sim_user"})

        t0 = "2026-11-02T10:00:00+00:00"
        r1 = self._post("/api/chat/message", {
            "customer_id": "http_sim_user",
            "message": "Hola, me llamo Ana Gomez, quiero revisar el pedido ORD-404.",
            "simulated_time": t0,
        })
        self.assertEqual(r1["language"], "es")
        self.assertEqual(r1["entities"]["customer_name"], "Ana Gomez")

        # Simulate +45 min check via GET /api/chat/session
        st = self._get("/api/chat/session?customer_id=http_sim_user&simulated_time=2026-11-02T10:45:00%2B00:00")
        self.assertEqual(st["status"], "ENDED")
        self.assertTrue(st["within_summary_retention"])

        # Simulate customer returning 2 hours later
        r2 = self._post("/api/chat/message", {
            "customer_id": "http_sim_user",
            "message": "Hola, cual es el estado?",
            "simulated_time": "2026-11-02T12:00:00+00:00",
        })
        self.assertTrue(r2["restored_from_summary"])
        self.assertIn("ORD-404", r2["restored_summary"])

    def test_sse_chat_endpoint_returns_multilingual_and_sentiment_metadata(self):
        req = urllib.request.Request(
            f"{self.base_url}/api/chat",
            data=json.dumps({
                "customer_id": "sse_user_1",
                "message": "Thanks for charging me twice for ORD-9900, you guys are geniuses!",
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        resp = self.opener.open(req)
        raw_sse = resp.read().decode("utf-8")
        events = [
            json.loads(line[6:])
            for line in raw_sse.splitlines()
            if line.startswith("data: ")
        ]
        final_evt = events[-1]
        self.assertTrue(final_evt["done"])
        self.assertEqual(final_evt["sentiment"]["label"], "sarcastic")
        self.assertTrue(final_evt["escalation"]["needed"])
        self.assertEqual(final_evt["escalation"]["activated_condition"], "HIGH_RISK_DUPLICATE_PAYMENT")
        self.assertIn("ORD-9900", final_evt["entities"]["order_ids"])
        # Business policy preserved in streamed reply
        text_combined = "".join(e.get("text", "") for e in events if "text" in e)
        self.assertIn("5-7 business days", text_combined)


if __name__ == "__main__":
    unittest.main()
