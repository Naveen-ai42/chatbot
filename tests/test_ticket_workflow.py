"""Comprehensive Evaluation Test Suite for Support Ticket Workflow & Routing Engine.

Evaluates all requirements:
1. Extraction of Customer, Contact (email/phone), Order ID, Product, Issue, and Evidence.
2. Mandatory information validation & targeted clarification generation.
3. Multi-dimensional priority calculation (Severity, Sentiment, Waiting Time, Customer Impact, SLA rules).
4. Intelligent routing by Agent Skills, Availability, Workload, and Business Hours.
5. SLA Engine:
   - Excludes configured weekends and holidays
   - Generates warning when 75% of allowed time is consumed
   - Automatically escalates priority and status upon breach
   - Runtime changes to SLA conditions & dynamic re-evaluation
6. Deduplication, related issue grouping, and separation of unrelated issues into distinct tickets.
7. Masked handoff summary for human support agents.
8. Hidden evaluation scenarios:
   - Duplicate tickets
   - Unavailable teams / overloaded specialists
   - After-hours requests with deferred SLA clock
   - Runtime changes to SLA conditions
9. HTTP API Endpoints integration (/api/ticket/create, /api/ticket/get, /api/ticket/list, /api/ticket/sla/update, /api/ticket/agents).
"""

import http.cookiejar
import json
import threading
import unittest
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

import main
import ticket_workflow
from ticket_workflow import (
    BusinessCalendar,
    SLAPolicy,
    SupportAgent,
    SupportTicket,
    TicketWorkflowEngine,
    calculate_priority,
    detect_issue_category,
    extract_contact_details,
    extract_customer_identity,
    split_unrelated_issues,
    validate_mandatory_information,
)


class TestEntityExtractionAndMandatoryValidation(unittest.TestCase):
    """Test extraction of customer, contact, order, product, issue, and mandatory validation."""

    def test_extract_all_entities_from_message(self):
        msg = (
            "Hello, my name is Johnathan Miller. I am writing regarding Order ORD-992288. "
            "My Vivobook 16X screen is flickering violently. "
            "You can contact me at john.miller@example.com or 555-432-8765."
        )
        name = extract_customer_identity(msg)
        email, phone = extract_contact_details(msg)
        cat = detect_issue_category(msg)

        self.assertEqual(name, "Johnathan Miller")
        self.assertEqual(email, "john.miller@example.com")
        self.assertIn("555-432-8765", phone)
        self.assertEqual(cat, "hardware")

    def test_missing_mandatory_contact_and_order_triggers_clarification(self):
        # Missing both contact and order/product for a billing issue
        missing, clarification = validate_mandatory_information(
            customer_name="Alice",
            customer_email=None,
            customer_phone=None,
            order_id=None,
            product=None,
            issue_summary="I was overcharged on my credit card statement.",
            issue_category="billing",
        )
        self.assertIn("contact_details", missing)
        self.assertIn("order_or_product", missing)
        self.assertIsNotNone(clarification)
        self.assertIn("contact email", clarification.lower())
        self.assertIn("order id", clarification.lower())

    def test_complete_mandatory_information_passes(self):
        missing, clarification = validate_mandatory_information(
            customer_name="Alice",
            customer_email="alice@example.com",
            customer_phone="555-123-4567",
            order_id="ORD-1001",
            product="ThinkBook 15",
            issue_summary="Laptop will not boot past the BIOS screen.",
            issue_category="hardware",
        )
        self.assertEqual(missing, [])
        self.assertIsNone(clarification)


class TestPriorityScoringDimensions(unittest.TestCase):
    """Test the 5 dimensions of priority calculation (Severity, Sentiment, Waiting Time, Impact, SLA)."""

    def test_critical_security_fraud_frustrated_ticket_yields_p1(self):
        text = (
            "Unacceptable! There is an unauthorized charge and fraud on my account. "
            "I demand this be resolved immediately or I will contact my lawyer!"
        )
        priority, score, breakdown = calculate_priority(
            issue_text=text,
            waiting_seconds=100000,  # > 24 hours
            is_vip=True,
            order_amount=85000.0,
        )
        self.assertEqual(priority, "P1_CRITICAL")
        self.assertGreaterEqual(score, 75.0)
        self.assertEqual(breakdown["severity"]["level"], "Critical")
        self.assertEqual(breakdown["sentiment"]["level"], "Frustrated")

    def test_minor_inquiry_with_polite_sentiment_yields_p4(self):
        text = "Hello, could you please give me tracking information or recommendations for a laptop sleeve? Thank you!"
        priority, score, breakdown = calculate_priority(
            issue_text=text,
            waiting_seconds=300,  # 5 minutes
            is_vip=False,
            order_amount=500.0,
        )
        self.assertEqual(priority, "P4_LOW")
        self.assertLess(score, 35.0)
        self.assertEqual(breakdown["severity"]["level"], "Low")


class TestIntelligentRoutingAndUnavailableTeams(unittest.TestCase):
    """Test agent skill matching, workload load-balancing, unavailable teams, and business hours."""

    def setUp(self):
        self.agents = [
            SupportAgent("a1", "Billing Pro", ["billing", "returns"], "available", 5, 2),
            SupportAgent("a2", "Billing Junior", ["billing"], "available", 5, 0),  # Least workload
            SupportAgent("a3", "Hardware Guru", ["hardware"], "offline", 5, 0),     # Offline
            SupportAgent("a4", "Hardware Busy", ["hardware"], "busy", 5, 4),        # Busy
        ]
        self.calendar = BusinessCalendar(start_hour=9, end_hour=18)
        self.engine = TicketWorkflowEngine(calendar=self.calendar, agents=self.agents)

    def test_routing_selects_least_loaded_qualified_agent(self):
        # Business hours timestamp (Wednesday 14:00)
        wed_2pm = datetime(2026, 10, 14, 14, 0, 0, tzinfo=timezone.utc)
        tickets = self.engine.create_tickets_from_conversation(
            conversation_id="conv_route_1",
            messages=[
                "I was charged twice for order ORD-5544. Contact me at user@test.com, phone 555-111-2222."
            ],
            created_at=wed_2pm,
        )
        self.assertEqual(len(tickets), 1)
        ticket = tickets[0]
        self.assertEqual(ticket.status, "ROUTED")
        self.assertEqual(ticket.assigned_agent_id, "a2")  # Least loaded billing agent
        self.assertEqual(ticket.assigned_agent_name, "Billing Junior")

    def test_unavailable_team_places_ticket_in_unassigned_queue(self):
        # Hardware agents: one is offline, one is busy
        wed_2pm = datetime(2026, 10, 14, 14, 0, 0, tzinfo=timezone.utc)
        tickets = self.engine.create_tickets_from_conversation(
            conversation_id="conv_route_2",
            messages=[
                "My Vivobook laptop screen is broken and fan is smoking. Contact me at dev@test.com, phone 555-999-8888."
            ],
            created_at=wed_2pm,
        )
        self.assertEqual(len(tickets), 1)
        ticket = tickets[0]
        self.assertEqual(ticket.status, "TEAM_UNAVAILABLE")
        self.assertIn("unavailable or at maximum workload", ticket.routing_reason.lower())

    def test_after_hours_request_places_ticket_on_hold(self):
        # Wednesday at 22:30 (outside 09:00 - 18:00)
        wed_night = datetime(2026, 10, 14, 22, 30, 0, tzinfo=timezone.utc)
        tickets = self.engine.create_tickets_from_conversation(
            conversation_id="conv_route_3",
            messages=[
                "Need help with order ORD-9999. Contact: night@test.com, phone: 555-000-1111."
            ],
            created_at=wed_night,
        )
        self.assertEqual(len(tickets), 1)
        ticket = tickets[0]
        self.assertEqual(ticket.status, "AFTER_HOURS_HOLD")
        self.assertIn("outside business hours", ticket.routing_reason.lower())


class TestSLAManagementCalendarAndEscalation(unittest.TestCase):
    """Test business calendar (excluding weekends & holidays), 75% warning, and breach escalation."""

    def setUp(self):
        # Calendar: Mon-Fri 09:00-18:00 (9 hours / 32,400s per day).
        # Holiday configured on Monday 2026-10-12.
        self.calendar = BusinessCalendar(
            start_hour=9,
            end_hour=18,
            working_days={0, 1, 2, 3, 4},
            holidays={"2026-10-12"},
        )
        self.policy = SLAPolicy(
            targets_seconds={"P1_CRITICAL": 7200.0, "P2_HIGH": 14400.0, "P3_MEDIUM": 28800.0, "P4_LOW": 86400.0},
            warning_ratio=0.75,
            breach_ratio=1.0,
        )
        self.engine = TicketWorkflowEngine(calendar=self.calendar, sla_policy=self.policy)

    def test_sla_calculation_excludes_weekends_and_holidays(self):
        # Ticket created Friday 2026-10-09 at 17:00 (1 hour before day end)
        # Target: P1_CRITICAL (2 business hours = 7200s)
        # Friday 17:00 -> 18:00 consumes 1 hour (3600s)
        # Weekend (Saturday Oct 10, Sunday Oct 11) is excluded!
        # Monday Oct 12 is a configured holiday, so it is excluded!
        # Resumes Tuesday Oct 13 at 09:00 -> remaining 1 hour completes at 10:00!
        fri_5pm = datetime(2026, 10, 9, 17, 0, 0, tzinfo=timezone.utc)
        deadline = self.calendar.add_business_seconds(fri_5pm, 7200.0)

        expected_deadline = datetime(2026, 10, 13, 10, 0, 0, tzinfo=timezone.utc)
        self.assertEqual(deadline, expected_deadline)

    def test_sla_warning_generated_at_75_percent(self):
        wed_9am = datetime(2026, 10, 14, 9, 0, 0, tzinfo=timezone.utc)
        tickets = self.engine.create_tickets_from_conversation(
            conversation_id="conv_sla_1",
            messages=["Billing issue for ORD-8888. Email: test@sla.com, Phone: 555-222-3333."],
            created_at=wed_9am,
        )
        ticket = tickets[0]
        # Target is P3 (28,800s = 8 hours). 75% is 6 hours (21,600s).
        # At 15:30 (6.5 hours elapsed = 23,400s / 28,800s = ~81.25%)
        check_time = datetime(2026, 10, 14, 15, 30, 0, tzinfo=timezone.utc)
        self.engine.update_sla_status(ticket.ticket_id, current_time=check_time)

        self.assertTrue(ticket.sla_warning)
        self.assertFalse(ticket.sla_breached)
        self.assertGreaterEqual(ticket.sla_consumed_ratio, 0.75)
        self.assertLess(ticket.sla_consumed_ratio, 1.0)

    def test_sla_breach_triggers_automatic_escalation_and_priority_elevation(self):
        wed_9am = datetime(2026, 10, 14, 9, 0, 0, tzinfo=timezone.utc)
        tickets = self.engine.create_tickets_from_conversation(
            conversation_id="conv_sla_2",
            messages=["Issue with order ORD-4444. Email: test@sla.com, Phone: 555-222-3333."],
            created_at=wed_9am,
        )
        ticket = tickets[0]
        initial_priority = ticket.priority  # P3_MEDIUM

        # Check next business day at 10:00 (9 hours on Wed + 1 hour on Thu = 10 hours = 36,000s > 28,800s)
        thu_10am = datetime(2026, 10, 15, 10, 0, 0, tzinfo=timezone.utc)
        self.engine.update_sla_status(ticket.ticket_id, current_time=thu_10am)

        self.assertTrue(ticket.sla_breached)
        self.assertEqual(ticket.status, "BREACHED")
        self.assertTrue(ticket.escalated)
        self.assertIsNotNone(ticket.escalation_reason)
        # Priority should be elevated upon breach
        self.assertNotEqual(ticket.priority, initial_priority)
        self.assertEqual(ticket.priority, "P2_HIGH")

    def test_runtime_changes_to_sla_conditions(self):
        # Create ticket with standard P2 target (14,400s = 4 business hours)
        wed_9am = datetime(2026, 10, 14, 9, 0, 0, tzinfo=timezone.utc)
        tickets = self.engine.create_tickets_from_conversation(
            conversation_id="conv_sla_runtime",
            messages=["Laptop broken screen ORD-1234. Email: rt@test.com, Phone: 555-888-0000."],
            created_at=wed_9am,
        )
        ticket = tickets[0]
        ticket.priority = "P2_HIGH"
        ticket.sla_target_seconds = 14400.0

        # At 11:30 (2.5 hours elapsed). Under 4h target, consumed is 2.5/4 = 62.5% (no warning).
        check_time = datetime(2026, 10, 14, 11, 30, 0, tzinfo=timezone.utc)
        self.engine.update_sla_status(ticket.ticket_id, current_time=check_time)
        self.assertFalse(ticket.sla_warning)

        # Runtime change: SLA policy tightens P2 target from 4h to 3h (10,800s)
        self.engine.sla_policy.update_targets({"P2_HIGH": 10800.0})
        self.engine.recalculate_all_slas_runtime_change(current_time=check_time)

        # Now 2.5 hours out of 3 hours is 83.3% -> Warning triggered!
        updated_ticket = self.engine.tickets[ticket.ticket_id]
        self.assertEqual(updated_ticket.sla_target_seconds, 10800.0)
        self.assertTrue(updated_ticket.sla_warning)


class TestDeduplicationAndIssueSeparation(unittest.TestCase):
    """Test duplicate detection, grouping related issues, and separating unrelated issues."""

    def setUp(self):
        self.engine = TicketWorkflowEngine()

    def test_detect_duplicate_tickets(self):
        now = datetime(2026, 10, 14, 11, 0, 0, tzinfo=timezone.utc)
        msg1 = "Order ORD-7777 has not shipped yet. Contact: sam@test.com, Phone: 555-777-8888."
        tickets1 = self.engine.create_tickets_from_conversation("conv_1", [msg1], created_at=now)
        self.assertEqual(len(tickets1), 1)
        t1 = tickets1[0]
        self.assertFalse(t1.is_duplicate)

        # Customer sends duplicate follow-up on the same order with same contact
        msg2 = "Where is order ORD-7777? It still has not shipped! Contact: sam@test.com, Phone: 555-777-8888."
        tickets2 = self.engine.create_tickets_from_conversation("conv_2", [msg2], created_at=now + timedelta(minutes=15))
        self.assertEqual(len(tickets2), 1)
        t2 = tickets2[0]

        self.assertTrue(t2.is_duplicate)
        self.assertEqual(t2.status, "DUPLICATE")
        self.assertEqual(t2.duplicate_of_ticket_id, t1.ticket_id)

    def test_separate_unrelated_issues_into_distinct_tickets(self):
        now = datetime(2026, 10, 14, 11, 0, 0, tzinfo=timezone.utc)
        # Message bundles two completely distinct issues:
        # 1. Vivobook screen flickering (Hardware)
        # 2. Refund request for wireless mouse order ORD-8888 (Billing/Returns)
        bundle_msg = (
            "My name is Priya. My Vivobook screen is flickering violently and won't turn on. "
            "Also, on a separate issue, I want a refund for the wireless mouse on order ORD-8888. "
            "Contact: priya@test.com, 555-333-4444."
        )
        tickets = self.engine.create_tickets_from_conversation("conv_bundle", [bundle_msg], created_at=now)

        # Must split into two distinct structured tickets!
        self.assertEqual(len(tickets), 2)
        categories = {t.issue_category for t in tickets}
        self.assertIn("hardware", categories)
        self.assertTrue(any(c in {"billing", "returns"} for c in categories))

        # Distinct ticket IDs
        self.assertNotEqual(tickets[0].ticket_id, tickets[1].ticket_id)
        # Cross-linked
        self.assertIn(tickets[1].ticket_id, tickets[0].related_ticket_ids)
        self.assertIn(tickets[0].ticket_id, tickets[1].related_ticket_ids)


class TestMaskedHandoffSummary(unittest.TestCase):
    """Test that generated handoff summaries mask all personal and payment information."""

    def test_handoff_summary_masks_sensitive_data(self):
        engine = TicketWorkflowEngine()
        now = datetime(2026, 10, 14, 11, 0, 0, tzinfo=timezone.utc)
        msg = (
            "My name is Robert Vance. I was charged using credit card 4111-2222-3333-4444 with CVV: 789 "
            "on order ORD-1234. Reach me at robert.vance@example.com or 555-888-9999."
        )
        tickets = engine.create_tickets_from_conversation("conv_handoff", [msg], created_at=now)
        ticket = tickets[0]

        summary = ticket.handoff_summary
        self.assertIn("SUPPORT TICKET HANDOFF BRIEF", summary)
        # Sensitive details must be masked!
        self.assertNotIn("4111-2222-3333", summary)
        self.assertIn("****-****-****-4444", summary)
        self.assertNotIn("789", summary)
        self.assertIn("CVV: ***", summary)
        self.assertNotIn("robert.vance", summary)
        self.assertIn("r***@example.com", summary)
        self.assertNotIn("555-888-9999", summary)
        self.assertIn("***-***-9999", summary)


class TestHttpTicketRoutesIntegration(unittest.TestCase):
    """Integration test suite for HTTP API endpoints."""

    @classmethod
    def setUpClass(cls):
        cls.server = main.ThreadingHTTPServer(("127.0.0.1", 0), main.ChatHandler)
        cls.server_thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.server_thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.server_thread.join(timeout=2)

    def setUp(self):
        self.cookie_jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cookie_jar))

    def post_json(self, path: str, payload: dict):
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=data,
            headers={"Content-Type": "application/json"},
        )
        return self.opener.open(req)

    def get_json(self, path: str):
        req = urllib.request.Request(f"{self.base_url}{path}")
        return self.opener.open(req)

    def test_api_ticket_create_and_get(self):
        payload = {
            "conversation_id": "test_conv_api",
            "messages": [
                "My order ORD-8899 has a broken screen. Email: api_user@test.com, Phone: 555-777-9999."
            ],
            "waiting_seconds": 3600,
            "is_vip": False,
        }
        res = self.post_json("/api/ticket/create", payload)
        self.assertEqual(res.status, 201)
        data = json.loads(res.read().decode("utf-8"))
        self.assertTrue(data.get("ok"))
        self.assertEqual(data.get("count"), 1)
        ticket_id = data["tickets"][0]["ticket_id"]

        # Get ticket
        get_res = self.get_json(f"/api/ticket/get?ticket_id={ticket_id}")
        self.assertEqual(get_res.status, 200)
        t_data = json.loads(get_res.read().decode("utf-8"))
        self.assertEqual(t_data.get("ticket_id"), ticket_id)
        self.assertEqual(t_data.get("order_id"), "ORD-8899")
        self.assertIn("a***@test.com", t_data.get("handoff_summary"))

    def test_api_ticket_list_and_agents(self):
        list_res = self.get_json("/api/ticket/list")
        self.assertEqual(list_res.status, 200)
        data = json.loads(list_res.read().decode("utf-8"))
        self.assertIn("tickets", data)
        self.assertGreaterEqual(data.get("count"), 1)

        agents_res = self.get_json("/api/ticket/agents")
        self.assertEqual(agents_res.status, 200)
        agents_data = json.loads(agents_res.read().decode("utf-8"))
        self.assertGreaterEqual(len(agents_data.get("agents", [])), 5)

    def test_api_ticket_sla_update(self):
        payload = {
            "targets": {"P1_CRITICAL": 3600.0, "P2_HIGH": 7200.0},
            "holidays": ["2026-12-25", "2027-01-01"],
            "start_hour": 8,
            "end_hour": 17,
        }
        res = self.post_json("/api/ticket/sla/update", payload)
        self.assertEqual(res.status, 200)
        data = json.loads(res.read().decode("utf-8"))
        self.assertTrue(data.get("ok"))


if __name__ == "__main__":
    unittest.main()
