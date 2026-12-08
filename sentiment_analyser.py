"""Multilingual Sentiment Analysis and Escalation Engine.

Supports detection of:
- positive, neutral, negative, frustrated, urgent, and sarcastic sentiments.
- Multilingual keywords and grammar patterns (English, Spanish, French, German, Hindi/Hinglish).
- Sarcasm detection combining surface praise with negative outcomes or markers.
- Calm and frustrated high-risk issue detection (account compromise, duplicate payment, legal threats).
- History-based escalation (repeated negative messages, sentiment trajectory).
- Duration-based automatic escalation (> 15 minutes unresolved negative conversations).
- Adaptive tone generation without changing underlying business policies.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


# ==============================================================================
# DATA MODELS
# ==============================================================================

@dataclass
class SentimentResult:
    primary_sentiment: str  # positive | neutral | negative | frustrated | urgent | sarcastic
    confidence: float  # 0.0 to 1.0
    sentiment_scores: dict[str, float]  # all class confidences
    detected_language: str
    is_sarcastic: bool = False
    is_urgent: bool = False
    is_frustrated: bool = False
    is_negative: bool = False
    is_high_risk: bool = False
    high_risk_type: str | None = None  # account_compromise | duplicate_payment | legal_threat
    sarcasm_indicators: list[str] = field(default_factory=list)
    high_risk_indicators: list[str] = field(default_factory=list)


@dataclass
class ConversationSentimentAnalysis:
    current_sentiment: SentimentResult
    history_sentiments: list[SentimentResult]
    repeated_negative_count: int
    consecutive_negative_count: int
    sentiment_trend: str  # improving | declining | consistently_negative | neutral | positive
    escalation_needed: bool
    escalation_reason: str | None
    activated_condition: str | None  # HIGH_RISK_* | REPEATED_NEGATIVE_MESSAGES | NEGATIVE_UNRESOLVED_OVER_15_MIN
    conversation_summary: str
    recommended_tone: str  # empathetic_deescalation | urgent_direct | sarcasm_respectful_apology | professional_neutral | warm_appreciative
    unresolved_minutes: float = 0.0


# ==============================================================================
# MULTILINGUAL LEXICONS & PATTERNS
# ==============================================================================

POSITIVE_TERMS: dict[str, list[str]] = {
    "en": [
        "thank", "thanks", "great", "awesome", "excellent", "good", "perfect",
        "helpful", "appreciate", "love", "wonderful", "amazing", "happy", "satisfied",
        "brilliant", "fantastic", "pleasure", "glad", "superb", "kudos",
    ],
    "es": [
        "gracias", "excelente", "bueno", "perfecto", "agradezco", "feliz", "genial",
        "maravilloso", "contento", "estupendo", "amable", "satisfactorio",
    ],
    "fr": [
        "merci", "super", "excellent", "parfait", "bien", "magnifique", "content",
        "formidable", "apprécie", "chouette", "satisfait",
    ],
    "de": [
        "danke", "toll", "ausgezeichnet", "gut", "perfekt", "wunderbar", "zufrieden",
        "klasse", "großartig", "hilfreich", "freue",
    ],
    "hi": [
        "dhanyawad", "shukriya", "bahut accha", "badiya", "sahi hai", "shandar",
        "khush", "accha laga", "badhiya", "sukoon",
    ],
}

NEGATIVE_TERMS: dict[str, list[str]] = {
    "en": [
        "broken", "defective", "bad", "terrible", "poor", "awful", "horrible",
        "doesn't work", "does not work", "not working", "failed", "failure", "crash", "buggy", "issue",
        "problem", "disappointed", "worst", "unacceptable", "useless", "rubbish",
        "complaint", "damaged", "wrong", "missing", "glitch", "ruined", "still broken",
        "nothing has changed",
    ],
    "es": [
        "malo", "terrible", "horrible", "no funciona", "defecto", "falla", "falló",
        "decepcionado", "peor", "inútil", "queja", "dañado", "roto", "pésimo",
    ],
    "fr": [
        "mauvais", "terrible", "horrible", "ne marche pas", "panne", "déçu", "pire",
        "inutile", "problème", "cassé", "endommagé", "plainte",
    ],
    "de": [
        "schlecht", "furchtbar", "schrecklich", "funktioniert nicht", "kaputt",
        "enttäuscht", "fehler", "problem", "beschädigt", "mangelhaft",
    ],
    "hi": [
        "kharab", "bekar", "bakwas", "kaam nahi kar raha", "ganda", "shikayat",
        "problem hai", "gadbad", "toota", "galat", "pareshani",
    ],
}

FRUSTRATION_TERMS: dict[str, list[str]] = {
    "en": [
        "ridiculous", "infuriating", "pissed", "angry", "screwed", "sick and tired",
        "waste of time", "wasting my time", "fed up", "how many times", "told you already",
        "already told you", "explained this", "stop wasting", "disaster", "nightmare", "pathetic",
        "unbelievable", "still waiting", "enough is enough", "scam", "fraudsters",
        "liars", "cheats", "incompetent", "garbage service", "joke of a service",
    ],
    "es": [
        "harto", "ridículo", "enojado", "furioso", "pérdida de tiempo", "cuántas veces",
        "pesadilla", "basta ya", "incompetentes", "estafa", "tomando el pelo",
    ],
    "fr": [
        "marre", "ridicule", "furieux", "perte de temps", "combien de fois", "ras le bol",
        "inadmissible", "incompétent", "arnaque", "cauchemar",
    ],
    "de": [
        "wütend", "lächerlich", "zeitverschwendung", "wie oft", "die nase voll",
        "katastrophe", "unverschämt", "abzocke", "inkompetent",
    ],
    "hi": [
        "tang aa gaya", "kitni baar", "dimaag kharab", "pagal bana rahe ho", "time waste",
        "pareshan ho gaya", "hadh ho gayi", "dhokha", "loot macha rakhi", "bakwaas",
    ],
}

URGENT_TERMS: dict[str, list[str]] = {
    "en": [
        "urgent", "urgently", "emergency", "asap", "immediately", "right now",
        "critical", "hurry", "time-sensitive", "within an hour", "cannot wait",
        "pressing", "at once", "priority", "instant", "deadline today",
    ],
    "es": [
        "urgente", "urgencia", "emergencia", "de inmediato", "ya mismo", "cuanto antes",
        "crítico", "inmediatamente", "apresúrese",
    ],
    "fr": [
        "urgent", "urgence", "immédiatement", "tout de suite", "au plus vite", "critique",
        "immédiat", "d'urgence",
    ],
    "de": [
        "dringend", "notfall", "sofort", "unverzüglich", "schnellstens", "kritisch",
        "eilig", "sofortige",
    ],
    "hi": [
        "jaldi", "turant", "urgent", "emergency hai", "abhi ke abhi", "fauran",
        "zaruri hai", "jaldi karo",
    ],
}

# High-Risk Triggers: Match even in polite, neutral, calm phrasing!
HIGH_RISK_PATTERNS = {
    "account_compromise": [
        r"\b(?:account|profile|credentials?)\s+(?:was|is|been)?\s*(?:hacked|compromised|hijacked|breached|stolen)\b",
        r"\bunauthorized\s+(?:access|login|change|transaction|activity)\b",
        r"\bsomeone\s+(?:changed|accessed|logged into)\s+my\s+(?:account|password|email)\b",
        r"\bsuspicious\s+(?:login|activity|access)\b",
        r"\bcuenta\s+(?:hackeada|comprometida|robada|acceso no autorizado)\b",
        r"\bcompte\s+(?:pirat[ée]|compromis|accès non autorisé)\b",
        r"\bkonto\s+(?:gehackt|kompromittiert|unbefugter zugriff)\b",
        r"\baccount\s+(?:hack|chori|unauthorized)\b",
    ],
    "duplicate_payment": [
        r"\b(?:charged|charging|billed|billing|debited|debiting|deducted|deducting|paid|paying)\s+(?:(?:me|us|my\s+card|my\s+account)\s+)?(?:twice|two\s+times|double|again)\b",
        r"\b(?:duplicate|double|two)\s+(?:charge|charges|payment|payments|billing|debit|debits|deductions?)\b",
        r"\bcharged\s+(?:me\s+)?\$?\d+[\d.,]*\s+twice\b",
        r"\btwo\s+(?:times\s+)?for\s+(?:one|single)\s+(?:order|item|transaction)\b",
        r"\bcobro\s+(?:doble|duplicado|dos veces)\b",
        r"\bdouble\s+pr[ée]l[èe]vement\b",
        r"\bdoppelt(?:e)?\s+(?:abgebucht|abbuchung|zahlung)\b",
        r"\bdo\s+baar\s+(?:paise|payment|kat gaye|deduct)\b",
        r"\bpaise\s+do\s+baar\b",
    ],
    "legal_threat": [
        r"\b(?:contact|hire|consult|talk to|speak with)\s+(?:my|our|a)?\s*(?:lawyer|attorney|legal counsel)\b",
        r"\b(?:legal|court)\s+(?:action|notice|proceedings?|complaint|steps?)\b",
        r"\b(?:sue|suing)\s+(?:you|your company|this service)\b",
        r"\bconsumer\s+(?:court|forum|protection|rights?|ombudsman|commission)\b",
        r"\bfile\s+a\s+(?:lawsuit|formal complaint|police report|legal notice)\b",
        r"\bacci[óo]n\s+legal\b|\babogado\b|\bdemanda\s+judicial\b",
        r"\bpoursuite\s+judiciaire\b|\bavocat\b",
        r"\banwalt\b|\bklage\s+einreichen\b|\brechtliche\s+schritte\b",
        r"\bvakeel\b|\bconsumer\s+court\b|\blegal\s+notice\b|\bcourt\s+me\s+jaunga\b",
    ],
}

# Sarcasm Patterns: Positive words adjacent to negative events / irony
SARCASM_PRAISE_WORDS = [
    "great", "wonderful", "brilliant", "genius", "geniuses", "amazing", "love",
    "awesome", "stellar", "groundbreaking", "fantastic", "kudos", "bravo",
    "maravilloso", "genial", "formidable", "tolle", "kya baat hai", "shabash",
]
SARCASM_IRONY_MARKERS = [
    r"/s\b", r"\(sarcasm\)", r"\(!\)", r'\"great\"', r'\"wonderful\"', r'\"helpful\"',
    r"thanks for nothing", r"great job breaking", r"great job charging",
    r"brilliant system (?:that|which|it)?\s*crashed",
    r"love waiting", r"love being ignored", r"truly stellar",
    r"could you be any", r"what a surprise", r"slowest service on earth",
]


# ==============================================================================
# LANGUAGE DETECTION
# ==============================================================================

def detect_language(text: str) -> str:
    """Lightweight deterministic language identification based on stop/function words.

    Uses structural function-word indicators and unambiguous foreign terms.
    Avoids English-overlapping words like 'excellent', 'super', 'service'.
    """
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"
    lowered = f" {text.lower()} "
    indicators = {
        "es": [
            " el ", " la ", " de ", " en ", " y ", " que ", " por ", " para ",
            " gracias ", " cobro ", " tarjeta ", " muy ", " está ", " pero ",
            " como ", " este ", " estoy ", " malo ", " decepcionado", " necesito ",
        ],
        "fr": [
            " le ", " du ", " et ", " est ", " pour ", " merci ", " ne ", " pas ",
            " avec ", " très ", " je ", " vous ", " nous ", " c'est ", " j'en ",
            " marre", " une ", " perte ", " temps",
        ],
        "de": [
            " der ", " die ", " das ", " und ", " ist ", " für ", " danke ",
            " nicht ", " mit ", " auf ", " sehr ", " bitte ", " ich ", " wir ",
            " ein ", " dringend", " sofort", " hilfe", " notfall", " brauche ",
        ],
        "hi": [
            " hai", " ho ", " ka ", " ke ", " ki ", " me ", " se ", " nahi ",
            " karo ", " baar ", " paise ", " gya ", " yeh ", " toh ", " mera ",
            " kya ", " kharab", " bakwas", " bahut ", " gayi", " pareshani ",
        ],
    }
    scores = {lang: sum(1 for w in words if w in lowered) for lang, words in indicators.items()}

    best_lang, best_score = max(scores.items(), key=lambda x: x[1])
    return best_lang if best_score >= 2 else "en"


# ==============================================================================
# CORE SENTIMENT & SARCASM ANALYSER
# ==============================================================================

def analyze_single_message_sentiment(text: str) -> SentimentResult:
    """Analyze a single message for sentiment, sarcasm, urgency, and high-risk issues."""
    lowered = text.lower()
    lang = detect_language(text)

    # 1. High-Risk Issue Scanning (Calm or Frustrated)
    is_high_risk = False
    high_risk_type: str | None = None
    high_risk_indicators: list[str] = []

    for category, patterns in HIGH_RISK_PATTERNS.items():
        for pat in patterns:
            if re.search(pat, lowered):
                is_high_risk = True
                high_risk_type = category
                high_risk_indicators.append(f"{category}:{pat}")
                break
        if is_high_risk:
            break

    # 2. Urgency Scanning
    urgent_matches = 0
    for l_code, terms in URGENT_TERMS.items():
        for term in terms:
            if re.search(rf"\b{re.escape(term)}\b", lowered):
                urgent_matches += 1
    # Check for all-caps urgency/distress words (exclude order/product prefixes like ORD, SKU, VIP)
    if re.search(r"\b(URGENT|URGENTLY|ASAP|HELP|NOW|EMERGENCY|CRITICAL|IMMEDIATELY|SOS|HACKED|FRAUD)\b", text):
        urgent_matches += 1
    is_urgent = urgent_matches > 0

    # 3. Frustration Scanning
    frustration_matches = 0
    for l_code, terms in FRUSTRATION_TERMS.items():
        for term in terms:
            if re.search(rf"\b{re.escape(term)}\b", lowered):
                frustration_matches += 1
    # Punctuation markers
    if re.search(r"[!?]{2,}", text):
        frustration_matches += 1
    if len(re.findall(r"\b[A-Z]{4,}\b", text)) >= 2:
        frustration_matches += 1
    is_frustrated = frustration_matches > 0

    # 4. Negative Scanning
    negative_matches = 0
    for l_code, terms in NEGATIVE_TERMS.items():
        for term in terms:
            if re.search(rf"\b{re.escape(term)}\b", lowered):
                negative_matches += 1

    # 5. Positive Scanning
    positive_matches = 0
    for l_code, terms in POSITIVE_TERMS.items():
        for term in terms:
            if re.search(rf"\b{re.escape(term)}\b", lowered):
                positive_matches += 1

    # 6. Sarcasm Detection
    is_sarcastic = False
    sarcasm_indicators: list[str] = []

    # Sarcasm Rule A: Explicit irony markers (/s, quotes around praise, etc.)
    for marker in SARCASM_IRONY_MARKERS:
        if re.search(marker, lowered):
            is_sarcastic = True
            sarcasm_indicators.append(f"marker:{marker}")
            break

    # Sarcasm Rule B: Surface praise combined with negative/frustrated/high-risk events
    # e.g., "Thanks for charging me twice, you guys are geniuses!"
    # e.g., "Oh wonderful, another delay. Great job!"
    has_praise = any(re.search(rf"\b{re.escape(w)}\b", lowered) for w in SARCASM_PRAISE_WORDS)
    has_negative_context = (
        negative_matches > 0 or frustration_matches > 0 or is_high_risk or
        bool(re.search(r"\bcharg(?:ed|ing)\s+(?:me\s+)?twice\b", lowered)) or
        any(k in lowered for k in ["delay", "waiting", "crash", "crashed", "charged twice", "double", "error", "lost", "broken"])
    )
    if has_praise and has_negative_context and not is_sarcastic:
        # Check if praise is contrastive or preceded by "oh", "wow", "truly"
        if re.search(r"\b(oh\s+wonderful|great\s+job|thanks\s+for|brilliant|genius|geniuses|kya\s+baat|shabash)\b", lowered):
            is_sarcastic = True
            sarcasm_indicators.append("contrastive_praise_with_negative_context")

    # If sarcastic, the true sentiment is negative/frustrated, not positive!
    if is_sarcastic:
        positive_matches = 0
        negative_matches = max(1, negative_matches)

    is_negative = (negative_matches > 0 or is_frustrated or is_sarcastic)

    # 7. Confidence Score Calculations (Normalized 0.0 - 1.0)
    scores: dict[str, float] = {
        "positive": 0.05,
        "neutral": 0.10,
        "negative": 0.05,
        "frustrated": 0.05,
        "urgent": 0.05,
        "sarcastic": 0.05,
    }

    if is_sarcastic:
        scores["sarcastic"] = min(0.98, 0.70 + 0.10 * len(sarcasm_indicators))
        scores["negative"] = 0.85
        scores["frustrated"] = 0.75 if is_frustrated else 0.60
        scores["positive"] = 0.02
        scores["neutral"] = 0.05
    elif is_frustrated:
        scores["frustrated"] = min(0.98, 0.65 + 0.10 * frustration_matches)
        scores["negative"] = min(0.95, 0.60 + 0.10 * negative_matches)
        scores["positive"] = 0.02
        scores["neutral"] = 0.05
    elif is_urgent:
        scores["urgent"] = min(0.98, 0.70 + 0.10 * urgent_matches)
        scores["negative"] = 0.60 if is_negative else 0.20
        scores["neutral"] = 0.15
        scores["positive"] = 0.05
    elif is_negative:
        scores["negative"] = min(0.95, 0.60 + 0.10 * negative_matches)
        scores["positive"] = 0.02
        scores["neutral"] = 0.10
    elif positive_matches > 0:
        scores["positive"] = min(0.98, 0.65 + 0.10 * positive_matches)
        scores["neutral"] = 0.15
        scores["negative"] = 0.02
    else:
        scores["neutral"] = 0.85
        scores["positive"] = 0.08
        scores["negative"] = 0.05

    # Determine primary sentiment
    if is_sarcastic:
        primary = "sarcastic"
        confidence = scores["sarcastic"]
    elif is_urgent and (is_frustrated or is_high_risk or urgent_matches >= 2):
        primary = "urgent"
        confidence = scores["urgent"]
    elif is_frustrated:
        primary = "frustrated"
        confidence = scores["frustrated"]
    elif is_urgent:
        primary = "urgent"
        confidence = scores["urgent"]
    elif is_negative:
        primary = "negative"
        confidence = scores["negative"]
    elif positive_matches > 0:
        primary = "positive"
        confidence = scores["positive"]
    else:
        primary = "neutral"
        confidence = scores["neutral"]

    return SentimentResult(
        primary_sentiment=primary,
        confidence=round(confidence, 2),
        sentiment_scores={k: round(v, 2) for k, v in scores.items()},
        detected_language=lang,
        is_sarcastic=is_sarcastic,
        is_urgent=is_urgent,
        is_frustrated=is_frustrated,
        is_negative=is_negative,
        is_high_risk=is_high_risk,
        high_risk_type=high_risk_type,
        sarcasm_indicators=sarcasm_indicators,
        high_risk_indicators=high_risk_indicators,
    )


# ==============================================================================
# CONVERSATION HISTORY ANALYSIS & ESCALATION RULES
# ==============================================================================

def analyze_conversation_sentiment(
    current_message: str,
    history: list[str | dict[str, Any]] | None = None,
    waiting_seconds: float = 0.0,
    created_at: datetime | str | None = None,
    simulated_current_time: datetime | None = None,
) -> ConversationSentimentAnalysis:
    """Analyze current message in context of history, evaluate escalation rules, and determine tone."""
    # Normalize history strings
    history_texts: list[str] = []
    if history:
        for item in history:
            if isinstance(item, str):
                history_texts.append(item)
            elif isinstance(item, dict):
                content = item.get("content") or item.get("text") or item.get("message")
                role = item.get("role")
                if content and role != "assistant":
                    history_texts.append(str(content))

    # Analyze history messages
    history_sentiments: list[SentimentResult] = [
        analyze_single_message_sentiment(msg) for msg in history_texts
    ]
    current_res = analyze_single_message_sentiment(current_message)

    all_sentiments = history_sentiments + [current_res]

    # 1. Count negative and frustrated occurrences
    repeated_negative_count = sum(
        1 for s in all_sentiments if s.is_negative or s.is_frustrated or s.is_sarcastic
    )

    # 2. Count consecutive negative messages at the end of the conversation
    consecutive_negative = 0
    for s in reversed(all_sentiments):
        if s.is_negative or s.is_frustrated or s.is_sarcastic:
            consecutive_negative += 1
        else:
            break

    # 3. Determine sentiment trend
    if len(all_sentiments) >= 2:
        if repeated_negative_count == len(all_sentiments):
            sentiment_trend = "consistently_negative"
        else:
            first_half = all_sentiments[: len(all_sentiments) // 2]
            second_half = all_sentiments[len(all_sentiments) // 2 :]
            first_rate = sum(1 for s in first_half if s.is_negative) / max(1, len(first_half))
            second_rate = sum(1 for s in second_half if s.is_negative) / max(1, len(second_half))
            if second_rate > first_rate:
                sentiment_trend = "declining"
            elif first_rate > second_rate and not current_res.is_negative:
                sentiment_trend = "improving"
            elif repeated_negative_count >= 2:
                sentiment_trend = "consistently_negative"
            else:
                sentiment_trend = "neutral"
    elif current_res.is_negative:
        sentiment_trend = "declining"
    elif current_res.primary_sentiment == "positive":
        sentiment_trend = "positive"
    else:
        sentiment_trend = "neutral"

    # 4. Duration & Simulated Time Evaluation (> 15 minutes unresolved)
    # 15 minutes = 900 seconds
    effective_waiting_seconds = float(waiting_seconds)
    if created_at is not None:
        if isinstance(created_at, str):
            try:
                created_dt = datetime.fromisoformat(created_at)
            except Exception:
                created_dt = None
        else:
            created_dt = created_at

        if created_dt:
            now_dt = simulated_current_time or datetime.now(timezone.utc)
            if created_dt.tzinfo is None:
                created_dt = created_dt.replace(tzinfo=timezone.utc)
            if now_dt.tzinfo is None:
                now_dt = now_dt.replace(tzinfo=timezone.utc)
            elapsed = (now_dt - created_dt).total_seconds()
            if elapsed > effective_waiting_seconds:
                effective_waiting_seconds = elapsed

    unresolved_minutes = round(effective_waiting_seconds / 60.0, 1)

    # 5. Escalation Rules Evaluation
    escalation_needed = False
    escalation_reason: str | None = None
    activated_condition: str | None = None

    # Rule A: High-Risk Issues (Calm or Frustrated) - Top Priority!
    # Check current message and history for high risk triggers
    any_high_risk = next((s for s in reversed(all_sentiments) if s.is_high_risk), None)
    if any_high_risk:
        escalation_needed = True
        hr_type = any_high_risk.high_risk_type
        if hr_type == "account_compromise":
            activated_condition = "HIGH_RISK_ACCOUNT_COMPROMISE"
            escalation_reason = "High-Risk Issue Detected: Unauthorized account access or credential compromise reported."
        elif hr_type == "duplicate_payment":
            activated_condition = "HIGH_RISK_DUPLICATE_PAYMENT"
            escalation_reason = "High-Risk Issue Detected: Duplicate payment or double charge reported by customer."
        elif hr_type == "legal_threat":
            activated_condition = "HIGH_RISK_LEGAL_THREAT"
            escalation_reason = "High-Risk Issue Detected: Legal action or regulatory complaint threatened."
        else:
            activated_condition = "HIGH_RISK_CRITICAL_ISSUE"
            escalation_reason = f"High-Risk Issue Detected: Critical operational matter ({hr_type})."

    # Rule B: Repeated Negative Messages (>= 2 consecutive or >= 2 total)
    elif consecutive_negative >= 2 or repeated_negative_count >= 2:
        escalation_needed = True
        activated_condition = "REPEATED_NEGATIVE_MESSAGES"
        escalation_reason = (
            f"Repeated Negative Sentiment: Customer has expressed persistent dissatisfaction "
            f"across {repeated_negative_count} messages ({consecutive_negative} consecutive)."
        )

    # Rule C: Negative Conversation Unresolved for > 15 Minutes (> 900 seconds)
    elif effective_waiting_seconds >= 900.0 and (current_res.is_negative or repeated_negative_count >= 1):
        escalation_needed = True
        activated_condition = "NEGATIVE_UNRESOLVED_OVER_15_MIN"
        escalation_reason = (
            f"Negative Conversation Timeout: Customer complaint has remained unresolved for "
            f"{unresolved_minutes} minutes (> 15 minutes threshold). Automatically escalated."
        )

    # 6. Recommended Response Tone
    if current_res.is_sarcastic:
        recommended_tone = "sarcasm_respectful_apology"
    elif current_res.is_urgent:
        recommended_tone = "urgent_direct"
    elif current_res.is_frustrated or escalation_needed:
        recommended_tone = "empathetic_deescalation"
    elif current_res.primary_sentiment == "positive":
        recommended_tone = "warm_appreciative"
    else:
        recommended_tone = "professional_neutral"

    # 7. Structured Conversation Summary
    summary_parts = [
        f"Language: {current_res.detected_language.upper()}",
        f"Primary Sentiment: {current_res.primary_sentiment.capitalize()} (Confidence: {current_res.confidence:.0%})",
        f"Trend: {sentiment_trend.replace('_', ' ').capitalize()}",
        f"History Negative Count: {repeated_negative_count}",
    ]
    if current_res.is_sarcastic:
        summary_parts.append("Sarcasm: Detected (ironic praise contrasted with dissatisfaction)")
    if any_high_risk:
        summary_parts.append(f"High-Risk Trigger: {any_high_risk.high_risk_type}")
    if effective_waiting_seconds > 0:
        summary_parts.append(f"Unresolved Elapsed Time: {unresolved_minutes} min")
    if escalation_needed:
        summary_parts.append(f"ESCALATION ACTIVATED: [{activated_condition}] - {escalation_reason}")

    conversation_summary = " | ".join(summary_parts)

    return ConversationSentimentAnalysis(
        current_sentiment=current_res,
        history_sentiments=history_sentiments,
        repeated_negative_count=repeated_negative_count,
        consecutive_negative_count=consecutive_negative,
        sentiment_trend=sentiment_trend,
        escalation_needed=escalation_needed,
        escalation_reason=escalation_reason,
        activated_condition=activated_condition,
        conversation_summary=conversation_summary,
        recommended_tone=recommended_tone,
        unresolved_minutes=unresolved_minutes,
    )


# ==============================================================================
# TONE ADJUSTMENT ENGINE WITHOUT POLICY ALTERATION
# ==============================================================================

def generate_tone_adjusted_response(
    base_reply: str,
    analysis: ConversationSentimentAnalysis,
    support_email: str = "",
) -> str:
    """Adjust response tone according to sentiment analysis while preserving strict business policies."""
    tone = analysis.recommended_tone
    sent = analysis.current_sentiment

    # If the response already has handoff or knowledge, prefix/wrap appropriately
    if tone == "sarcasm_respectful_apology":
        prefix = (
            "I understand your frustration, and I apologize for the inconvenience you've experienced. "
            "I am taking this issue very seriously and will not overlook your concerns.\n\n"
        )
        if analysis.escalation_needed:
            suffix = (
                f"\n\nBecause this matter requires immediate supervisor intervention ({analysis.activated_condition}), "
                f"your case has been escalated to Tier-2 support for prioritized resolution."
            )
            return prefix + base_reply + suffix
        return prefix + base_reply

    elif tone == "urgent_direct":
        prefix = "I understand this is time-critical. Here is the direct action being taken immediately:\n\n"
        if analysis.escalation_needed:
            suffix = f"\n\n🚨 Priority Escalation Activated: {analysis.escalation_reason}"
            return prefix + base_reply + suffix
        return prefix + base_reply

    elif tone == "empathetic_deescalation":
        prefix = (
            "I completely understand how frustrating this situation is, and I sincerely apologize for the trouble. "
            "Let's get this resolved for you right away.\n\n"
        )
        if analysis.escalation_needed:
            suffix = (
                f"\n\nTo ensure this is resolved without further delay, your inquiry has been escalated "
                f"under condition [{analysis.activated_condition}]."
            )
            return prefix + base_reply + suffix
        return prefix + base_reply

    elif tone == "warm_appreciative":
        return f"Thank you so much for your kind words! I'm glad I could assist you.\n\n{base_reply}"

    # Professional Neutral
    if analysis.escalation_needed:
        suffix = f"\n\n[System Notice: Case escalated under {analysis.activated_condition}. Reason: {analysis.escalation_reason}]"
        return base_reply + suffix

    return base_reply
