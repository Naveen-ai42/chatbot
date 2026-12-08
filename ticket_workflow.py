"""Structured Support Ticket Workflow & Routing Engine.

Converts unresolved conversations into structured support tickets:
1. Entity extraction: Customer, Contact details (email/phone), Order ID, Product, Issue, Evidence.
2. Mandatory information validation & clarification generation.
3. Multi-dimensional priority scoring (Severity, Sentiment, Waiting Time, Customer Impact, SLA rules).
4. Intelligent routing based on Agent Skills, Availability, Workload, and Business Hours.
5. SLA Engine: Excludes configured weekends & holidays, 75% consumption warning, automatic breach escalation.
6. Deduplication, related issue grouping, and separation of unrelated issues.
7. Masked handoff summary for human support agents.
8. Dynamic runtime updates to SLA policies and business calendars.
"""

from __future__ import annotations

import copy
import re
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any

from document_analyser import (
    ExtractedEvidence,
    extract_evidence_from_text,
    mask_sensitive_data,
    normalize_order_id,
    sanitized_logger,
)
from sentiment_analyser import (
    analyze_conversation_sentiment,
    analyze_single_message_sentiment,
    generate_tone_adjusted_response,
    ConversationSentimentAnalysis,
    SentimentResult,
)


# ==============================================================================
# BUSINESS CALENDAR & SLA ENGINE
# ==============================================================================

class BusinessCalendar:
    """Calculates business working hours, strictly excluding weekends and holidays."""

    def __init__(
        self,
        start_hour: int = 9,
        end_hour: int = 18,
        working_days: set[int] | None = None,  # 0=Monday, 1=Tuesday, ..., 4=Friday
        holidays: set[str] | None = None,      # {"YYYY-MM-DD"}
    ):
        self.start_hour = start_hour
        self.end_hour = end_hour
        self.working_days = working_days if working_days is not None else {0, 1, 2, 3, 4}
        self.holidays = set(holidays or [])

    @property
    def daily_business_seconds(self) -> float:
        return max(0.0, float(self.end_hour - self.start_hour) * 3600.0)

    def is_business_day(self, dt: datetime) -> bool:
        if dt.weekday() not in self.working_days:
            return False
        date_str = dt.strftime("%Y-%m-%d")
        if date_str in self.holidays:
            return False
        return True

    def is_business_time(self, dt: datetime) -> bool:
        if not self.is_business_day(dt):
            return False
        hour_fraction = dt.hour + (dt.minute / 60.0) + (dt.second / 3600.0)
        return self.start_hour <= hour_fraction < self.end_hour

    def next_business_start(self, dt: datetime) -> datetime:
        """Find the earliest upcoming moment when business hours commence."""
        cur = dt
        # If today is a business day and we are currently before start_hour:
        if self.is_business_day(cur) and cur.hour < self.start_hour:
            return cur.replace(hour=self.start_hour, minute=0, second=0, microsecond=0)

        # Otherwise step day-by-day to find next working day at start_hour
        cur = (cur + timedelta(days=1)).replace(hour=self.start_hour, minute=0, second=0, microsecond=0)
        while not self.is_business_day(cur):
            cur += timedelta(days=1)
        return cur

    def _day_end(self, dt: datetime) -> datetime:
        """Compute end-of-business timestamp for dt's calendar day, safely supporting end_hour == 24."""
        if self.end_hour >= 24:
            return (dt + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        return dt.replace(hour=self.end_hour, minute=0, second=0, microsecond=0)

    def add_business_seconds(self, start_dt: datetime, seconds: float) -> datetime:
        """Project forward by adding business seconds strictly within business working hours."""
        if seconds <= 0:
            return start_dt

        cur = start_dt
        if not self.is_business_time(cur):
            cur = self.next_business_start(cur)

        remaining_seconds = seconds
        while remaining_seconds > 0:
            day_end = self._day_end(cur)
            seconds_left_in_day = (day_end - cur).total_seconds()

            if remaining_seconds <= seconds_left_in_day:
                return cur + timedelta(seconds=remaining_seconds)
            else:
                remaining_seconds -= seconds_left_in_day
                cur = self.next_business_start(cur)

        return cur

    def business_seconds_between(self, start_dt: datetime, end_dt: datetime) -> float:
        """Calculate elapsed business seconds between two timestamps."""
        if end_dt <= start_dt:
            return 0.0

        total_seconds = 0.0
        cur = start_dt

        # Advance to start of next day while summing
        while cur.date() < end_dt.date():
            if self.is_business_day(cur):
                day_start = cur.replace(hour=self.start_hour, minute=0, second=0, microsecond=0)
                day_end = self._day_end(cur)
                effective_start = max(cur, day_start)
                if effective_start < day_end:
                    total_seconds += (day_end - effective_start).total_seconds()

            # Advance to start of next calendar day
            cur = (cur + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)

        # Final day overlap
        if self.is_business_day(cur):
            day_start = cur.replace(hour=self.start_hour, minute=0, second=0, microsecond=0)
            day_end = self._day_end(cur)
            effective_start = max(cur, day_start)
            effective_end = min(end_dt, day_end)
            if effective_start < effective_end:
                total_seconds += (effective_end - effective_start).total_seconds()

        return total_seconds


@dataclass
class SLAPolicy:
    """Configurable SLA duration thresholds and ratios per priority level."""
    targets_seconds: dict[str, float] = field(default_factory=lambda: {
        "P1_CRITICAL": 2 * 3600.0,   # 2 business hours
        "P2_HIGH": 4 * 3600.0,       # 4 business hours
        "P3_MEDIUM": 8 * 3600.0,     # 8 business hours
        "P4_LOW": 24 * 3600.0,       # 24 business hours
    })
    warning_ratio: float = 0.75  # 75% warning trigger
    breach_ratio: float = 1.0    # 100% breach trigger

    def update_targets(self, new_targets: dict[str, float]) -> None:
        """Allow runtime changes to SLA target durations."""
        self.targets_seconds.update(new_targets)

    def get_target_seconds(self, priority: str) -> float:
        return self.targets_seconds.get(priority, self.targets_seconds.get("P3_MEDIUM", 28800.0))


# ==============================================================================
# SUPPORT AGENT & ROSTER MODEL
# ==============================================================================

@dataclass
class SupportAgent:
    agent_id: str
    name: str
    skills: list[str]  # e.g. ["billing", "returns"], ["hardware", "tech_support"], ["general"]
    status: str = "available"  # available | busy | offline | on_break
    max_workload: int = 5
    current_workload: int = 0


DEFAULT_AGENTS: list[SupportAgent] = [
    SupportAgent("agent_bill_1", "Priya Sharma", ["billing", "returns", "refunds"], "available", 5, 1),
    SupportAgent("agent_tech_1", "David Chen", ["technical", "hardware", "screen"], "available", 5, 2),
    SupportAgent("agent_tech_2", "Aisha Khan", ["technical", "software", "error_code"], "available", 5, 0),
    SupportAgent("agent_ship_1", "Marcus Rossi", ["shipping", "delivery", "logistics"], "available", 5, 3),
    SupportAgent("agent_vip_1", "Elena Rostova", ["vip_support", "billing", "technical"], "available", 3, 0),
]


# ==============================================================================
# SUPPORT TICKET DATA MODEL
# ==============================================================================

@dataclass
class SupportTicket:
    ticket_id: str
    conversation_id: str
    customer_name: str | None = None
    customer_email: str | None = None
    customer_phone: str | None = None
    order_id: str | None = None
    product: str | None = None
    issue_category: str = "general"
    issue_summary: str = ""
    evidence: list[dict[str, Any]] = field(default_factory=list)

    # Mandatory field validation & clarification
    missing_mandatory_fields: list[str] = field(default_factory=list)
    clarification_prompt: str | None = None

    # Priority scoring
    priority: str = "P3_MEDIUM"
    priority_score: float = 0.0
    priority_breakdown: dict[str, Any] = field(default_factory=dict)

    # Routing
    assigned_agent_id: str | None = None
    assigned_agent_name: str | None = None
    assigned_team: str = "General Support"
    routing_reason: str = ""
    status: str = "OPEN"  # OPEN | PENDING_CUSTOMER_INFO | ROUTED | AFTER_HOURS_HOLD | ON_CALL_QUEUE | TEAM_UNAVAILABLE | BREACHED | ESCALATED | RESOLVED | DUPLICATE

    # SLA tracking & Escalation
    created_at: str = ""  # ISO format
    sla_target_seconds: float = 28800.0
    sla_deadline: str = ""  # ISO format
    sla_consumed_ratio: float = 0.0
    sla_warning: bool = False
    sla_breached: bool = False
    escalated: bool = False
    escalation_reason: str | None = None
    activated_condition: str | None = None
    conversation_summary: str = ""

    # Multilingual Sentiment Tracking
    sentiment_label: str = "neutral"
    sentiment_confidence: float = 0.0
    sentiment_breakdown: dict[str, float] = field(default_factory=dict)
    is_sarcastic: bool = False
    is_urgent: bool = False
    is_high_risk: bool = False
    high_risk_type: str | None = None

    # Deduplication & relationships
    related_ticket_ids: list[str] = field(default_factory=list)
    is_duplicate: bool = False
    duplicate_of_ticket_id: str | None = None
    parent_ticket_id: str | None = None

    # Handoff
    handoff_summary: str = ""


# ==============================================================================
# ENTITY EXTRACTION & MANDATORY VALIDATION
# ==============================================================================

RE_NAME_CLAIM = re.compile(
    r"(?:my name is|i am|name\s*[:=]|customer\s*[:=]|this is)\s+([A-Za-z]+(?:\s+[A-Za-z]+){1,3})\b",
    re.IGNORECASE,
)
RE_CUSTOMER_ID = re.compile(r"\b(?:CUST|USER|ACCOUNT)[-#:\s]*([A-Z0-9]{4,12})\b", re.IGNORECASE)

CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "billing": [
        "refund", "charged", "billing", "invoice", "payment", "overcharged", "card",
        "cvv", "money", "deducted", "receipt", "unauthorized charge", "cost", "price",
    ],
    "hardware": [
        "screen", "flicker", "battery", "display", "overheat", "fan", "keyboard",
        "hinge", "charger", "port", "power", "smoke", "won't turn on", "damaged", "hardware",
    ],
    "technical": [
        "error", "bug", "crash", "install", "update", "os", "windows", "firmware",
        "driver", "blue screen", "login", "password", "timeout", "err-", "404", "500",
    ],
    "delivery": [
        "shipping", "delivery", "courier", "package", "tracking", "delayed", "not arrived",
        "dispatch", "where is my order", "transit",
    ],
    "returns": [
        "return", "replace", "exchange", "send back", "rma", "defective on arrival",
    ],
}


def extract_contact_details(text: str) -> tuple[str | None, str | None]:
    """Extract email and phone number from conversation text."""
    from document_analyser import RE_EMAIL, RE_PHONE

    email = None
    phone = None

    m_email = RE_EMAIL.search(text)
    if m_email:
        email = m_email.group(0).strip()

    m_phone = RE_PHONE.search(text)
    if m_phone:
        raw_digits = re.sub(r"\D", "", m_phone.group(0))
        if len(raw_digits) >= 10:
            phone = m_phone.group(0).strip()

    return email, phone


def extract_customer_identity(text: str) -> str | None:
    """Extract customer name or ID from conversation text."""
    m_name = RE_NAME_CLAIM.search(text)
    if m_name:
        return m_name.group(1).strip()
    m_id = RE_CUSTOMER_ID.search(text)
    if m_id:
        return m_id.group(0).upper().replace(" ", "").replace(":", "-")
    return None


def detect_issue_category(text: str) -> str:
    """Classify the issue domain based on keyword presence."""
    lowered = text.lower()
    scores = {cat: 0 for cat in CATEGORY_KEYWORDS}
    for cat, kw_list in CATEGORY_KEYWORDS.items():
        for kw in kw_list:
            if kw in lowered:
                scores[cat] += 1
    best_cat = max(scores, key=scores.get)
    return best_cat if scores[best_cat] > 0 else "general"


def validate_mandatory_information(
    customer_name: str | None,
    customer_email: str | None,
    customer_phone: str | None,
    order_id: str | None,
    product: str | None,
    issue_summary: str,
    issue_category: str,
) -> tuple[list[str], str | None]:
    """Check required mandatory fields and formulate a targeted clarification prompt if missing."""
    missing: list[str] = []

    # 1. Contact detail is mandatory (must have at least email or phone)
    if not customer_email and not customer_phone:
        missing.append("contact_details")

    # 2. Issue description is mandatory
    if not issue_summary or len(issue_summary.strip()) < 5:
        missing.append("issue_description")

    # 3. For billing, returns, delivery, and hardware: Order ID or Product name is mandatory
    if issue_category in {"billing", "returns", "delivery", "hardware"}:
        if not order_id and not product:
            missing.append("order_or_product")

    if not missing:
        return [], None

    # Formulate friendly clarification prompt
    prompts = []
    if "contact_details" in missing:
        prompts.append("your contact email address or phone number")
    if "issue_description" in missing:
        prompts.append("a short description of the issue you are experiencing")
    if "order_or_product" in missing:
        prompts.append("your Order ID or the specific product model")

    joined = ", and ".join(prompts) if len(prompts) > 1 else prompts[0]
    clarification = (
        f"Thank you for contacting support! To route your request to the right specialist, "
        f"could you please provide {joined}?"
    )
    return missing, clarification


# ==============================================================================
# PRIORITY SCORING ENGINE (5 DIMENSIONS)
# ==============================================================================

CRITICAL_SEVERITY_KEYWORDS = [
    "system down", "security breach", "unauthorized charge", "fraud",
    "smoke", "fire", "exploded", "data loss", "hacked", "stolen", "danger"
]
HIGH_SEVERITY_KEYWORDS = [
    "defective", "broken screen", "cannot login", "locked out", "chargeback",
    "missing package", "overheating", "blue screen", "payment failure"
]
MEDIUM_SEVERITY_KEYWORDS = [
    "wrong item", "delivery delay", "refund request", "invoice mismatch",
    "error code", "glitch", "bug", "damaged box"
]

FRUSTRATION_KEYWORDS = [
    "furious", "unacceptable", "worst", "immediately", "lawyer", "sue",
    "demand", "scam", "dispute", "angry", "horrible", "terrible", "fraud"
]
NEGATIVE_KEYWORDS = [
    "disappointed", "frustrated", "unhappy", "poor", "bad", "slow",
    "not working", "waiting forever", "complaint"
]


def calculate_priority(
    issue_text: str,
    waiting_seconds: float = 0.0,
    is_vip: bool = False,
    is_multi_user_impact: bool = False,
    order_amount: float | None = None,
) -> tuple[str, float, dict[str, Any]]:
    """Calculate priority score (0-100) and tier (P1-P4) using 5 distinct dimensions."""
    lowered = issue_text.lower()
    sent_res = analyze_single_message_sentiment(issue_text)

    # 1. Severity Dimension (0 to 35 points)
    if sent_res.is_high_risk or any(k in lowered for k in CRITICAL_SEVERITY_KEYWORDS):
        sev_score = 35.0
        sev_level = "Critical"
    elif any(k in lowered for k in HIGH_SEVERITY_KEYWORDS):
        sev_score = 25.0
        sev_level = "High"
    elif any(k in lowered for k in MEDIUM_SEVERITY_KEYWORDS):
        sev_score = 15.0
        sev_level = "Medium"
    else:
        sev_score = 5.0
        sev_level = "Low"

    # 2. Sentiment Dimension (0 to 20 points)
    if sent_res.is_sarcastic:
        sent_score = 20.0
        sent_level = "Sarcastic"
    elif sent_res.is_frustrated or any(k in lowered for k in FRUSTRATION_KEYWORDS):
        sent_score = 20.0
        sent_level = "Frustrated"
    elif sent_res.is_high_risk:
        sent_score = 20.0
        sent_level = "High-Risk"
    elif sent_res.is_urgent:
        sent_score = 15.0
        sent_level = "Urgent"
    elif sent_res.is_negative or any(k in lowered for k in NEGATIVE_KEYWORDS):
        sent_score = 12.0
        sent_level = "Negative"
    elif sent_res.primary_sentiment == "positive":
        sent_score = 3.0
        sent_level = "Positive"
    else:
        sent_score = 5.0
        sent_level = "Neutral"

    # 3. Waiting Time Dimension (0 to 15 points)
    if waiting_seconds >= 86400:  # > 24 hours
        wait_score = 15.0
    elif waiting_seconds >= 21600:  # > 6 hours
        wait_score = 10.0
    elif waiting_seconds >= 7200:  # > 2 hours
        wait_score = 6.0
    else:
        wait_score = 2.0

    # 4. Customer Impact Dimension (0 to 15 points)
    if is_multi_user_impact or (order_amount and order_amount >= 50000):
        impact_score = 15.0
        impact_level = "Enterprise / High Value"
    elif is_vip or (order_amount and order_amount >= 15000):
        impact_score = 10.0
        impact_level = "VIP / Medium Value"
    else:
        impact_score = 5.0
        impact_level = "Standard Single User"

    # 5. SLA Rules Dimension (0 to 15 points)
    sla_score = 15.0 if is_vip else 5.0

    total_score = round(sev_score + sent_score + wait_score + impact_score + sla_score, 1)

    if total_score >= 75.0:
        priority = "P1_CRITICAL"
    elif total_score >= 55.0:
        priority = "P2_HIGH"
    elif total_score >= 35.0:
        priority = "P3_MEDIUM"
    else:
        priority = "P4_LOW"

    breakdown = {
        "severity": {"level": sev_level, "score": sev_score},
        "sentiment": {"level": sent_level, "score": sent_score},
        "waiting_time": {"seconds": waiting_seconds, "score": wait_score},
        "customer_impact": {"level": impact_level, "score": impact_score},
        "sla_rules": {"score": sla_score},
        "total_score": total_score,
    }

    return priority, total_score, breakdown


# ==============================================================================
# SEPARATION OF UNRELATED ISSUES
# ==============================================================================

RE_UNRELATED_SPLITTERS = re.compile(
    r"\b(?:also|and also|separate issue|on another note|unrelated issue|additionally|plus|apart from that)\b",
    re.IGNORECASE,
)


def split_unrelated_issues(text: str) -> list[str]:
    """Detect if a conversation bundles multiple distinct domain issues and separate them."""
    chunks = RE_UNRELATED_SPLITTERS.split(text)
    if len(chunks) <= 1:
        return [text.strip()]

    # Verify if chunks represent different issue domains
    valid_chunks = []
    seen_cats = set()
    for chunk in chunks:
        clean = chunk.strip(" ,.-;\n")
        if len(clean) >= 12:
            cat = detect_issue_category(clean)
            valid_chunks.append(clean)
            seen_cats.add(cat)

    # Only split if there are at least two distinct domain categories or order references
    if len(seen_cats) >= 2 or len(re.findall(r"\bORD[-_][A-Z0-9]+", text, re.IGNORECASE)) >= 2:
        return valid_chunks
    return [text.strip()]


# ==============================================================================
# TICKET WORKFLOW ENGINE
# ==============================================================================

class TicketWorkflowEngine:
    """Manages ticket lifecycle: extraction, routing, SLA tracking, and handoffs."""

    def __init__(
        self,
        calendar: BusinessCalendar | None = None,
        sla_policy: SLAPolicy | None = None,
        agents: list[SupportAgent] | None = None,
    ):
        self.calendar = calendar or BusinessCalendar()
        self.sla_policy = sla_policy or SLAPolicy()
        self.agents: list[SupportAgent] = [copy.deepcopy(a) for a in (agents or DEFAULT_AGENTS)]
        self.tickets: dict[str, SupportTicket] = {}

    def get_agent(self, agent_id: str) -> SupportAgent | None:
        return next((a for a in self.agents if a.agent_id == agent_id), None)

    def route_ticket(self, ticket: SupportTicket, current_time: datetime | None = None) -> None:
        """Route ticket according to agent skills, availability, workload, and business hours."""
        if current_time is None:
            current_time = datetime.now(timezone.utc)

        # 1. Business Hours Evaluation
        if not self.calendar.is_business_time(current_time):
            # Urgent complaints received outside business hours must enter an on-call queue
            if (
                ticket.is_urgent
                or ticket.is_high_risk
                or ticket.priority == "P1_CRITICAL"
                or ticket.sentiment_label == "urgent"
            ):
                ticket.status = "ON_CALL_QUEUE"
                ticket.assigned_team = "On-Call Emergency Queue"
                ticket.routing_reason = (
                    f"Urgent complaint received outside business hours. "
                    f"Routed to {ticket.assigned_team} for immediate on-call response."
                )
            else:
                ticket.status = "AFTER_HOURS_HOLD"
                next_start = self.calendar.next_business_start(current_time)
                ticket.assigned_team = f"{ticket.issue_category.capitalize()} Queue"
                ticket.routing_reason = (
                    f"Received outside business hours. Placed on hold until next business start at "
                    f"{next_start.strftime('%Y-%m-%d %H:%M:%S')}."
                )
            return

        # 2. Match qualified agents by skill
        req_skill = ticket.issue_category.lower()
        qualified_agents = [
            a for a in self.agents
            if any(s in req_skill or req_skill in s for s in a.skills) or "general" in a.skills
        ]

        # 3. Filter by availability and capacity
        available_agents = [
            a for a in qualified_agents
            if a.status == "available" and a.current_workload < a.max_workload
        ]

        if not available_agents:
            if ticket.escalated:
                ticket.status = "ESCALATED"
                ticket.assigned_team = "Tier-2 Supervisor Queue"
                ticket.routing_reason = (
                    f"Ticket escalated ({ticket.activated_condition}). "
                    "Placed in prioritized Tier-2 backlog."
                )
            else:
                ticket.status = "TEAM_UNAVAILABLE"
                ticket.assigned_team = f"{ticket.issue_category.capitalize()} Queue"
                ticket.routing_reason = (
                    f"Specialist team '{ticket.assigned_team}' is currently unavailable or at maximum workload. "
                    "Ticket placed in prioritized backlog."
                )
            return

        # 4. Load Balancing: Select agent with lowest workload
        best_agent = min(available_agents, key=lambda a: (a.current_workload, a.agent_id))
        best_agent.current_workload += 1

        ticket.assigned_agent_id = best_agent.agent_id
        ticket.assigned_agent_name = best_agent.name
        ticket.assigned_team = f"{ticket.issue_category.capitalize()} Support"
        ticket.status = "ROUTED"
        ticket.routing_reason = (
            f"Assigned to {best_agent.name} (Load: {best_agent.current_workload}/{best_agent.max_workload}, "
            f"Skills: {', '.join(best_agent.skills)})."
        )

    def check_duplicate_or_related(self, ticket: SupportTicket) -> tuple[bool, str | None, list[str]]:
        """Identify duplicate requests and group related issues."""
        is_dup = False
        dup_parent_id = None
        related_ids = []

        norm_incoming_ord = normalize_order_id(ticket.order_id or "")

        for existing_id, ex in self.tickets.items():
            if existing_id == ticket.ticket_id:
                continue

            # Check same customer contact
            same_contact = (
                (ticket.customer_email and ticket.customer_email.lower() == (ex.customer_email or "").lower()) or
                (ticket.customer_phone and ticket.customer_phone == ex.customer_phone)
            )

            if not same_contact:
                continue

            # Check matching order or category
            norm_ex_ord = normalize_order_id(ex.order_id or "")
            same_order = bool(norm_incoming_ord and norm_ex_ord and norm_incoming_ord == norm_ex_ord)
            same_category = (ticket.issue_category == ex.issue_category)

            # High semantic similarity in issue description
            same_issue = (
                ticket.issue_summary.strip().lower() in ex.issue_summary.strip().lower() or
                ex.issue_summary.strip().lower() in ticket.issue_summary.strip().lower()
            )

            if same_order and (same_category or same_issue):
                # Detected duplicate
                is_dup = True
                dup_parent_id = existing_id
                related_ids.append(existing_id)
            elif same_contact and (same_order or ticket.product == ex.product):
                # Related issue under same customer / order
                related_ids.append(existing_id)

        return is_dup, dup_parent_id, related_ids

    def generate_masked_handoff_summary(self, ticket: SupportTicket) -> str:
        """Create structured handoff brief with all PII and payment data masked."""
        if ticket.customer_name:
            name_parts = ticket.customer_name.split()
            cust_display = " ".join(f"{p[0]}***" if len(p) > 1 else p for p in name_parts)
        else:
            cust_display = "Valued Customer"

        email_display = ticket.customer_email or "Not Provided"
        phone_display = ticket.customer_phone or "Not Provided"

        evidence_str = "None"
        if ticket.evidence:
            ev_items = []
            for item in ticket.evidence:
                if isinstance(item, dict):
                    for k, v in item.items():
                        if v:
                            ev_items.append(f"{k}: {v}")
                elif item:
                    ev_items.append(str(item))
            if ev_items:
                evidence_str = "; ".join(ev_items)

        summary_raw = f"""=== SUPPORT TICKET HANDOFF BRIEF ===
Ticket ID:        {ticket.ticket_id}
Priority:         {ticket.priority} (Score: {ticket.priority_score})
Status:           {ticket.status}
Assigned Agent:   {ticket.assigned_agent_name or 'Unassigned'} ({ticket.assigned_team})
Customer Info:    {cust_display} | Email: {email_display} | Phone: {phone_display}
Order / Product:  {ticket.order_id or 'N/A'} / {ticket.product or 'N/A'}
Issue Domain:     {ticket.issue_category.capitalize()}
Summary:          {ticket.issue_summary}
Sentiment:        {ticket.sentiment_label.upper()} (Confidence: {ticket.sentiment_confidence:.0%})
Escalated:        {ticket.escalated} (Condition: {ticket.activated_condition or 'None'}, Reason: {ticket.escalation_reason or 'None'})
Sentiment Notes:  {ticket.conversation_summary}
Evidence Data:    {evidence_str}
SLA Target:       {ticket.sla_target_seconds / 3600.0:.1f} business hours (Deadline: {ticket.sla_deadline})
SLA Consumption:  {ticket.sla_consumed_ratio * 100:.1f}% (Warning: {ticket.sla_warning}, Breached: {ticket.sla_breached})
Routing Detail:   {ticket.routing_reason}
===================================="""

        if ticket.customer_name and len(ticket.customer_name) >= 3:
            summary_raw = re.sub(re.escape(ticket.customer_name), cust_display, summary_raw, flags=re.IGNORECASE)

        # Ensure guaranteed masking of all sensitive personal and card data
        masked = mask_sensitive_data(summary_raw)
        return masked

    def create_tickets_from_conversation(
        self,
        conversation_id: str,
        messages: list[str],
        attached_evidence: list[dict[str, Any]] | None = None,
        created_at: datetime | None = None,
        waiting_seconds: float = 0.0,
        is_vip: bool = False,
        order_amount: float | None = None,
    ) -> list[SupportTicket]:
        """Core workflow: Converts conversation messages into structured support tickets."""
        if created_at is None:
            created_at = datetime.now(timezone.utc)

        full_text = "\n".join(messages)

        # 1. Extract customer identity and contact info
        customer_name = extract_customer_identity(full_text)
        email, phone = extract_contact_details(full_text)

        # 2. Extract Document / Text Evidence
        ev = extract_evidence_from_text(full_text)
        order_id = ev.order_id
        product = ev.products[0] if ev.products else None

        combined_evidence = list(attached_evidence or [])
        if ev.error_codes:
            combined_evidence.append({"error_codes": ev.error_codes})
        if ev.raw_amount_string:
            combined_evidence.append({"amount": ev.raw_amount_string})
        if ev.date:
            combined_evidence.append({"date": ev.date})

        # 3. Detect and separate unrelated issues into distinct tickets
        distinct_issues = split_unrelated_issues(full_text)
        created_tickets: list[SupportTicket] = []

        for idx, issue_text in enumerate(distinct_issues):
            ticket_id = f"TICK-{uuid.uuid4().hex[:8].upper()}"
            category = detect_issue_category(issue_text)

            # Issue summary
            first_line = issue_text.strip().split("\n")[0]
            summary = mask_sensitive_data(first_line)[:140]

            # 4. Mandatory information validation
            missing_fields, clarification = validate_mandatory_information(
                customer_name, email, phone, order_id, product, summary, category
            )

            # 5. Priority calculation
            priority, p_score, p_breakdown = calculate_priority(
                issue_text=issue_text,
                waiting_seconds=waiting_seconds,
                is_vip=is_vip,
                is_multi_user_impact=len(distinct_issues) > 1,
                order_amount=order_amount or ev.amount,
            )

            # 6. SLA Target calculation with Business Calendar
            sla_target = self.sla_policy.get_target_seconds(priority)
            deadline = self.calendar.add_business_seconds(created_at, sla_target)

            # Multilingual sentiment and conversation history analysis
            if len(distinct_issues) == 1 and len(messages) > 1:
                current_msg_for_sent = messages[-1]
                prior_history = messages[:-1]
            else:
                current_msg_for_sent = issue_text
                prior_history = []
            sentiment_analysis = analyze_conversation_sentiment(
                current_message=current_msg_for_sent,
                history=prior_history,
                waiting_seconds=waiting_seconds,
                created_at=created_at,
                simulated_current_time=created_at,
            )
            curr_sent = sentiment_analysis.current_sentiment

            ticket = SupportTicket(
                ticket_id=ticket_id,
                conversation_id=conversation_id,
                customer_name=customer_name,
                customer_email=email,
                customer_phone=phone,
                order_id=order_id,
                product=product,
                issue_category=category,
                issue_summary=summary,
                evidence=combined_evidence,
                missing_mandatory_fields=missing_fields,
                clarification_prompt=clarification,
                priority=priority,
                priority_score=p_score,
                priority_breakdown=p_breakdown,
                created_at=created_at.isoformat(),
                sla_target_seconds=sla_target,
                sla_deadline=deadline.isoformat(),
                status="PENDING_CUSTOMER_INFO" if missing_fields else "OPEN",
                sentiment_label=curr_sent.primary_sentiment,
                sentiment_confidence=curr_sent.confidence,
                sentiment_breakdown=curr_sent.sentiment_scores,
                is_sarcastic=curr_sent.is_sarcastic,
                is_urgent=curr_sent.is_urgent,
                is_high_risk=curr_sent.is_high_risk,
                high_risk_type=curr_sent.high_risk_type,
                conversation_summary=sentiment_analysis.conversation_summary,
            )

            # Escalation Evaluation
            if sentiment_analysis.escalation_needed:
                ticket.escalated = True
                ticket.escalation_reason = sentiment_analysis.escalation_reason
                ticket.activated_condition = sentiment_analysis.activated_condition

            # 7. Deduplication & grouping
            is_dup, dup_parent, related = self.check_duplicate_or_related(ticket)
            ticket.is_duplicate = is_dup
            ticket.duplicate_of_ticket_id = dup_parent
            ticket.related_ticket_ids = related

            if is_dup:
                ticket.status = "DUPLICATE"
                ticket.routing_reason = f"Duplicate of active ticket {dup_parent}. Merged into thread."
            elif not missing_fields:
                # 8. Route ticket to qualified agent
                self.route_ticket(ticket, current_time=created_at)

            # 9. Generate masked handoff summary
            ticket.handoff_summary = self.generate_masked_handoff_summary(ticket)

            # Save in memory
            self.tickets[ticket_id] = ticket
            created_tickets.append(ticket)

        # Cross-link split tickets
        if len(created_tickets) > 1:
            all_ids = [t.ticket_id for t in created_tickets]
            for t in created_tickets:
                t.related_ticket_ids = [other for other in all_ids if other != t.ticket_id]

        return created_tickets

    def update_sla_status(
        self, ticket_id: str, current_time: datetime | None = None
    ) -> SupportTicket | None:
        """Recalculate SLA consumed time, 75% warning, and breach / timeout escalation."""
        ticket = self.tickets.get(ticket_id)
        if not ticket or ticket.status in {"RESOLVED", "CLOSED", "DUPLICATE"}:
            return ticket

        if current_time is None:
            current_time = datetime.now(timezone.utc)

        created_dt = datetime.fromisoformat(ticket.created_at)
        elapsed_biz = self.calendar.business_seconds_between(created_dt, current_time)
        elapsed_wall = (current_time - created_dt).total_seconds()

        # Consumption ratio
        consumed_ratio = round(elapsed_biz / max(1.0, ticket.sla_target_seconds), 4)
        ticket.sla_consumed_ratio = consumed_ratio

        # 75% Warning
        if consumed_ratio >= self.sla_policy.warning_ratio and not ticket.sla_breached:
            ticket.sla_warning = True

        # Rule C: Negative Conversation Unresolved for > 15 Minutes (> 900 seconds)
        if elapsed_wall >= 900.0 and (
            ticket.sentiment_label in {"negative", "frustrated", "sarcastic"}
            or ticket.is_high_risk
            or "negative" in ticket.conversation_summary.lower()
        ):
            if not ticket.escalated or ticket.activated_condition != "NEGATIVE_UNRESOLVED_OVER_15_MIN":
                ticket.escalated = True
                ticket.activated_condition = "NEGATIVE_UNRESOLVED_OVER_15_MIN"
                ticket.escalation_reason = (
                    f"Negative Conversation Timeout: Customer complaint has remained unresolved for "
                    f"{round(elapsed_wall / 60.0, 1)} minutes (> 15 minutes threshold). Automatically escalated."
                )
                if ticket.status not in {"RESOLVED", "CLOSED", "DUPLICATE", "ON_CALL_QUEUE"}:
                    ticket.status = "ESCALATED"
                if "NEGATIVE_UNRESOLVED_OVER_15_MIN" not in ticket.conversation_summary:
                    ticket.conversation_summary += (
                        f" | ESCALATION ACTIVATED: [NEGATIVE_UNRESOLVED_OVER_15_MIN] - {ticket.escalation_reason}"
                    )

        # Automatic Breach Escalation at >= 100%
        if consumed_ratio >= self.sla_policy.breach_ratio:
            ticket.sla_breached = True
            ticket.status = "BREACHED"
            ticket.escalated = True
            ticket.activated_condition = "SLA_BREACH_100_PERCENT"
            ticket.escalation_reason = (
                f"SLA breached: {consumed_ratio * 100:.1f}% of allowed business time consumed. "
                "Automatically escalated to Tier-2 supervisor."
            )
            if "SLA_BREACH" not in ticket.conversation_summary:
                ticket.conversation_summary += (
                    f" | ESCALATION ACTIVATED: [SLA_BREACH_100_PERCENT] - {ticket.escalation_reason}"
                )

            # Elevate priority level upon breach
            if ticket.priority == "P4_LOW":
                ticket.priority = "P3_MEDIUM"
            elif ticket.priority == "P3_MEDIUM":
                ticket.priority = "P2_HIGH"
            elif ticket.priority == "P2_HIGH":
                ticket.priority = "P1_CRITICAL"

            sanitized_logger.warning(
                f"SLA Breach for ticket {ticket.ticket_id} (Consumed: {consumed_ratio*100}%). Priority elevated to {ticket.priority}."
            )

        ticket.handoff_summary = self.generate_masked_handoff_summary(ticket)
        return ticket

    def escalate_ticket(
        self, ticket_id: str, reason: str, activated_condition: str | None = None
    ) -> SupportTicket | None:
        """Explicitly escalate a ticket and record reason, condition, and summary."""
        ticket = self.tickets.get(ticket_id)
        if not ticket:
            return None
        ticket.escalated = True
        ticket.status = "ESCALATED"
        ticket.escalation_reason = reason
        ticket.activated_condition = activated_condition or "MANUAL_ESCALATION"
        entry = f" | ESCALATION ACTIVATED: [{ticket.activated_condition}] - {reason}"
        if entry not in ticket.conversation_summary:
            ticket.conversation_summary = (ticket.conversation_summary + entry).strip(" |")
        ticket.handoff_summary = self.generate_masked_handoff_summary(ticket)
        return ticket

    def recalculate_all_slas_runtime_change(
        self, current_time: datetime | None = None
    ) -> list[SupportTicket]:
        """Dynamically recompute deadlines and SLA statuses when calendar or policy conditions change at runtime."""
        if current_time is None:
            current_time = datetime.now(timezone.utc)

        updated: list[SupportTicket] = []
        for ticket in self.tickets.values():
            if ticket.status in {"RESOLVED", "CLOSED", "DUPLICATE"}:
                continue

            created_dt = datetime.fromisoformat(ticket.created_at)
            # Recompute target and deadline with current policy & calendar
            ticket.sla_target_seconds = self.sla_policy.get_target_seconds(ticket.priority)
            ticket.sla_deadline = self.calendar.add_business_seconds(
                created_dt, ticket.sla_target_seconds
            ).isoformat()

            self.update_sla_status(ticket.ticket_id, current_time)
            updated.append(ticket)

        return updated


# Global Workflow Engine instance
WORKFLOW = TicketWorkflowEngine()
