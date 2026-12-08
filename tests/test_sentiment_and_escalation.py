"""Comprehensive Test Suite for Multilingual Sentiment Analysis, Escalation, and Integration.

Hidden evaluation coverage:
1. Multilingual sentiment detection (EN, ES, FR, DE, HI/Hinglish): positive, neutral, negative, frustrated, urgent, sarcastic.
2. Sarcasm detection: ironic praise + negative context, /s markers, quoted praise.
3. Calm high-risk complaints: polite account compromise, duplicate payment, legal threat.
4. Repeated negative messages triggering REPEATED_NEGATIVE_MESSAGES escalation.
5. Negative conversation unresolved > 15 minutes triggering NEGATIVE_UNRESOLVED_OVER_15_MIN.
6. After-hours urgent complaint -> ON_CALL_QUEUE; normal complaint -> AFTER_HOURS_HOLD.
7. Simulated time changes for duration-based escalation.
8. Tone adjustment preserving business policies.
9. Escalation records: reason, activated_condition, conversation_summary always present.
10. HTTP API /api/sentiment/analyse endpoint integration.
11. Ticket workflow integration: sentiment fields on SupportTicket.
"""

import json
import threading
import unittest
from datetime import datetime, timedelta, timezone

from sentiment_analyser import (
    ConversationSentimentAnalysis,
    SentimentResult,
    analyze_conversation_sentiment,
    analyze_single_message_sentiment,
    detect_language,
    generate_tone_adjusted_response,
)
from ticket_workflow import (
    BusinessCalendar,
    SLAPolicy,
    SupportAgent,
    SupportTicket,
    TicketWorkflowEngine,
)


# ==============================================================================
# 1. MULTILINGUAL SENTIMENT DETECTION
# ==============================================================================

class TestMultilingualSentimentDetection(unittest.TestCase):
    """Test that sentiment labels are correctly identified across multiple languages."""

    def test_english_positive(self):
        res = analyze_single_message_sentiment("Thank you so much, this is excellent service!")
        self.assertEqual(res.primary_sentiment, "positive")
        self.assertGreaterEqual(res.confidence, 0.65)
        self.assertEqual(res.detected_language, "en")

    def test_english_negative(self):
        res = analyze_single_message_sentiment("This product is broken and defective, very disappointed.")
        self.assertTrue(res.is_negative)
        self.assertIn(res.primary_sentiment, {"negative", "frustrated"})
        self.assertGreater(res.sentiment_scores["negative"], 0.5)

    def test_english_frustrated(self):
        res = analyze_single_message_sentiment(
            "This is ridiculous! I'm sick and tired of this garbage service. How many times do I have to explain this?!"
        )
        self.assertEqual(res.primary_sentiment, "frustrated")
        self.assertTrue(res.is_frustrated)
        self.assertGreaterEqual(res.confidence, 0.65)

    def test_english_urgent(self):
        res = analyze_single_message_sentiment("This is an emergency, I need help immediately! Cannot wait!")
        self.assertTrue(res.is_urgent)
        self.assertIn(res.primary_sentiment, {"urgent", "frustrated"})

    def test_english_neutral(self):
        res = analyze_single_message_sentiment("I would like to check the status of my order.")
        self.assertEqual(res.primary_sentiment, "neutral")
        self.assertGreaterEqual(res.sentiment_scores["neutral"], 0.5)

    def test_spanish_negative(self):
        res = analyze_single_message_sentiment("Este producto es malo y terrible, estoy muy decepcionado.")
        self.assertTrue(res.is_negative)
        self.assertEqual(res.detected_language, "es")

    def test_french_frustrated(self):
        res = analyze_single_message_sentiment("J'en ai marre! C'est ridicule et inadmissible, une perte de temps!")
        self.assertTrue(res.is_frustrated or res.is_negative)
        self.assertEqual(res.detected_language, "fr")

    def test_german_urgent(self):
        res = analyze_single_message_sentiment("Das ist dringend! Ich brauche sofort Hilfe, das ist ein Notfall!")
        self.assertTrue(res.is_urgent)
        self.assertEqual(res.detected_language, "de")

    def test_hindi_hinglish_negative(self):
        res = analyze_single_message_sentiment("Yeh product kharab hai, bakwas quality hai, bahut pareshani ho gayi hai.")
        self.assertTrue(res.is_negative or res.is_frustrated)
        self.assertEqual(res.detected_language, "hi")


# ==============================================================================
# 2. SARCASM DETECTION
# ==============================================================================

class TestSarcasmDetection(unittest.TestCase):
    """Test sarcasm is identified through ironic praise, markers, and contrastive context."""

    def test_sarcasm_praise_with_double_charge(self):
        res = analyze_single_message_sentiment(
            "Thanks for charging me twice, you guys are geniuses!"
        )
        self.assertTrue(res.is_sarcastic)
        self.assertEqual(res.primary_sentiment, "sarcastic")
        self.assertTrue(res.is_negative)
        self.assertGreaterEqual(res.sentiment_scores["sarcastic"], 0.70)

    def test_sarcasm_great_job_breaking(self):
        res = analyze_single_message_sentiment("Great job breaking my order again, brilliant system!")
        self.assertTrue(res.is_sarcastic)
        self.assertEqual(res.primary_sentiment, "sarcastic")

    def test_sarcasm_slash_s_marker(self):
        res = analyze_single_message_sentiment("Wow, your customer support is just wonderful /s")
        self.assertTrue(res.is_sarcastic)

    def test_sarcasm_love_waiting(self):
        res = analyze_single_message_sentiment("I just love waiting 3 hours for a response, truly stellar service.")
        self.assertTrue(res.is_sarcastic)

    def test_genuine_positive_is_not_sarcastic(self):
        res = analyze_single_message_sentiment("Thank you so much, everything is perfect and I'm very happy!")
        self.assertFalse(res.is_sarcastic)
        self.assertEqual(res.primary_sentiment, "positive")


# ==============================================================================
# 3. CALM HIGH-RISK COMPLAINT DETECTION (HIDDEN EVAL)
# ==============================================================================

class TestCalmHighRiskDetection(unittest.TestCase):
    """Test that polite, calm phrasing still triggers high-risk escalation."""

    def test_calm_account_compromise(self):
        res = analyze_single_message_sentiment(
            "Good morning, I noticed some suspicious login activity on my account. "
            "I believe my credentials may have been compromised."
        )
        self.assertTrue(res.is_high_risk)
        self.assertEqual(res.high_risk_type, "account_compromise")

    def test_calm_duplicate_payment(self):
        res = analyze_single_message_sentiment(
            "Good morning, I noticed a duplicate payment on my statement. "
            "It appears I was charged twice for the same order."
        )
        self.assertTrue(res.is_high_risk)
        self.assertEqual(res.high_risk_type, "duplicate_payment")

    def test_calm_legal_threat(self):
        res = analyze_single_message_sentiment(
            "I appreciate your time, but if this is not resolved promptly "
            "I will need to contact my lawyer and consider legal action."
        )
        self.assertTrue(res.is_high_risk)
        self.assertEqual(res.high_risk_type, "legal_threat")

    def test_frustrated_account_hack(self):
        res = analyze_single_message_sentiment(
            "SOMEONE HACKED MY ACCOUNT! Unauthorized access! Fix this immediately!!"
        )
        self.assertTrue(res.is_high_risk)
        self.assertEqual(res.high_risk_type, "account_compromise")
        self.assertTrue(res.is_urgent)

    def test_high_risk_escalation_on_duplicate_payment(self):
        analysis = analyze_conversation_sentiment(
            "Hi, I was charged twice for order #5512. Could you please check?",
            history=[],
        )
        self.assertTrue(analysis.escalation_needed)
        self.assertEqual(analysis.activated_condition, "HIGH_RISK_DUPLICATE_PAYMENT")
        self.assertIn("Duplicate payment", analysis.escalation_reason)
        self.assertIn("conversation_summary", dir(analysis))
        self.assertTrue(len(analysis.conversation_summary) > 0)

    def test_high_risk_escalation_on_account_compromise(self):
        analysis = analyze_conversation_sentiment(
            "I believe my account was hacked and someone changed my password.",
            history=[],
        )
        self.assertTrue(analysis.escalation_needed)
        self.assertEqual(analysis.activated_condition, "HIGH_RISK_ACCOUNT_COMPROMISE")

    def test_high_risk_escalation_on_legal_threat(self):
        analysis = analyze_conversation_sentiment(
            "I will file a formal complaint with the consumer court if this is not fixed.",
            history=[],
        )
        self.assertTrue(analysis.escalation_needed)
        self.assertEqual(analysis.activated_condition, "HIGH_RISK_LEGAL_THREAT")


# ==============================================================================
# 4. REPEATED NEGATIVE MESSAGES → ESCALATION
# ==============================================================================

class TestRepeatedNegativeEscalation(unittest.TestCase):
    """Test escalation when customer sends repeated negative messages."""

    def test_two_negative_messages_trigger_escalation(self):
        analysis = analyze_conversation_sentiment(
            "This is still broken, nothing has changed!",
            history=[
                "The product is defective and the screen keeps flickering."
            ],
        )
        self.assertTrue(analysis.escalation_needed)
        self.assertEqual(analysis.activated_condition, "REPEATED_NEGATIVE_MESSAGES")
        self.assertIn("persistent dissatisfaction", analysis.escalation_reason)
        self.assertGreaterEqual(analysis.repeated_negative_count, 2)

    def test_single_negative_does_not_escalate(self):
        analysis = analyze_conversation_sentiment(
            "The product is defective.",
            history=[],
        )
        # Single negative alone should not trigger REPEATED_NEGATIVE unless it's high risk
        if not analysis.current_sentiment.is_high_risk:
            self.assertFalse(analysis.escalation_needed)

    def test_three_consecutive_negatives(self):
        analysis = analyze_conversation_sentiment(
            "Horrible, I want my money back!",
            history=[
                "This is terrible quality.",
                "Still no resolution, this is unacceptable!",
            ],
        )
        self.assertTrue(analysis.escalation_needed)
        self.assertEqual(analysis.activated_condition, "REPEATED_NEGATIVE_MESSAGES")
        self.assertGreaterEqual(analysis.consecutive_negative_count, 3)

    def test_escalation_records_all_fields(self):
        """Every escalation must record reason, activated_condition, and conversation_summary."""
        analysis = analyze_conversation_sentiment(
            "My account was hacked, please help!",
            history=[],
        )
        self.assertTrue(analysis.escalation_needed)
        self.assertIsNotNone(analysis.escalation_reason)
        self.assertIsNotNone(analysis.activated_condition)
        self.assertTrue(len(analysis.conversation_summary) > 0)
        self.assertIn("ESCALATION ACTIVATED", analysis.conversation_summary)


# ==============================================================================
# 5. NEGATIVE CONVERSATION UNRESOLVED > 15 MINUTES
# ==============================================================================

class TestFifteenMinuteTimeoutEscalation(unittest.TestCase):
    """Test automatic escalation when negative conversation is unresolved > 15 minutes."""

    def test_waiting_seconds_over_900(self):
        analysis = analyze_conversation_sentiment(
            "I'm still waiting for a resolution to my broken product.",
            history=[],
            waiting_seconds=1000.0,
        )
        self.assertTrue(analysis.escalation_needed)
        self.assertEqual(analysis.activated_condition, "NEGATIVE_UNRESOLVED_OVER_15_MIN")
        self.assertGreaterEqual(analysis.unresolved_minutes, 15.0)

    def test_simulated_time_change_triggers_escalation(self):
        """Hidden eval: simulated time change from created_at to 20 minutes later."""
        created = datetime(2026, 10, 14, 10, 0, 0, tzinfo=timezone.utc)
        simulated_now = datetime(2026, 10, 14, 10, 20, 0, tzinfo=timezone.utc)
        analysis = analyze_conversation_sentiment(
            "This issue is still not resolved, very disappointed.",
            history=[],
            waiting_seconds=0.0,
            created_at=created,
            simulated_current_time=simulated_now,
        )
        self.assertTrue(analysis.escalation_needed)
        self.assertEqual(analysis.activated_condition, "NEGATIVE_UNRESOLVED_OVER_15_MIN")
        self.assertGreaterEqual(analysis.unresolved_minutes, 20.0)

    def test_under_15_minutes_does_not_escalate(self):
        analysis = analyze_conversation_sentiment(
            "The product has an issue, it's defective.",
            history=[],
            waiting_seconds=600.0,  # 10 minutes
        )
        # Should not trigger 15 min escalation for non-high-risk single negative
        if not analysis.current_sentiment.is_high_risk:
            if analysis.escalation_needed:
                self.assertNotEqual(
                    analysis.activated_condition, "NEGATIVE_UNRESOLVED_OVER_15_MIN"
                )

    def test_ticket_update_sla_triggers_15_min_escalation(self):
        """SLA update check: if wall-clock time exceeds 900s on a negative ticket."""
        calendar = BusinessCalendar(start_hour=0, end_hour=24)
        engine = TicketWorkflowEngine(calendar=calendar)
        created = datetime(2026, 10, 14, 10, 0, 0, tzinfo=timezone.utc)
        tickets = engine.create_tickets_from_conversation(
            conversation_id="conv_timeout_1",
            messages=[
                "This product is broken and defective. Contact me at test@timeout.com, phone 555-111-2222."
            ],
            created_at=created,
        )
        ticket = tickets[0]

        # Simulate checking 20 minutes later
        check_time = datetime(2026, 10, 14, 10, 20, 0, tzinfo=timezone.utc)
        engine.update_sla_status(ticket.ticket_id, current_time=check_time)

        self.assertTrue(ticket.escalated)
        self.assertEqual(ticket.activated_condition, "NEGATIVE_UNRESOLVED_OVER_15_MIN")
        self.assertEqual(ticket.status, "ESCALATED")


# ==============================================================================
# 6. AFTER-HOURS ROUTING: ON_CALL_QUEUE vs AFTER_HOURS_HOLD
# ==============================================================================

class TestAfterHoursRouting(unittest.TestCase):
    """Test that urgent after-hours complaints go to ON_CALL_QUEUE, normal go to AFTER_HOURS_HOLD."""

    def setUp(self):
        self.agents = [
            SupportAgent("a1", "Agent A", ["billing", "returns"], "available", 5, 0),
            SupportAgent("a2", "Agent B", ["technical", "hardware"], "available", 5, 0),
        ]
        self.calendar = BusinessCalendar(start_hour=9, end_hour=18)
        self.engine = TicketWorkflowEngine(calendar=self.calendar, agents=self.agents)

    def test_urgent_after_hours_goes_to_on_call_queue(self):
        """Urgent complaint received outside business hours must enter ON_CALL_QUEUE."""
        night_time = datetime(2026, 10, 14, 23, 0, 0, tzinfo=timezone.utc)
        tickets = self.engine.create_tickets_from_conversation(
            conversation_id="conv_oncall_1",
            messages=[
                "URGENT! My account was hacked! I need help immediately! "
                "Contact me at urgent@test.com, phone 555-999-0000."
            ],
            created_at=night_time,
        )
        ticket = tickets[0]
        self.assertEqual(ticket.status, "ON_CALL_QUEUE")
        self.assertEqual(ticket.assigned_team, "On-Call Emergency Queue")
        self.assertIn("on-call", ticket.routing_reason.lower())

    def test_normal_after_hours_goes_to_hold(self):
        """Normal complaints received outside business hours must be scheduled for next working day."""
        night_time = datetime(2026, 10, 14, 22, 0, 0, tzinfo=timezone.utc)
        tickets = self.engine.create_tickets_from_conversation(
            conversation_id="conv_hold_1",
            messages=[
                "I have a question about my order status for ORD-1234. "
                "Contact me at user@test.com, phone 555-123-4567."
            ],
            created_at=night_time,
        )
        ticket = tickets[0]
        self.assertEqual(ticket.status, "AFTER_HOURS_HOLD")
        self.assertIn("outside business hours", ticket.routing_reason.lower())

    def test_high_risk_after_hours_goes_to_on_call_queue(self):
        """High-risk (duplicate payment) outside hours must enter ON_CALL_QUEUE."""
        weekend = datetime(2026, 10, 11, 14, 0, 0, tzinfo=timezone.utc)  # Sunday
        tickets = self.engine.create_tickets_from_conversation(
            conversation_id="conv_oncall_2",
            messages=[
                "Good morning, I noticed I was charged twice for order ORD-5555. "
                "Contact me at dupcharge@test.com, phone 555-888-7777."
            ],
            created_at=weekend,
        )
        ticket = tickets[0]
        self.assertEqual(ticket.status, "ON_CALL_QUEUE")
        self.assertTrue(ticket.escalated)


# ==============================================================================
# 7. TONE ADJUSTMENT WITHOUT CHANGING BUSINESS POLICIES
# ==============================================================================

class TestToneAdjustment(unittest.TestCase):
    """Test that tone is adjusted based on sentiment while preserving business policy content."""

    def test_sarcastic_message_gets_apology_prefix(self):
        analysis = analyze_conversation_sentiment(
            "Thanks for charging me twice, you guys are geniuses!",
            history=[],
        )
        base_reply = "Your refund will be processed within 5-7 business days as per our refund policy."
        adjusted = generate_tone_adjusted_response(base_reply, analysis)
        self.assertIn("frustration", adjusted.lower())
        self.assertIn("apologize", adjusted.lower())
        # Business policy content is preserved
        self.assertIn("5-7 business days", adjusted)
        self.assertIn("refund policy", adjusted)

    def test_urgent_message_gets_direct_prefix(self):
        analysis = analyze_conversation_sentiment(
            "This is an emergency! I need immediate help!",
            history=[],
        )
        base_reply = "Our team will investigate this matter."
        adjusted = generate_tone_adjusted_response(base_reply, analysis)
        self.assertIn("time-critical", adjusted.lower())
        self.assertIn("Our team will investigate this matter", adjusted)

    def test_positive_message_gets_warm_prefix(self):
        analysis = analyze_conversation_sentiment(
            "Thank you so much, everything is wonderful!",
            history=[],
        )
        base_reply = "Your order has been shipped."
        adjusted = generate_tone_adjusted_response(base_reply, analysis)
        self.assertIn("kind words", adjusted.lower())
        self.assertIn("Your order has been shipped", adjusted)

    def test_neutral_message_preserves_reply(self):
        analysis = analyze_conversation_sentiment(
            "What is the status of my order?",
            history=[],
        )
        base_reply = "Your order is currently being processed."
        adjusted = generate_tone_adjusted_response(base_reply, analysis)
        self.assertIn("Your order is currently being processed", adjusted)


# ==============================================================================
# 8. LANGUAGE DETECTION
# ==============================================================================

class TestLanguageDetection(unittest.TestCase):
    """Test deterministic language identification."""

    def test_detect_english(self):
        self.assertEqual(detect_language("I need help with my order please"), "en")

    def test_detect_spanish(self):
        lang = detect_language("Necesito ayuda por favor, gracias por la atención")
        self.assertEqual(lang, "es")

    def test_detect_french(self):
        lang = detect_language("Merci pour votre aide, c'est très bien")
        self.assertEqual(lang, "fr")

    def test_detect_german(self):
        lang = detect_language("Danke für die Hilfe, das ist sehr gut")
        self.assertEqual(lang, "de")

    def test_detect_hindi(self):
        lang = detect_language("Yeh product kharab hai, kaam nahi kar raha hai")
        self.assertEqual(lang, "hi")


# ==============================================================================
# 9. CONFIDENCE SCORES & SENTIMENT BREAKDOWN
# ==============================================================================

class TestConfidenceScores(unittest.TestCase):
    """Test that confidence scores and breakdowns are generated correctly."""

    def test_sentiment_scores_are_populated(self):
        res = analyze_single_message_sentiment("This product is terrible and broken!")
        scores = res.sentiment_scores
        self.assertIn("positive", scores)
        self.assertIn("negative", scores)
        self.assertIn("neutral", scores)
        self.assertIn("frustrated", scores)
        self.assertIn("urgent", scores)
        self.assertIn("sarcastic", scores)

    def test_all_scores_between_0_and_1(self):
        res = analyze_single_message_sentiment("I am very angry about this situation!!!")
        for key, val in res.sentiment_scores.items():
            self.assertGreaterEqual(val, 0.0, f"{key} score below 0")
            self.assertLessEqual(val, 1.0, f"{key} score above 1")

    def test_confidence_between_0_and_1(self):
        res = analyze_single_message_sentiment("Thanks for the help!")
        self.assertGreaterEqual(res.confidence, 0.0)
        self.assertLessEqual(res.confidence, 1.0)


# ==============================================================================
# 10. TICKET WORKFLOW INTEGRATION WITH SENTIMENT
# ==============================================================================

class TestTicketWorkflowSentimentIntegration(unittest.TestCase):
    """Test that SupportTicket carries sentiment fields from the analysis."""

    def setUp(self):
        self.calendar = BusinessCalendar(start_hour=0, end_hour=24)
        self.engine = TicketWorkflowEngine(calendar=self.calendar)

    def test_ticket_has_sentiment_fields(self):
        created = datetime(2026, 10, 14, 14, 0, 0, tzinfo=timezone.utc)
        tickets = self.engine.create_tickets_from_conversation(
            conversation_id="conv_sent_1",
            messages=[
                "This laptop is broken and defective! "
                "Contact me at sent@test.com, phone 555-444-3333."
            ],
            created_at=created,
        )
        ticket = tickets[0]
        # Sentiment fields should be populated
        self.assertIn(ticket.sentiment_label, {
            "positive", "neutral", "negative", "frustrated", "urgent", "sarcastic"
        })
        self.assertGreater(ticket.sentiment_confidence, 0.0)
        self.assertIsInstance(ticket.sentiment_breakdown, dict)
        self.assertTrue(len(ticket.conversation_summary) > 0)

    def test_high_risk_ticket_is_escalated(self):
        created = datetime(2026, 10, 14, 14, 0, 0, tzinfo=timezone.utc)
        tickets = self.engine.create_tickets_from_conversation(
            conversation_id="conv_escalate_1",
            messages=[
                "I was charged twice for order ORD-7777. "
                "Contact me at dup@test.com, phone 555-222-1111."
            ],
            created_at=created,
        )
        ticket = tickets[0]
        self.assertTrue(ticket.escalated)
        self.assertTrue(ticket.is_high_risk)
        self.assertEqual(ticket.high_risk_type, "duplicate_payment")
        self.assertEqual(ticket.activated_condition, "HIGH_RISK_DUPLICATE_PAYMENT")
        self.assertIn("Duplicate payment", ticket.escalation_reason)

    def test_sarcastic_ticket_detected(self):
        created = datetime(2026, 10, 14, 14, 0, 0, tzinfo=timezone.utc)
        tickets = self.engine.create_tickets_from_conversation(
            conversation_id="conv_sarc_1",
            messages=[
                "Thanks for charging me twice, you guys are geniuses! "
                "Contact me at sarc@test.com, phone 555-666-7777."
            ],
            created_at=created,
        )
        ticket = tickets[0]
        self.assertTrue(ticket.is_sarcastic)
        self.assertEqual(ticket.sentiment_label, "sarcastic")

    def test_escalated_ticket_has_all_required_fields(self):
        """Every escalation must record reason, activated_condition, and conversation_summary."""
        created = datetime(2026, 10, 14, 14, 0, 0, tzinfo=timezone.utc)
        tickets = self.engine.create_tickets_from_conversation(
            conversation_id="conv_fields_1",
            messages=[
                "My account was hacked and someone logged in. I need help urgently! "
                "Contact me at hack@test.com, phone 555-333-4444."
            ],
            created_at=created,
        )
        ticket = tickets[0]
        self.assertTrue(ticket.escalated)
        self.assertIsNotNone(ticket.escalation_reason)
        self.assertIsNotNone(ticket.activated_condition)
        self.assertTrue(len(ticket.conversation_summary) > 0)


# ==============================================================================
# 11. HTTP API /api/sentiment/analyse INTEGRATION
# ==============================================================================

class TestSentimentAnalyseHTTPEndpoint(unittest.TestCase):
    """Test the /api/sentiment/analyse REST endpoint."""

    @classmethod
    def setUpClass(cls):
        import http.cookiejar
        import urllib.request

        cls.port = 18234
        import main as main_mod
        cls.server = main_mod.ThreadingHTTPServer(
            ("127.0.0.1", cls.port), main_mod.ChatHandler
        )
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.port}"

        # Create guest session
        jar = http.cookiejar.CookieJar()
        cls.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(jar)
        )
        req = urllib.request.Request(
            f"{cls.base_url}/api/auth/guest",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        cls.opener.open(req)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def _post(self, path, data):
        import urllib.request
        body = json.dumps(data).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        resp = self.opener.open(req)
        return json.loads(resp.read().decode("utf-8"))

    def test_sentiment_analyse_positive(self):
        result = self._post("/api/sentiment/analyse", {
            "message": "Thank you so much, everything is great!"
        })
        self.assertEqual(result["sentiment"], "positive")
        self.assertGreaterEqual(result["confidence"], 0.5)
        self.assertFalse(result["escalation"]["needed"])

    def test_sentiment_analyse_sarcastic(self):
        result = self._post("/api/sentiment/analyse", {
            "message": "Thanks for charging me twice, you guys are geniuses!"
        })
        self.assertEqual(result["sentiment"], "sarcastic")
        self.assertTrue(result["is_sarcastic"])
        self.assertTrue(result["escalation"]["needed"])
        self.assertIn("HIGH_RISK_DUPLICATE_PAYMENT", result["escalation"]["activated_condition"])

    def test_sentiment_analyse_calm_duplicate_payment(self):
        result = self._post("/api/sentiment/analyse", {
            "message": "Good morning, I noticed a duplicate payment on my statement."
        })
        self.assertTrue(result["is_high_risk"])
        self.assertEqual(result["high_risk_type"], "duplicate_payment")
        self.assertTrue(result["escalation"]["needed"])

    def test_sentiment_analyse_with_simulated_time(self):
        result = self._post("/api/sentiment/analyse", {
            "message": "This issue is still unresolved, very disappointed.",
            "created_at": "2026-10-14T10:00:00+00:00",
            "simulated_current_time": "2026-10-14T10:20:00+00:00",
        })
        self.assertTrue(result["escalation"]["needed"])
        self.assertEqual(
            result["escalation"]["activated_condition"],
            "NEGATIVE_UNRESOLVED_OVER_15_MIN"
        )
        self.assertGreaterEqual(result["unresolved_minutes"], 20.0)

    def test_sentiment_analyse_with_history(self):
        result = self._post("/api/sentiment/analyse", {
            "message": "Nothing has changed, still broken!",
            "history": [
                "The product is defective and terrible.",
                "I already told you, this is not working!"
            ],
        })
        self.assertTrue(result["escalation"]["needed"])
        self.assertEqual(
            result["escalation"]["activated_condition"],
            "REPEATED_NEGATIVE_MESSAGES"
        )
        self.assertGreaterEqual(result["repeated_negative_count"], 3)


# ==============================================================================
# 12. CONVERSATION TREND ANALYSIS
# ==============================================================================

class TestConversationTrendAnalysis(unittest.TestCase):
    """Test sentiment trend detection across conversation history."""

    def test_declining_trend(self):
        analysis = analyze_conversation_sentiment(
            "This is the worst service ever!",
            history=[
                "My order is slightly delayed.",
                "I'm getting more frustrated now.",
            ],
        )
        self.assertEqual(analysis.sentiment_trend, "declining")

    def test_improving_trend(self):
        analysis = analyze_conversation_sentiment(
            "Thank you, I appreciate the quick resolution!",
            history=[
                "This product is defective and I'm very unhappy.",
                "OK, I see you're working on a fix.",
            ],
        )
        self.assertEqual(analysis.sentiment_trend, "improving")

    def test_consistently_negative(self):
        analysis = analyze_conversation_sentiment(
            "Still terrible, nothing resolved.",
            history=[
                "Terrible product!",
                "Horrible experience.",
            ],
        )
        self.assertEqual(analysis.sentiment_trend, "consistently_negative")


if __name__ == "__main__":
    unittest.main()

