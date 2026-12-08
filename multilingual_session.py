"""Multilingual Conversation Manager, Entity Preservation, Fuzzy/Transliteration NLU & Session Lifecycle Engine.

Supports:
- Configurable languages (default: en, es, fr, de, hi — English + 4 additional languages),
  with mixed-language detection and seamless mid-conversation language switching.
- Exact preservation of customer names, order IDs, dates, and product codes across turns,
  spell-correction, transliteration, and language switches.
- Isolated simultaneous customer sessions with configurable context window (>= 10 messages).
- Confidence scoring for language identification and intent classification; requests clarification
  when language confidence, intent confidence, or follow-up reference is ambiguous/low.
- Handling of spelling errors, transliterated inputs (e.g. Hinglish, unaccented ES/FR/DE),
  multiple requests within a single message, and mid-conversation information corrections.
- Configurable session lifecycle: ends active session after 30 minutes (1800s) of inactivity;
  restores conversation summary if returning within 24 hours (86400s); otherwise starts fresh.
"""

from __future__ import annotations

import copy
import re
import secrets
import threading
import unicodedata
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from difflib import SequenceMatcher
from typing import Any

from sentiment_analyser import (
    ConversationSentimentAnalysis,
    analyze_conversation_sentiment,
    generate_tone_adjusted_response,
)
from indian_language_support import (
    INDIAN_INTENT_KEYWORDS,
    INDIAN_LANGUAGE_NAMES,
    INDIAN_RESPONSE_PACKS,
    INDIAN_SCRIPT_LANGUAGES,
)


# ==============================================================================
# CONFIGURABLE SETTINGS
# ==============================================================================

DEFAULT_SUPPORTED_LANGUAGES = [
    "en", "es", "fr", "de", *INDIAN_LANGUAGE_NAMES.keys(),
]


@dataclass
class ChatbotConfig:
    """Runtime-configurable languages, confidence thresholds, and session timings."""

    supported_languages: list[str] = field(default_factory=lambda: list(DEFAULT_SUPPORTED_LANGUAGES))
    default_language: str = "en"
    language_confidence_threshold: float = 0.55
    intent_confidence_threshold: float = 0.50
    fuzzy_match_threshold: float = 0.78
    max_context_messages: int = 15  # >= 10 messages retained
    inactivity_timeout_seconds: float = 1800.0  # 30 minutes
    summary_retention_seconds: float = 86400.0  # 24 hours
    custom_language_packs: dict[str, dict[str, Any]] = field(default_factory=dict)

    def update(self, **kwargs: Any) -> None:
        """Update configuration fields safely."""
        if "supported_languages" in kwargs and isinstance(kwargs["supported_languages"], list):
            langs = [str(l).strip().lower() for l in kwargs["supported_languages"] if str(l).strip()]
            if langs:
                self.supported_languages = langs
        if "default_language" in kwargs and kwargs["default_language"]:
            self.default_language = str(kwargs["default_language"]).strip().lower()
        if "language_confidence_threshold" in kwargs:
            self.language_confidence_threshold = max(0.0, min(1.0, float(kwargs["language_confidence_threshold"])))
        if "intent_confidence_threshold" in kwargs:
            self.intent_confidence_threshold = max(0.0, min(1.0, float(kwargs["intent_confidence_threshold"])))
        if "fuzzy_match_threshold" in kwargs:
            self.fuzzy_match_threshold = max(0.5, min(1.0, float(kwargs["fuzzy_match_threshold"])))
        if "max_context_messages" in kwargs:
            self.max_context_messages = max(10, int(kwargs["max_context_messages"]))
        if "inactivity_timeout_seconds" in kwargs:
            self.inactivity_timeout_seconds = max(1.0, float(kwargs["inactivity_timeout_seconds"]))
        if "summary_retention_seconds" in kwargs:
            self.summary_retention_seconds = max(1.0, float(kwargs["summary_retention_seconds"]))
        if "custom_language_packs" in kwargs and isinstance(kwargs["custom_language_packs"], dict):
            for lang, pack in kwargs["custom_language_packs"].items():
                l_code = str(lang).strip().lower()
                if isinstance(pack, dict):
                    self.custom_language_packs[l_code] = pack
                    if l_code not in self.supported_languages:
                        self.supported_languages.append(l_code)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# ==============================================================================
# MULTILINGUAL VOCABULARY, TRANSLITERATION & SPELL-CORRECTION TABLES
# ==============================================================================

LANGUAGE_INDICATORS: dict[str, set[str]] = {
    "en": {
        "i", "me", "my", "you", "your", "the", "is", "are", "was", "were", "what",
        "where", "when", "why", "how", "can", "could", "would", "please", "thanks",
        "thank", "hello", "hi", "hey", "bye", "goodbye", "help", "order", "refund",
        "cancel", "status", "change", "update", "date", "product", "delivery",
        "account", "hacked", "payment", "charged", "twice", "broken", "defective",
        "need", "want", "check", "track", "return", "replace", "name", "sorry",
        "meant", "actually", "instead", "human", "agent", "with", "for", "this", "that",
    },
    "es": {
        "hola", "buenos", "buenas", "dias", "tardes", "gracias", "adios", "por", "favor",
        "mi", "mis", "tu", "el", "la", "los", "las", "de", "en", "y", "que",
        "donde", "cuando", "como", "cual", "quiero", "necesito", "puedo", "puede", "tengo",
        "ayuda", "pedido", "orden", "estado", "reembolso", "devolucion", "devolver", "cancelar",
        "cambiar", "fecha", "producto", "codigo", "cuenta", "hackeada", "pago",
        "doble", "roto", "problema", "entrega", "envio", "llamo", "nombre", "soy",
        "perdon", "quise", "decir", "realidad", "agente", "humano", "persona",
        "manana", "hoy", "esta", "estoy", "para", "con", "sobre", "ese", "esa", "eso",
        "pero", "porque", "tambien", "aqui", "ahora", "antes", "despues", "otra", "otro",
    },
    "fr": {
        "bonjour", "salut", "bonsoir", "merci", "au", "revoir", "svp", "plait",
        "je", "tu", "suis", "avez", "pouvez", "voudrais", "mon", "ma", "mes", "le", "la",
        "les", "du", "de", "et", "est", "ou", "quand", "comment", "quel", "quelle",
        "veux", "besoin", "aide", "commande", "statut", "remboursement", "retour", "retourner",
        "annuler", "changer", "modifier", "date", "produit", "code", "compte",
        "pirate", "paiement", "double", "casse", "probleme", "livraison",
        "appelle", "nom", "pardon", "desole", "voulais", "dire", "fait",
        "agent", "humain", "demain", "aujourd", "hui", "pour", "avec", "ce", "ca",
        "mais", "parce", "aussi", "ici", "maintenant", "avant", "apres", "autre", "bien",
    },
    "de": {
        "hallo", "guten", "tag", "morgen", "danke", "tschuess", "wiedersehen", "bitte",
        "ich", "bin", "habe", "haben", "kann", "mein", "meine", "der", "die", "das",
        "ein", "eine", "und", "ist", "wo", "wann", "wie", "welche", "moechte", "brauche",
        "hilfe", "bestellung", "status", "erstattung", "rueckerstattung", "rueckgabe",
        "stornieren", "aendern", "datum", "produkt", "artikel", "konto", "gehackt",
        "zahlung", "doppelt", "kaputt", "defekt", "problem", "lieferung", "heisse", "name",
        "entschuldigung", "meinte", "eigentlich", "statt", "mitarbeiter", "mensch",
        "heute", "fuer", "mit", "zu", "ueber", "dieses", "es", "aber", "auch", "jetzt", "andere",
    },
    "hi": {
        "namaste", "namaskar", "hello", "dhanyawad", "dhanyavaad", "shukriya",
        "alvida", "kripya", "mera", "meri", "mere", "aap", "aapka", "main", "hum",
        "hai", "hain", "ho", "hoon", "hun", "mujhe", "hume", "ka", "ke", "ki", "ko",
        "mein", "me", "se", "aur", "par", "kahan", "kaha", "kab", "kaise", "kya", "kyun",
        "chahiye", "karna", "karo", "kijiye", "batao", "bataiye", "madad", "sahayata",
        "order", "sthiti", "wapas", "wapsi", "paise", "refund", "radd", "cancel",
        "badalna", "badal", "tarikh", "tareekh", "saaman", "khata", "account",
        "hack", "chori", "kharab", "toota", "samasya", "dikkat", "delivery", "naam",
        "maaf", "matlab", "asal", "nahi", "haan", "kal", "aaj", "abhi", "jaldi",
        "turant", "agent", "insaan", "isko", "usko", "woh", "dusra", "doosra", "ji",
        # Devanagari common forms
        "नमस्ते", "धन्यवाद", "शुक्रिया", "मेरा", "ऑर्डर", "आर्डर", "कहाँ", "कब",
        "मदद", "सहायता", "रद्द", "रिफंड", "वापसी", "तारीख", "नाम", "खाता", "समस्या",
    },
}

# Common typos and transliterated forms -> canonical normalized token
COMMON_TYPO_AND_TRANSLIT_MAP: dict[str, str] = {
    # English typos
    "helo": "hello", "hllo": "hello", "helloo": "hello", "thnaks": "thanks",
    "thx": "thanks", "thnk": "thank", "plz": "please", "pls": "please",
    "pleas": "please", "ordr": "order", "orderr": "order", "odrer": "order",
    "refnud": "refund", "refnd": "refund", "refun": "refund", "reund": "refund",
    "cancl": "cancel", "cancle": "cancel", "canel": "cancel", "cancelation": "cancellation",
    "statuz": "status", "staus": "status", "stauts": "status", "statsu": "status",
    "problm": "problem", "probelm": "problem", "poblem": "problem",
    "prodcut": "product", "pruduct": "product", "produc": "product",
    "delivry": "delivery", "delevery": "delivery", "delvery": "delivery",
    "updat": "update", "updt": "update", "chng": "change", "chang": "change",
    "acount": "account", "accnt": "account", "acccount": "account",
    "hackd": "hacked", "haked": "hacked", "retrun": "return", "retrn": "return",
    "replac": "replace", "replce": "replace", "wher": "where", "whre": "where",
    "tomorow": "tomorrow", "tommorow": "tomorrow", "tmrw": "tomorrow",
    "actully": "actually", "actualy": "actually", "ment": "meant", "corection": "correction",
    # Spanish unaccented / typos
    "devolucion": "devolución", "devoluson": "devolución", "rembolso": "reembolso",
    "reenbolso": "reembolso", "pedio": "pedido", "pediddo": "pedido",
    "canselar": "cancelar", "camviar": "cambiar", "manana": "mañana",
    "informacion": "información", "perdon": "perdón", "adios": "adiós",
    "codigo": "código", "esta": "está", "donde": "dónde", "cuando": "cuándo",
    # French unaccented / typos
    "comande": "commande", "commnde": "commande", "remborsement": "remboursement",
    "anuler": "annuler", "probleme": "problème", "pirate": "piraté",
    "casse": "cassé", "desole": "désolé",
    # German unaccented / typos (keep ASCII umlaut digraphs aligned with INTENT_KEYWORDS)
    "bestelung": "bestellung", "bestellng": "bestellung", "ruckgabe": "rueckgabe",
    "rückgabe": "rueckgabe", "ruckerstattung": "rueckerstattung",
    "rückerstattung": "rueckerstattung", "storniren": "stornieren",
    "andern": "aendern", "ändern": "aendern", "groesse": "groesse", "größe": "groesse",
    "koennen": "koennen", "können": "koennen", "heiße": "heisse", "tschüss": "tschuess",
    "für": "fuer", "über": "uber", "möchte": "moechte",
    # Hinglish / transliterated Hindi variants
    "dhanyavaad": "dhanyawad", "shukriyaa": "shukriya", "namastey": "namaste",
    "kaha": "kahan", "tareekh": "tarikh", "aayega": "aayega", "milega": "milega",
    "wapsi": "wapas", "waapas": "wapas", "paisa": "paise", "khata": "khata",
    "madad": "madad", "karna": "karna", "karo": "karo", "badal": "badalna",
    "radd": "radd", "kharab": "kharab", "toota": "toota", "samasya": "samasya",
    "रद्द": "cancel", "रिफंड": "refund", "ऑर्डर": "order", "आर्डर": "order",
    "मदद": "help", "तारीख": "date", "नमस्ते": "hello", "धन्यवाद": "thanks",
}

# Intent keyword sets per language (supporting English, Spanish, French, German, Hindi/Hinglish)
INTENT_KEYWORDS: dict[str, dict[str, list[str]]] = {
    "order_status": {
        "en": ["status", "track", "tracking", "where is", "when will", "arriving", "shipped", "dispatch", "check order", "check"],
        "es": ["estado", "rastrear", "seguimiento", "donde esta", "cuando llega", "enviado", "revisar pedido", "verificar"],
        "fr": ["statut", "suivre", "suivi", "ou est", "quand arrive", "expedie", "verifier commande"],
        "de": ["status", "verfolgen", "wo ist", "wann kommt", "versandt", "bestellstatus", "pruefen"],
        "hi": ["sthiti", "status", "kahan hai", "kab aayega", "kab milega", "track", "order kab", "कहाँ", "कब"],
    },
    "cancel_order": {
        "en": ["cancel", "cancellation", "stop order", "abort order", "dont want", "don't want"],
        "es": ["cancelar", "anulacion", "anular", "detener pedido"],
        "fr": ["annuler", "annulation", "arreter commande"],
        "de": ["stornieren", "stornierung", "abbrechen"],
        "hi": ["radd", "cancel", "band karo", "nahi chahiye", "रद्द"],
    },
    "refund_request": {
        "en": [
            "refund", "money back", "reimburse", "reimbursement", "charged twice",
            "charging me twice", "charging twice", "billed twice", "double charge",
            "duplicate payment", "overcharged",
        ],
        "es": ["reembolso", "reembolsar", "devolver dinero", "cobro doble", "cobro duplicado", "cargo doble"],
        "fr": ["remboursement", "rembourser", "rendre argent", "double prelevement", "facture deux fois"],
        "de": ["erstattung", "rueckerstattung", "ruckerstattung", "geld zurueck", "doppelt abgebucht", "doppelte zahlung"],
        "hi": ["paise wapas", "refund", "wapas chahiye", "do baar", "double payment", "रिफंड", "वापसी"],
    },
    "return_exchange": {
        "en": ["return", "exchange", "replace", "replacement", "send back", "swap", "broken", "defective", "damaged"],
        "es": ["devolucion", "devolver", "cambiar producto", "reemplazo", "roto", "danado", "defectuoso"],
        "fr": ["retour", "retourner", "echanger", "remplacement", "casse", "defectueux", "endommage"],
        "de": ["rueckgabe", "zurueckgeben", "umtauschen", "ersatz", "kaputt", "defekt", "beschaedigt"],
        "hi": ["wapas bhejna", "badal do", "kharab", "toota", "galat item", "replacement"],
    },
    "delivery_update": {
        "en": ["delivery date", "change date", "update date", "reschedule", "change address", "delivery", "ship to", "deliver on"],
        "es": ["fecha de entrega", "cambiar fecha", "actualizar fecha", "reprogramar", "cambiar direccion", "entrega"],
        "fr": ["date de livraison", "changer date", "modifier date", "reprogrammer", "changer adresse", "livraison"],
        "de": ["lieferdatum", "datum aendern", "termin aendern", "adresse aendern", "lieferung"],
        "hi": ["tarikh badalna", "tarikh", "delivery date", "address badalna", "kab deliver", "तारीख"],
    },
    "account_security": {
        "en": ["hacked", "compromised", "unauthorized", "suspicious login", "locked out", "reset password", "account"],
        "es": ["hackeada", "comprometida", "acceso no autorizado", "cuenta", "contrasena"],
        "fr": ["pirate", "compromis", "acces non autorise", "compte", "mot de passe"],
        "de": ["gehackt", "kompromittiert", "unbefugter zugriff", "konto", "passwort"],
        "hi": ["hack", "chori", "khata", "password", "unauthorized", "खाता"],
    },
    "product_inquiry": {
        "en": ["price", "cost", "specs", "specification", "available", "in stock", "warranty", "features", "product"],
        "es": ["precio", "costo", "disponible", "garantia", "caracteristicas", "producto"],
        "fr": ["prix", "cout", "disponible", "garantie", "caracteristiques", "produit"],
        "de": ["preis", "kosten", "verfuegbar", "garantie", "funktionen", "produkt"],
        "hi": ["keemat", "daam", "price", "warranty", "saaman", "available hai"],
    },
    "technical_support": {
        "en": ["error", "crash", "bug", "not working", "doesn't work", "help", "trouble", "issue", "problem", "glitch"],
        "es": ["error", "no funciona", "ayuda", "problema", "falla"],
        "fr": ["erreur", "ne marche pas", "aide", "probleme", "panne"],
        "de": ["fehler", "funktioniert nicht", "hilfe", "problem"],
        "hi": ["samasya", "dikkat", "kaam nahi", "madad", "sahayata", "problem", "मदद", "समस्या"],
    },
    "human_handoff": {
        "en": ["human", "agent", "representative", "real person", "supervisor", "manager"],
        "es": ["humano", "agente", "representante", "persona real", "supervisor"],
        "fr": ["humain", "agent", "conseiller", "personne reelle", "responsable"],
        "de": ["mensch", "mitarbeiter", "berater", "vorgesezter"],
        "hi": ["insaan", "agent", "adhikari", "manager"],
    },
    "greeting": {
        "en": ["hello", "hi", "hey", "good morning", "good afternoon", "good evening"],
        "es": ["hola", "buenos dias", "buenas tardes", "buenas noches"],
        "fr": ["bonjour", "salut", "bonsoir", "coucou"],
        "de": ["hallo", "guten tag", "guten morgen", "guten abend"],
        "hi": ["namaste", "namaskar", "kya haal hai", "kaise ho", "नमस्ते"],
    },
    "gratitude": {
        "en": ["thank", "thanks", "appreciate", "grateful"],
        "es": ["gracias", "agradezco"],
        "fr": ["merci", "remercie"],
        "de": ["danke", "vielen dank"],
        "hi": ["dhanyawad", "shukriya", "धन्यवाद", "शुक्रिया"],
    },
    "farewell": {
        "en": ["bye", "goodbye", "see you"],
        "es": ["adios", "hasta luego", "chao"],
        "fr": ["au revoir", "a bientot"],
        "de": ["tschuess", "auf wiedersehen"],
        "hi": ["alvida", "phir milenge"],
    },
}

# Anaphoric follow-up markers across languages
ANAPHORIC_TOKENS = {
    "it", "that", "this", "one", "them", "other", "same", "second", "first",
    "eso", "esa", "ese", "lo", "la", "otra", "otro",
    "ca", "ça", "cela", "le", "autre",
    "das", "es", "dieses", "andere",
    "isko", "usko", "woh", "yeh", "dusra", "doosra",
}


# ==============================================================================
# MULTILINGUAL RESPONSE TEMPLATES
# ==============================================================================

RESPONSE_TEMPLATES: dict[str, dict[str, str]] = {
    "en": {
        "greeting": "Hello{name_part}! How can I assist you today?",
        "gratitude": "You're very welcome{name_part}! Let me know if there is anything else I can help with.",
        "farewell": "Goodbye{name_part}! Reach out anytime you need assistance.",
        "human_handoff": "I understand you'd like to speak with a human specialist{name_part}. I am flagging your request for human follow-up{email_part}.",
        "order_status": "Here is the current status for order {order_part}{product_part}{date_part}: your order is active and being tracked in our fulfillment pipeline.",
        "cancel_order": "I have initiated a cancellation request for order {order_part}{product_part}. Confirmation will be sent per our standard cancellation policy.",
        "refund_request": "I have logged your refund request for {order_part}{product_part}. Refunds are processed within 5-7 business days under our standard refund policy.",
        "return_exchange": "I have started a return/exchange request for {order_part}{product_part}. Please keep original packaging available for pickup.",
        "delivery_update": "I have noted your delivery update request for {order_part}{date_part}. Our logistics team will reflect the updated schedule.",
        "account_security": "Security Alert: I have flagged your account for immediate security review and credential protection.",
        "product_inquiry": "I can help with details on {product_part}. Please let me know if you need pricing, availability, or warranty info.",
        "technical_support": "I have noted the technical issue{product_part}{order_part}. Our technical team can troubleshoot or arrange a service check.",
        "correction_ack": "Got it{name_part}, I have updated your details ({correction_detail}).",
        "clarification_low_lang": "I'm not fully certain which language or request you intended. Could you clarify in English, Spanish, French, German, or Hindi/Hinglish?",
        "clarification_low_intent": "Could you please clarify what you would like help with{name_part}? For example, checking an order status, refund, cancellation, or delivery date.",
        "clarification_ambiguous": "I found multiple items in our conversation ({candidates}). Could you clarify which one you are referring to?",
        "restored_prefix": "Welcome back{name_part}! I restored your previous conversation summary: [{summary}].",
    },
    "es": {
        "greeting": "¡Hola{name_part}! ¿En qué puedo ayudarte hoy?",
        "gratitude": "¡De nada{name_part}! Avísame si necesitas algo más.",
        "farewell": "¡Hasta luego{name_part}! Escríbenos cuando necesites ayuda.",
        "human_handoff": "Entiendo que deseas hablar con un agente humano{name_part}. He marcado tu solicitud para atención personalizada{email_part}.",
        "order_status": "Aquí tienes el estado del pedido {order_part}{product_part}{date_part}: tu pedido está activo y en seguimiento.",
        "cancel_order": "He iniciado la solicitud de cancelación para el pedido {order_part}{product_part} según nuestra política estándar.",
        "refund_request": "He registrado tu solicitud de reembolso para {order_part}{product_part}. Los reembolsos se procesan en 5-7 días hábiles según nuestra política.",
        "return_exchange": "He iniciado una solicitud de devolución/cambio para {order_part}{product_part}.",
        "delivery_update": "He registrado la actualización de entrega para {order_part}{date_part}. Nuestro equipo actualizará la programación.",
        "account_security": "Alerta de seguridad: He marcado tu cuenta para revisión inmediata de seguridad y protección de credenciales.",
        "product_inquiry": "Puedo ayudarte con información sobre {product_part} (precio, disponibilidad o garantía).",
        "technical_support": "He registrado el problema técnico{product_part}{order_part}. Nuestro equipo técnico lo revisará.",
        "correction_ack": "Entendido{name_part}, he actualizado tus datos ({correction_detail}).",
        "clarification_low_lang": "No estoy seguro del idioma o solicitud. ¿Podrías aclararlo en español, inglés, francés, alemán o hindi?",
        "clarification_low_intent": "¿Podrías aclarar qué necesitas{name_part}? Por ejemplo, estado del pedido, reembolso, cancelación o cambio de fecha.",
        "clarification_ambiguous": "Encontré varios elementos en nuestra conversación ({candidates}). ¿Podrías indicar a cuál te refieres?",
        "restored_prefix": "¡Bienvenido de nuevo{name_part}! He restaurado el resumen de tu conversación anterior: [{summary}].",
    },
    "fr": {
        "greeting": "Bonjour{name_part} ! Comment puis-je vous aider aujourd'hui ?",
        "gratitude": "Avec plaisir{name_part} ! N'hésitez pas si vous avez d'autres questions.",
        "farewell": "Au revoir{name_part} ! Revenez quand vous voulez.",
        "human_handoff": "Je comprends que vous souhaitez parler à un conseiller humain{name_part}. Je transmets votre demande{email_part}.",
        "order_status": "Voici le statut de la commande {order_part}{product_part}{date_part} : votre commande est active et suivie.",
        "cancel_order": "J'ai lancé une demande d'annulation pour la commande {order_part}{product_part} selon notre politique standard.",
        "refund_request": "J'ai enregistré votre demande de remboursement pour {order_part}{product_part}. Délai standard : 5 à 7 jours ouvrés.",
        "return_exchange": "J'ai initié une demande de retour/échange pour {order_part}{product_part}.",
        "delivery_update": "J'ai noté la mise à jour de livraison pour {order_part}{date_part}.",
        "account_security": "Alerte sécurité : votre compte a été signalé pour une vérification immédiate.",
        "product_inquiry": "Je peux vous renseigner sur {product_part} (prix, stock ou garantie).",
        "technical_support": "J'ai enregistré le problème technique{product_part}{order_part}.",
        "correction_ack": "C'est noté{name_part}, j'ai mis à jour vos informations ({correction_detail}).",
        "clarification_low_lang": "Je ne suis pas certain de la langue ou de votre demande. Pouvez-vous préciser en français, anglais, espagnol, allemand ou hindi ?",
        "clarification_low_intent": "Pourriez-vous préciser votre demande{name_part} ? Par exemple : suivi de commande, remboursement, annulation ou date de livraison.",
        "clarification_ambiguous": "J'ai trouvé plusieurs références dans notre échange ({candidates}). Laquelle souhaitez-vous traiter ?",
        "restored_prefix": "Bon retour{name_part} ! J'ai restauré le résumé de votre conversation précédente : [{summary}].",
    },
    "de": {
        "greeting": "Hallo{name_part}! Wie kann ich Ihnen heute helfen?",
        "gratitude": "Gern geschehen{name_part}! Sagen Sie mir Bescheid, wenn Sie weitere Hilfe brauchen.",
        "farewell": "Auf Wiedersehen{name_part}! Melden Sie sich jederzeit gerne wieder.",
        "human_handoff": "Ich verstehe, dass Sie mit einem menschlichen Mitarbeiter sprechen möchten{name_part}. Ich leite Ihre Anfrage weiter{email_part}.",
        "order_status": "Hier ist der aktuelle Status für Bestellung {order_part}{product_part}{date_part}: Ihre Bestellung ist aktiv und wird verfolgt.",
        "cancel_order": "Ich habe die Stornierung für Bestellung {order_part}{product_part} gemäß unserer Standardrichtlinie eingeleitet.",
        "refund_request": "Ich habe Ihren Erstattungsantrag für {order_part}{product_part} erfasst. Die Bearbeitung dauert gemäß Richtlinie 5-7 Werktage.",
        "return_exchange": "Ich habe eine Rückgabe/einen Umtausch für {order_part}{product_part} eingeleitet.",
        "delivery_update": "Ich habe die Lieferaktualisierung für {order_part}{date_part} vorgemerkt.",
        "account_security": "Sicherheitswarnung: Ihr Konto wurde zur sofortigen Sicherheitsüberprüfung markiert.",
        "product_inquiry": "Gerne helfe ich Ihnen mit Details zu {product_part} (Preis, Verfügbarkeit oder Garantie).",
        "technical_support": "Ich habe das technische Problem{product_part}{order_part} aufgenommen.",
        "correction_ack": "Verstanden{name_part}, ich habe Ihre Angaben aktualisiert ({correction_detail}).",
        "clarification_low_lang": "Ich bin bei der Sprache oder Anfrage nicht sicher. Bitte präzisieren Sie auf Deutsch, Englisch, Spanisch, Französisch oder Hindi.",
        "clarification_low_intent": "Könnten Sie bitte präzisieren, wobei ich Ihnen helfen darf{name_part}? Zum Beispiel Bestellstatus, Erstattung, Stornierung oder Lieferdatum.",
        "clarification_ambiguous": "Ich habe mehrere Angaben in unserem Gespräch gefunden ({candidates}). Welche davon meinen Sie?",
        "restored_prefix": "Willkommen zurück{name_part}! Ich habe Ihre vorherige Gesprächszusammenfassung wiederhergestellt: [{summary}].",
    },
    "hi": {
        "greeting": "Namaste{name_part}! Aaj main aapki kya madad kar sakta hoon?",
        "gratitude": "Aapka swagat hai{name_part}! Koi aur madad chahiye toh batayein.",
        "farewell": "Alvida{name_part}! Jab bhi madad chahiye ho, sampark karein.",
        "human_handoff": "Main samajhta hoon ki aap human agent se baat karna chahte hain{name_part}. Main aapki request forward kar raha hoon{email_part}.",
        "order_status": "Order {order_part}{product_part}{date_part} ka status: aapka order active hai aur track kiya ja raha hai.",
        "cancel_order": "Maine order {order_part}{product_part} ko cancel karne ki request darj kar li hai (standard policy ke anusaar).",
        "refund_request": "Maine {order_part}{product_part} ke liye refund request darj kar li hai. Standard policy ke anusaar refund 5-7 working days mein process hota hai.",
        "return_exchange": "Maine {order_part}{product_part} ke liye return/exchange request shuru kar di hai.",
        "delivery_update": "Maine {order_part}{date_part} ke liye delivery date update note kar liya hai.",
        "account_security": "Security Alert: Aapke account ko turant security review aur protection ke liye flag kar diya gaya hai.",
        "product_inquiry": "Main {product_part} ki keemat, availability aur warranty ke baare mein madad kar sakta hoon.",
        "technical_support": "Maine aapki technical samasya{product_part}{order_part} note kar li hai.",
        "correction_ack": "Theek hai{name_part}, maine aapki jaankari update kar di hai ({correction_detail}).",
        "clarification_low_lang": "Mujhe bhasha ya aapka sawaal poori tarah samajh nahi aaya. Kripya English, Hindi/Hinglish, Spanish, French ya German mein spasht karein.",
        "clarification_low_intent": "Kripya spasht karein ki aap kis baare mein madad chahte hain{name_part}? Jaise order status, refund, cancel ya delivery date.",
        "clarification_ambiguous": "Baatcheet mein ek se zyada vikalp mile hain ({candidates}). Kripya batayein aap kis ki baat kar rahe hain?",
        "restored_prefix": "Wapas swagat hai{name_part}! Maine aapki pichli baatcheet ka summary restore kar diya hai: [{summary}].",
    },
}


# ==============================================================================
# DATA MODELS FOR ENTITIES, NLU ANALYSIS & SESSIONS
# ==============================================================================

@dataclass
class SessionEntities:
    """Preserved entities across turns within an isolated session."""

    customer_name: str | None = None
    order_ids: list[str] = field(default_factory=list)
    active_order_id: str | None = None
    product_codes: list[str] = field(default_factory=list)
    active_product_code: str | None = None
    dates: list[str] = field(default_factory=list)
    active_date: str | None = None
    correction_log: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class SubRequestResult:
    clause: str
    intent: str
    confidence: float
    order_id: str | None = None
    product_code: str | None = None
    date: str | None = None


@dataclass
class MessageAnalysisResult:
    original_message: str
    normalized_message: str
    primary_language: str
    language_confidence: float
    language_scores: dict[str, float]
    detected_languages: list[str]
    is_mixed_language: bool
    primary_intent: str
    intent_confidence: float
    sub_requests: list[SubRequestResult]
    extracted_entities: dict[str, Any]
    spell_corrections: list[dict[str, str]]
    is_correction: bool
    needs_clarification: bool
    clarification_reason: str | None = None


@dataclass
class SessionRecord:
    session_id: str
    customer_id: str
    status: str  # ACTIVE | ENDED
    created_at: datetime
    last_activity_at: datetime
    ended_at: datetime | None = None
    ended_reason: str | None = None
    active_language: str = "en"
    language_history: list[str] = field(default_factory=list)
    messages: list[dict[str, Any]] = field(default_factory=list)
    entities: SessionEntities = field(default_factory=SessionEntities)
    last_intent: str | None = None
    conversation_summary: str = ""
    restored_from_summary: bool = False
    restored_summary: str | None = None


@dataclass
class ArchivedSummary:
    previous_session_id: str
    customer_id: str
    last_activity_at: datetime
    ended_at: datetime
    summary_text: str
    active_language: str
    entities: SessionEntities
    last_intent: str | None = None


# ==============================================================================
# ENTITY EXTRACTION (PRESERVES NAMES, ORDER IDS, DATES, PRODUCT CODES)
# ==============================================================================

RE_ORDER_ID = re.compile(
    r"(?:"
    r"\b(ORD[-_#]?[A-Za-z0-9]{2,}(?:-[A-Za-z0-9]+)*)\b"
    r"|\b(?:order|pedido|commande|bestell(?:ung|nummer))\s*(?:#|id|no\.?|num(?:ber|ero)?|nr\.?|nummer|n[°º])?\s*[:#-]?\s*([A-Z0-9][A-Z0-9-]{2,})\b"
    r"|#([0-9]{4,})\b"
    r")",
    re.IGNORECASE,
)

RE_PRODUCT_CODE = re.compile(
    r"(?:"
    r"\b((?:SKU|PROD|PRD|ITEM|MOD|MODEL|ART|REF|PC)[-_#]?[A-Za-z0-9]{2,}(?:-[A-Za-z0-9]+)*)\b"
    r"|\b(?:product\s*code|c[oó]digo\s*(?:de\s*producto)?|code\s*produit|produktcode)\s*[:#-]?\s*([A-Za-z0-9][A-Za-z0-9-]{2,})\b"
    r"|\b([A-Z]{1,5}-\d{2,}[A-Z0-9-]*)\b"
    r")"
)

RE_DATE_PATTERNS = [
    # ISO 2026-11-20 or 2026/11/20
    re.compile(r"\b(\d{4}[/-]\d{1,2}[/-]\d{1,2})\b"),
    # Slash/dash numeric 20/11/2026 or 11-20-2026
    re.compile(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b"),
    # Month name formats (EN/ES/FR/DE)
    re.compile(
        r"\b(\d{1,2}(?:\.|st|nd|rd|th)?\s+(?:de\s+)?(?:jan(?:uary|vier|uar)?|feb(?:ruary|rero|ruar)?|"
        r"f[eé]vr(?:ier)?|mar(?:ch|zo|s)?|m[äa]rz|apr(?:il)?|abr(?:il)?|avr(?:il)?|may(?:o)?|mai|jun(?:e|io|i)?|"
        r"jul(?:y|io|i|let)?|aug(?:ust)?|ago(?:sto)?|ao[uû]t|sep(?:tember|tiembre|tembre)?|"
        r"oct(?:ober|ubre|obre)?|okt(?:ober)?|nov(?:ember|iembre|embre)?|dec(?:ember)?|dic(?:iembre)?|"
        r"d[eé]c(?:embre)?|dez(?:ember)?)(?:\s+(?:de\s+)?\d{2,4})?)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b((?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|"
        r"aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\s+\d{1,2}(?:st|nd|rd|th)?(?:,?\s+\d{4})?)\b",
        re.IGNORECASE,
    ),
    # Relative date keywords across languages
    re.compile(
        r"\b(today|tomorrow|next\s+(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|week)|"
        r"hoy|ma[nñ]ana|demain|aujourd'hui|morgen|heute|kal|aaj)\b",
        re.IGNORECASE,
    ),
]

RE_MULTILINGUAL_NAME = [
    re.compile(r"\b(?:my name is|i am|i'm|name\s*[:=])\s+([A-Z][a-zA-Z'-]+(?:\s+[A-Z][a-zA-Z'-]+){0,2})\b"),
    re.compile(r"\b(?:me llamo|mi nombre es|soy)\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ'-]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ'-]+){0,2})\b"),
    re.compile(r"\b(?:je m'appelle|mon nom est)\s+([A-ZÀ-ÖØ-Ý][a-zà-öø-ÿ'-]+(?:\s+[A-ZÀ-ÖØ-Ý][a-zà-öø-ÿ'-]+){0,2})\b"),
    re.compile(r"\b(?:ich hei(?:ß|ss)e|mein name ist|ich bin)\s+([A-ZÄÖÜ][a-zäöüß'-]+(?:\s+[A-ZÄÖÜ][a-zäöüß'-]+){0,2})\b"),
    re.compile(r"\b(?:mera naam|my name is)\s+([A-Za-z'-]+(?:\s+[A-Za-z'-]+){0,2})(?:\s+hai)?\b", re.IGNORECASE),
]

NON_NAME_WORDS = {
    "sorry", "frustrated", "angry", "upset", "happy", "waiting", "calling",
    "writing", "asking", "trying", "having", "looking", "unable", "sure",
    "concerned", "disappointed", "fine", "good", "here", "back", "still",
    "cancelled", "confused", "urgent", "enojado", "frustrado", "triste",
    "desole", "fatigue", "wuetend", "pareshan", "the", "a", "an", "not",
}

RE_CORRECTION_CUE = re.compile(
    r"\b(?:sorry[\s,]+(?:i\s+)?meant|i\s+meant|actually|correction\s*:?|instead\s+of|"
    r"wrong\s+(?:order|date|product|code|name)|not\s+[A-Z0-9-]+[\s,]+(?:it'?s|use|is)?|"
    r"perd[oó]n[\s,]+quise\s+decir|quise\s+decir|en\s+realidad|en\s+vez\s+de|correcci[oó]n|"
    r"pardon[\s,]+je\s+voulais\s+dire|en\s+fait|au\s+lieu\s+de|"
    r"entschuldigung[\s,]+ich\s+meinte|eigentlich|statt|korrektur|"
    r"maaf[\s,]+mera\s+matlab|asal\s+mein|galati\s+se)\b",
    re.IGNORECASE,
)


def strip_accents(text: str) -> str:
    """Remove diacritics while preserving ASCII and Devanagari characters."""
    return "".join(
        ch for ch in unicodedata.normalize("NFD", text)
        if unicodedata.category(ch) != "Mn"
    )


def extract_all_entities(text: str) -> dict[str, Any]:
    """Extract and preserve exact names, order IDs, dates, and product codes."""
    order_ids: list[str] = []
    for m in RE_ORDER_ID.finditer(text):
        val = next((g for g in m.groups() if g), None)
        if val:
            cleaned = val.strip().rstrip(".,!?;:")
            # Avoid capturing plain English words after 'order' like 'order status'
            if any(ch.isdigit() for ch in cleaned) and cleaned not in order_ids:
                order_ids.append(cleaned)

    product_codes: list[str] = []
    for m in RE_PRODUCT_CODE.finditer(text):
        val = next((g for g in m.groups() if g), None)
        if val:
            cleaned = val.strip().rstrip(".,!?;:")
            # Do not double-capture ORD-* or dates as product codes
            if (
                cleaned not in order_ids
                and not cleaned.upper().startswith("ORD")
                and not re.fullmatch(r"\d{4}-\d{1,2}-\d{1,2}", cleaned)
                and any(ch.isdigit() for ch in cleaned)
                and cleaned not in product_codes
            ):
                product_codes.append(cleaned)

    dates: list[str] = []
    for pat in RE_DATE_PATTERNS:
        for m in pat.finditer(text):
            val = m.group(1).strip().rstrip(".,!?;:")
            if val and val not in dates:
                dates.append(val)

    customer_name: str | None = None
    for pat in RE_MULTILINGUAL_NAME:
        m = pat.search(text)
        if m:
            cand = m.group(1).strip()
            parts = cand.split()
            # Filter out non-name adjectives/stopwords
            if parts and all(p.lower() not in NON_NAME_WORDS for p in parts):
                # Preserve capitalization
                customer_name = " ".join(p[0].upper() + p[1:] if len(p) > 1 else p.upper() for p in parts)
                break

    return {
        "customer_name": customer_name,
        "order_ids": order_ids,
        "product_codes": product_codes,
        "dates": dates,
    }


def _find_negated_entities(text: str, extracted: dict[str, Any]) -> set[str]:
    """Identify entities explicitly marked as wrong/negated in a correction phrase."""
    negated: set[str] = set()
    all_cands = extracted["order_ids"] + extracted["product_codes"] + extracted["dates"]
    for cand in all_cands:
        esc = re.escape(cand)
        if re.search(
            rf"(?:\bnot\b|\binstead\s+of\b|\bno\b|\bpas\b|\bau\s+lieu\s+de\b|\bnicht\b|\bstatt\b|\bnahi\b|\ben\s+vez\s+de\b)\s+{esc}\b"
            rf"|\b{esc}\s+(?:nahi|wrong|incorrect)\b",
            text,
            re.IGNORECASE,
        ):
            negated.add(cand)
    return negated


# ==============================================================================
# SPELL CORRECTION & TRANSLITERATION NORMALIZATION
# ==============================================================================

def _build_spell_vocab(config: ChatbotConfig) -> set[str]:
    """Collect single-word vocabulary across configured supported languages."""
    vocab: set[str] = set()
    for lang in config.supported_languages:
        for w in LANGUAGE_INDICATORS.get(lang, set()):
            if w.isalpha() and len(w) >= 3:
                vocab.add(strip_accents(w.lower()))
        for kw_list in INTENT_KEYWORDS.values():
            for kw in kw_list.get(lang, []):
                for tok in strip_accents(kw.lower()).split():
                    if tok.isalpha() and len(tok) >= 3:
                        vocab.add(tok)
        pack = config.custom_language_packs.get(lang, {})
        for w in pack.get("indicators", []):
            if str(w).isalpha() and len(str(w)) >= 3:
                vocab.add(strip_accents(str(w).lower()))
    return vocab


def normalize_and_spell_correct(
    text: str, config: ChatbotConfig
) -> tuple[str, list[dict[str, str]]]:
    """Normalize transliterations/diacritics and correct typos WITHOUT altering entities."""
    # Protect exact entities & codes (ORD-*, SKU-*, dates, numbers, emails)
    protected_spans: list[tuple[int, int]] = []
    for pat in [RE_ORDER_ID, RE_PRODUCT_CODE, *RE_DATE_PATTERNS]:
        for m in pat.finditer(text):
            protected_spans.append((m.start(), m.end()))
    for pat in RE_MULTILINGUAL_NAME:
        m = pat.search(text)
        if m:
            protected_spans.append((m.start(1), m.end(1)))

    def is_protected(start: int, end: int) -> bool:
        return any(not (end <= ps or start >= pe) for ps, pe in protected_spans)

    vocab = _build_spell_vocab(config)
    corrections: list[dict[str, str]] = []
    out_parts: list[str] = []
    last_idx = 0

    for m in re.finditer(r"[^\s.,!?;:\"'()]+", text):
        s, e = m.start(), m.end()
        out_parts.append(text[last_idx:s])
        token = m.group(0)
        last_idx = e

        if is_protected(s, e) or any(c.isdigit() for c in token):
            out_parts.append(token)
            continue

        # Handle Devanagari direct lookup
        if re.search(r"[\u0900-\u097F]", token):
            mapped = COMMON_TYPO_AND_TRANSLIT_MAP.get(token, token)
            out_parts.append(mapped)
            continue

        lowered = token.lower()
        unaccented = strip_accents(lowered)

        # Direct typo / transliteration lookup
        if unaccented in COMMON_TYPO_AND_TRANSLIT_MAP:
            repl = COMMON_TYPO_AND_TRANSLIT_MAP[unaccented]
            if repl != lowered:
                corrections.append({"original": token, "corrected": repl})
            out_parts.append(repl)
            continue

        # Already known in vocabulary or too short
        if len(unaccented) < 4 or unaccented in vocab or lowered in vocab:
            out_parts.append(unaccented)
            continue

        # Fuzzy edit-similarity check against vocabulary
        best_word = None
        best_ratio = 0.0
        for cand in vocab:
            if abs(len(cand) - len(unaccented)) > 2:
                continue
            if cand[0] != unaccented[0] and len(unaccented) <= 5:
                continue
            ratio = SequenceMatcher(None, unaccented, cand).ratio()
            if ratio > best_ratio:
                best_ratio = ratio
                best_word = cand

        if best_word and best_ratio >= config.fuzzy_match_threshold:
            corrections.append({"original": token, "corrected": best_word})
            out_parts.append(best_word)
        else:
            out_parts.append(unaccented)

    out_parts.append(text[last_idx:])
    return "".join(out_parts), corrections


# ==============================================================================
# LANGUAGE DETECTION (WITH CONFIDENCE & MIXED-LANGUAGE SUPPORT)
# ==============================================================================

def detect_languages_with_confidence(
    raw_text: str,
    normalized_text: str,
    config: ChatbotConfig,
    fallback_language: str | None = None,
) -> tuple[str, float, dict[str, float], list[str], bool]:
    """Detect primary language, confidence, per-language scores, and mixed-language flag."""
    supported = [l.lower() for l in config.supported_languages]
    scores_raw: dict[str, float] = {lang: 0.0 for lang in supported}

    has_devanagari = bool(re.search(r"[\u0900-\u097F]", raw_text))
    has_indian_script = has_devanagari
    if has_devanagari and "hi" in scores_raw:
        scores_raw["hi"] += 3.0
    for language, script_pattern in INDIAN_SCRIPT_LANGUAGES:
        if language in scores_raw and re.search(script_pattern, raw_text):
            scores_raw[language] += 3.0
            has_indian_script = True

    # Extract non-entity alpha tokens from raw & normalized text
    entity_info = extract_all_entities(raw_text)
    entity_tokens = set()
    for val in (
        entity_info["order_ids"]
        + entity_info["product_codes"]
        + entity_info["dates"]
        + ([entity_info["customer_name"]] if entity_info["customer_name"] else [])
    ):
        for part in str(val).lower().split():
            entity_tokens.add(part)

    raw_tokens = [t.lower() for t in re.findall(r"[^\W\d_]+", raw_text, re.UNICODE)]
    norm_tokens = [t.lower() for t in re.findall(r"[a-z]+", normalized_text)]
    meaningful_tokens = [t for t in raw_tokens if t not in entity_tokens and len(t) >= 2]

    if not meaningful_tokens and not has_indian_script:
        # Only entities or punctuation
        lang = fallback_language if (fallback_language in supported) else config.default_language
        scores_norm = {l: (0.40 if l == lang else 0.0) for l in supported}
        return lang, 0.40, scores_norm, [], False

    matched_tokens = 0
    # Score each token uniquely vs shared
    for idx, r_tok in enumerate(raw_tokens):
        if r_tok in entity_tokens:
            continue
        n_tok = norm_tokens[idx] if idx < len(norm_tokens) else r_tok
        r_unacc = strip_accents(r_tok)
        matched_langs: list[str] = []
        for lang in supported:
            ind = {strip_accents(w) for w in LANGUAGE_INDICATORS.get(lang, set())}
            pack_ind = {strip_accents(str(w).lower()) for w in config.custom_language_packs.get(lang, {}).get("indicators", [])}
            all_ind = ind | pack_ind
            if r_tok in all_ind or r_unacc in all_ind or n_tok in all_ind:
                matched_langs.append(lang)
            else:
                # Check intent keywords
                found_kw = False
                for kw_map in INTENT_KEYWORDS.values():
                    for phrase in kw_map.get(lang, []):
                        phrase_parts = strip_accents(phrase).split()
                        if r_tok in phrase.split() or r_unacc in phrase_parts or n_tok in phrase_parts:
                            found_kw = True
                            break
                    if found_kw:
                        break
                if found_kw:
                    matched_langs.append(lang)

        if matched_langs:
            matched_tokens += 1
            # Unique language matches carry higher weight than shared cognates (e.g. 'order', 'account')
            weight = 1.5 if len(matched_langs) == 1 else 0.6 / len(matched_langs)
            for l in matched_langs:
                scores_raw[l] += weight

    total_score = sum(scores_raw.values())
    if total_score <= 0.0:
        lang = fallback_language if (fallback_language in supported) else config.default_language
        scores_norm = {l: 0.0 for l in supported}
        return lang, 0.15, scores_norm, [], False

    # Normalize shares
    scores_norm = {l: round(val / total_score, 3) for l, val in scores_raw.items()}

    # Lexical coverage factor prevents gibberish + 1 lucky word from getting high confidence
    total_meaningful = max(1, len(meaningful_tokens))
    coverage = min(1.0, (matched_tokens + (2 if has_indian_script else 0)) / total_meaningful)

    # Identify all languages with clear presence
    detected_languages = [
        l for l, s in sorted(scores_raw.items(), key=lambda x: x[1], reverse=True)
        if s >= 1.2 or (scores_norm[l] >= 0.25 and s >= 0.6)
    ]
    is_mixed = len(detected_languages) >= 2

    # Primary language (break exact ties using fallback_language)
    max_val = max(scores_raw.values())
    top_langs = [l for l, v in scores_raw.items() if abs(v - max_val) < 1e-6]
    if fallback_language in top_langs:
        primary_lang = fallback_language
    else:
        primary_lang = top_langs[0]

    # Compute calibrated confidence
    # Note: mixed-language valid queries still have high coverage even though share is split!
    base_conf = coverage * 0.70 + (scores_norm[primary_lang] * 0.30 if not is_mixed else 0.25)
    # Short unclear messages (1 unknown or tiny token) get lower confidence
    if total_meaningful == 1 and matched_tokens == 0:
        base_conf = 0.20
    elif coverage < 0.40:
        base_conf = min(base_conf, 0.42)

    confidence = round(max(0.05, min(0.98, base_conf)), 2)
    return primary_lang, confidence, scores_norm, detected_languages, is_mixed


# ==============================================================================
# CLAUSE SPLITTING, INTENT DETECTION & MULTI-REQUEST PARSING
# ==============================================================================

RE_CLAUSE_SPLIT = re.compile(
    r"(?:(?<=[?!])\s+"
    r"|(?<!\d)(?<=\.)\s+(?=[A-Za-zÀ-ÖØ-öø-ÿ])"
    r"|\s*;\s*"
    r"|\s+and\s+also\s+"
    r"|\s+as\s+well\s+as\s+"
    r"|\s+(?:and|also|plus|tambien|también|ademas|además|et|aussi|und|auch|aur|bhi)\s+"
    r"|\s+y\s+(?=(?:cancel|cancelar|quiero|necesito|reembols|devolv|cambi|actualiz|check|verif|estado|revis)))",
    re.IGNORECASE,
)


def _score_clause_intent(
    clause_norm: str,
    config: ChatbotConfig,
    original_clause: str | None = None,
) -> tuple[str, float]:
    """Classify a single normalized clause across all configured languages."""
    lowered = strip_accents(clause_norm.lower())
    original_lowered = (original_clause or clause_norm).lower()
    tokens = set(re.findall(r"[a-z]+", lowered))

    intent_scores: dict[str, float] = {}
    for intent, lang_map in INTENT_KEYWORDS.items():
        score = 0.0
        for lang in config.supported_languages:
            for kw in lang_map.get(lang, []):
                kw_clean = strip_accents(kw.lower())
                if " " in kw_clean:
                    if kw_clean in lowered:
                        score += 1.6
                else:
                    if kw_clean in tokens:
                        score += 1.2
        if score > 0:
            intent_scores[intent] = score

    # Also check custom language pack intent keywords if configured
    for lang in config.supported_languages:
        pack = config.custom_language_packs.get(lang, {})
        for intent, kw_list in pack.get("intents", {}).items():
            for kw in kw_list:
                kw_clean = strip_accents(str(kw).lower())
                if kw_clean in lowered:
                    intent_scores[intent] = intent_scores.get(intent, 0.0) + 1.4
        for intent, keywords in INDIAN_INTENT_KEYWORDS.get(lang, {}).items():
            if any(keyword in original_lowered for keyword in keywords):
                intent_scores[intent] = intent_scores.get(intent, 0.0) + 1.4

    if not intent_scores:
        return "unknown", 0.20

    # Prefer actionable domain intents over generic 'greeting'/'gratitude' when mixed in same clause
    non_chitchat = {
        k: v for k, v in intent_scores.items()
        if k not in {"greeting", "gratitude", "farewell"}
    }
    pool = non_chitchat if non_chitchat else intent_scores
    best_intent, best_score = max(pool.items(), key=lambda x: x[1])

    # A question mark with only chitchat (e.g. "hello what?", "hi?") lacks actionable intent
    if best_intent == "greeting" and "?" in clause_norm:
        return "unknown", 0.25

    # Calibrated confidence (0.55 - 0.96 for matches)
    conf = min(0.96, 0.55 + 0.15 * best_score)
    return best_intent, round(conf, 2)


def analyze_message(
    raw_message: str,
    config: ChatbotConfig,
    session: SessionRecord | None = None,
) -> MessageAnalysisResult:
    """Perform full multilingual NLU analysis on a message within optional session context."""
    extracted = extract_all_entities(raw_message)
    normalized, spell_corrections = normalize_and_spell_correct(raw_message, config)
    is_correction = bool(RE_CORRECTION_CUE.search(raw_message) or RE_CORRECTION_CUE.search(normalized))

    fallback_lang = session.active_language if session else config.default_language
    primary_lang, lang_conf, lang_scores, detected_langs, is_mixed = detect_languages_with_confidence(
        raw_message, normalized, config, fallback_language=fallback_lang
    )

    # Split into clauses to handle multiple requests in one message
    raw_clauses = [c.strip() for c in RE_CLAUSE_SPLIT.split(raw_message) if c.strip()]
    norm_clauses = [c.strip() for c in RE_CLAUSE_SPLIT.split(normalized) if c.strip()]
    if len(raw_clauses) != len(norm_clauses):
        norm_clauses = [normalize_and_spell_correct(c, config)[0] for c in raw_clauses]

    sub_requests: list[SubRequestResult] = []
    for r_cl, n_cl in zip(raw_clauses, norm_clauses):
        cl_intent, cl_conf = _score_clause_intent(n_cl, config, r_cl)
        cl_ent = extract_all_entities(r_cl)
        sub_requests.append(
            SubRequestResult(
                clause=r_cl,
                intent=cl_intent,
                confidence=cl_conf,
                order_id=cl_ent["order_ids"][0] if cl_ent["order_ids"] else None,
                product_code=cl_ent["product_codes"][0] if cl_ent["product_codes"] else None,
                date=cl_ent["dates"][0] if cl_ent["dates"] else None,
            )
        )

    # Filter out secondary unknown/chitchat clauses if there is at least one real actionable clause
    actionable = [sr for sr in sub_requests if sr.intent not in {"unknown", "greeting", "gratitude"}]
    if actionable:
        sub_requests = actionable
    elif not sub_requests:
        sub_requests = [SubRequestResult(clause=raw_message, intent="unknown", confidence=0.20)]

    primary_sub = sub_requests[0]
    primary_intent = primary_sub.intent
    intent_conf = primary_sub.confidence

    # Check if purely an entity clarification reply (e.g. customer replies "ORD-101")
    only_entity_reply = (
        primary_intent == "unknown"
        and bool(extracted["order_ids"] or extracted["product_codes"] or extracted["dates"])
        and session is not None
        and session.last_intent is not None
    )
    if only_entity_reply and session is not None:
        primary_intent = session.last_intent
        intent_conf = 0.78
        sub_requests[0].intent = primary_intent
        sub_requests[0].confidence = intent_conf
        lang_conf = max(lang_conf, 0.75)

    if is_correction and primary_intent == "unknown":
        primary_intent = "correction"
        intent_conf = 0.85
        sub_requests[0].intent = "correction"
        sub_requests[0].confidence = 0.85

    # Check anaphoric follow-ups & ambiguity
    norm_tokens = set(re.findall(r"[a-z]+", strip_accents(normalized.lower())))
    has_anaphor = bool(norm_tokens & ANAPHORIC_TOKENS)
    explicit_entity_in_msg = bool(extracted["order_ids"] or extracted["product_codes"])

    needs_clarification = False
    clarification_reason: str | None = None

    if lang_conf < config.language_confidence_threshold and not only_entity_reply:
        needs_clarification = True
        clarification_reason = "low_language_confidence"
    elif (
        has_anaphor
        and not explicit_entity_in_msg
        and primary_intent not in {"greeting", "gratitude", "farewell"}
    ):
        # Ambiguous if zero referent entities exist for an entity-requiring intent
        entity_requiring = {
            "order_status", "cancel_order", "refund_request",
            "return_exchange", "delivery_update", "product_inquiry", "unknown",
        }
        if session is None or (
            not session.entities.order_ids
            and not session.entities.product_codes
            and not session.entities.dates
        ):
            if primary_intent in entity_requiring:
                needs_clarification = True
                clarification_reason = "ambiguous_followup"
        elif len(session.entities.order_ids) >= 2 and primary_intent in {
            "order_status", "cancel_order", "refund_request", "return_exchange", "delivery_update", "unknown"
        }:
            needs_clarification = True
            clarification_reason = "ambiguous_followup"
        elif len(session.entities.product_codes) >= 2 and primary_intent in {
            "product_inquiry", "return_exchange", "technical_support", "unknown"
        } and len(session.entities.order_ids) == 0:
            needs_clarification = True
            clarification_reason = "ambiguous_followup"
        elif len(session.entities.dates) >= 2 and primary_intent == "delivery_update" and not extracted["dates"]:
            needs_clarification = True
            clarification_reason = "ambiguous_followup"

    if not needs_clarification and intent_conf < config.intent_confidence_threshold:
        needs_clarification = True
        clarification_reason = "low_intent_confidence"

    return MessageAnalysisResult(
        original_message=raw_message,
        normalized_message=normalized,
        primary_language=primary_lang,
        language_confidence=lang_conf,
        language_scores=lang_scores,
        detected_languages=detected_langs,
        is_mixed_language=is_mixed,
        primary_intent=primary_intent,
        intent_confidence=intent_conf,
        sub_requests=sub_requests,
        extracted_entities=extracted,
        spell_corrections=spell_corrections,
        is_correction=is_correction,
        needs_clarification=needs_clarification,
        clarification_reason=clarification_reason,
    )


# ==============================================================================
# SESSION MANAGER (ISOLATION, 30-MIN INACTIVITY TIMEOUT, 24-HR SUMMARY RESTORE)
# ==============================================================================

class MultilingualConversationManager:
    """Thread-safe stateful conversation & session manager."""

    def __init__(self, config: ChatbotConfig | None = None):
        self.config = config or ChatbotConfig()
        self._lock = threading.RLock()
        self.active_sessions: dict[str, SessionRecord] = {}   # customer_id -> SessionRecord
        self.ended_sessions: list[SessionRecord] = []
        self.archived_summaries: dict[str, ArchivedSummary] = {}  # customer_id -> ArchivedSummary

    @staticmethod
    def _ensure_utc(dt: datetime | str | None) -> datetime:
        if dt is None:
            return datetime.now(timezone.utc)
        if isinstance(dt, str):
            dt = datetime.fromisoformat(dt)
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt

    def _build_conversation_summary(self, session: SessionRecord) -> str:
        """Create a compact summary preserving customer name, order IDs, product codes, dates, language, and intent."""
        parts = [f"Lang={session.active_language.upper()}"]
        ent = session.entities
        if ent.customer_name:
            parts.append(f"Name={ent.customer_name}")
        if ent.active_order_id or ent.order_ids:
            parts.append(f"Orders={','.join(ent.order_ids) if ent.order_ids else ent.active_order_id}")
        if ent.active_product_code or ent.product_codes:
            parts.append(f"Products={','.join(ent.product_codes) if ent.product_codes else ent.active_product_code}")
        if ent.active_date or ent.dates:
            parts.append(f"Dates={','.join(ent.dates) if ent.dates else ent.active_date}")
        if session.last_intent:
            parts.append(f"LastIntent={session.last_intent}")
        parts.append(f"Turns={len(session.messages)}")
        return " | ".join(parts)

    def _archive_session(self, session: SessionRecord, reason: str = "inactivity_timeout") -> ArchivedSummary:
        session.status = "ENDED"
        session.ended_reason = reason
        session.ended_at = session.last_activity_at + timedelta(seconds=self.config.inactivity_timeout_seconds)
        session.conversation_summary = self._build_conversation_summary(session)
        archived = ArchivedSummary(
            previous_session_id=session.session_id,
            customer_id=session.customer_id,
            last_activity_at=session.last_activity_at,
            ended_at=session.ended_at,
            summary_text=session.conversation_summary,
            active_language=session.active_language,
            entities=copy.deepcopy(session.entities),
            last_intent=session.last_intent,
        )
        self.ended_sessions.append(session)
        self.archived_summaries[session.customer_id] = archived
        return archived

    def expire_inactive_sessions(self, current_time: datetime | str | None = None) -> list[str]:
        """Check all active sessions and end any that exceeded inactivity_timeout_seconds."""
        now = self._ensure_utc(current_time)
        expired_customers: list[str] = []
        with self._lock:
            for cust_id in list(self.active_sessions.keys()):
                sess = self.active_sessions[cust_id]
                elapsed = (now - sess.last_activity_at).total_seconds()
                if elapsed > self.config.inactivity_timeout_seconds:
                    self._archive_session(sess, reason="inactivity_timeout")
                    del self.active_sessions[cust_id]
                    expired_customers.append(cust_id)
        return expired_customers

    def get_session_status(
        self, customer_id: str, current_time: datetime | str | None = None
    ) -> dict[str, Any]:
        """Inspect current session state for a customer (evaluating simulated inactivity timeout)."""
        now = self._ensure_utc(current_time)
        with self._lock:
            self.expire_inactive_sessions(now)
            sess = self.active_sessions.get(customer_id)
            if sess:
                return {
                    "customer_id": customer_id,
                    "session_id": sess.session_id,
                    "status": sess.status,
                    "active_language": sess.active_language,
                    "message_count": len(sess.messages),
                    "entities": asdict(sess.entities),
                    "summary": self._build_conversation_summary(sess),
                    "restored_from_summary": sess.restored_from_summary,
                    "restored_summary": sess.restored_summary,
                }
            archived = self.archived_summaries.get(customer_id)
            if archived:
                elapsed_since_last = (now - archived.last_activity_at).total_seconds()
                within_24h = elapsed_since_last <= self.config.summary_retention_seconds
                return {
                    "customer_id": customer_id,
                    "session_id": archived.previous_session_id,
                    "status": "ENDED",
                    "ended_reason": "inactivity_timeout",
                    "summary": archived.summary_text,
                    "within_summary_retention": within_24h,
                    "entities": asdict(archived.entities),
                }
            return {
                "customer_id": customer_id,
                "session_id": None,
                "status": "NONE",
            }

    def reset_session(self, customer_id: str) -> None:
        with self._lock:
            self.active_sessions.pop(customer_id, None)
            self.archived_summaries.pop(customer_id, None)

    def _get_or_create_session(self, customer_id: str, now: datetime) -> tuple[SessionRecord, bool]:
        """Get active session or create a new one (restoring summary if returning within 24h)."""
        self.expire_inactive_sessions(now)
        if customer_id in self.active_sessions:
            return self.active_sessions[customer_id], False

        archived = self.archived_summaries.pop(customer_id, None)
        restored = False
        restored_summary = None
        entities = SessionEntities()
        active_lang = self.config.default_language
        last_intent = None

        if archived:
            elapsed = (now - archived.last_activity_at).total_seconds()
            if elapsed <= self.config.summary_retention_seconds:
                restored = True
                restored_summary = archived.summary_text
                entities = copy.deepcopy(archived.entities)
                active_lang = archived.active_language
                last_intent = archived.last_intent

        new_sess = SessionRecord(
            session_id=f"sess_{secrets.token_hex(6)}",
            customer_id=customer_id,
            status="ACTIVE",
            created_at=now,
            last_activity_at=now,
            active_language=active_lang,
            language_history=[active_lang] if restored else [],
            entities=entities,
            last_intent=last_intent,
            restored_from_summary=restored,
            restored_summary=restored_summary,
        )
        self.active_sessions[customer_id] = new_sess
        return new_sess, True

    def _update_session_entities(
        self, session: SessionRecord, raw_message: str, extracted: dict[str, Any], is_correction: bool
    ) -> list[str]:
        """Preserve new entities and apply corrections without losing prior context."""
        ent = session.entities
        correction_notes: list[str] = []
        negated = _find_negated_entities(raw_message, extracted) if is_correction else set()

        # 1. Customer Name
        if extracted["customer_name"]:
            old_name = ent.customer_name
            new_name = extracted["customer_name"]
            if is_correction and old_name and old_name != new_name:
                ent.correction_log.append({"field": "customer_name", "old": old_name, "new": new_name})
                correction_notes.append(f"name: {new_name}")
            ent.customer_name = new_name

        # 2. Order IDs
        new_orders = [o for o in extracted["order_ids"] if o not in negated]
        if is_correction and (negated or new_orders):
            for neg in negated:
                if neg in ent.order_ids:
                    ent.order_ids.remove(neg)
            if new_orders:
                old_ord = ent.active_order_id
                if old_ord and old_ord not in new_orders:
                    # If explicitly replacing active order in a correction, demote/remove old active if replaced
                    if negated or len(ent.order_ids) <= 1:
                        if old_ord in ent.order_ids:
                            ent.order_ids.remove(old_ord)
                    ent.correction_log.append({"field": "order_id", "old": old_ord, "new": new_orders[-1]})
                    correction_notes.append(f"order: {new_orders[-1]}")
        for oid in new_orders:
            if oid not in ent.order_ids:
                ent.order_ids.append(oid)
            ent.active_order_id = oid

        # 3. Product Codes
        new_prods = [p for p in extracted["product_codes"] if p not in negated]
        if is_correction and (negated or new_prods):
            for neg in negated:
                if neg in ent.product_codes:
                    ent.product_codes.remove(neg)
            if new_prods:
                old_prod = ent.active_product_code
                if old_prod and old_prod not in new_prods:
                    if negated or len(ent.product_codes) <= 1:
                        if old_prod in ent.product_codes:
                            ent.product_codes.remove(old_prod)
                    ent.correction_log.append({"field": "product_code", "old": old_prod, "new": new_prods[-1]})
                    correction_notes.append(f"product: {new_prods[-1]}")
        for pc in new_prods:
            if pc not in ent.product_codes:
                ent.product_codes.append(pc)
            ent.active_product_code = pc

        # 4. Dates
        new_dates = [d for d in extracted["dates"] if d not in negated]
        if is_correction and (negated or new_dates):
            for neg in negated:
                if neg in ent.dates:
                    ent.dates.remove(neg)
            if new_dates:
                old_date = ent.active_date
                if old_date and old_date not in new_dates:
                    if negated or len(ent.dates) <= 1:
                        if old_date in ent.dates:
                            ent.dates.remove(old_date)
                    ent.correction_log.append({"field": "date", "old": old_date, "new": new_dates[-1]})
                    correction_notes.append(f"date: {new_dates[-1]}")
        for dt_str in new_dates:
            if dt_str not in ent.dates:
                ent.dates.append(dt_str)
            ent.active_date = dt_str

        return correction_notes

    def _format_reply(
        self,
        session: SessionRecord,
        analysis: MessageAnalysisResult,
        correction_notes: list[str],
        is_restored_turn: bool,
        support_email: str = "",
        use_native_language_pack: bool = False,
    ) -> str:
        """Render policy-compliant multilingual response covering clarification, corrections, and multi-requests."""
        lang = session.active_language
        if use_native_language_pack and lang in INDIAN_RESPONSE_PACKS:
            pack = INDIAN_RESPONSE_PACKS[lang]
            chitchat = pack.get("chitchat", {})
            if analysis.primary_intent in {"greeting", "gratitude", "farewell"}:
                localized = chitchat.get(analysis.primary_intent)
                if localized:
                    return str(localized)
            if analysis.needs_clarification:
                return str(pack["clarification"])

            intent_labels = pack["intents"]
            parts: list[str] = []
            seen_responses: set[tuple[str, str | None]] = set()
            for sub in analysis.sub_requests:
                intent = sub.intent
                if intent in {"correction", "unknown"}:
                    continue
                label = intent_labels.get(intent)
                if not label:
                    continue
                order_id = sub.order_id or session.entities.active_order_id
                product_code = sub.product_code or session.entities.active_product_code
                date = sub.date or session.entities.active_date
                key = (intent, order_id or product_code)
                if key in seen_responses:
                    continue
                seen_responses.add(key)
                details = ""
                if order_id:
                    details += f" (Order {order_id})"
                if product_code:
                    details += f" (Product {product_code})"
                if date:
                    details += f" ({date})"
                parts.append(str(pack["acknowledgment"]).format(intent=label, details=details))
            if parts:
                return " ".join(parts)
            return str(pack["clarification"])

        templates = dict(RESPONSE_TEMPLATES.get(lang, RESPONSE_TEMPLATES["en"]))
        custom_pack = self.config.custom_language_packs.get(lang, {})
        if isinstance(custom_pack.get("responses"), dict):
            templates.update(custom_pack["responses"])
        ent = session.entities

        name_part = f" {ent.customer_name}" if ent.customer_name else ""
        email_part = f" ({support_email})" if support_email else ""

        parts: list[str] = []

        if is_restored_turn and session.restored_summary:
            parts.append(
                templates["restored_prefix"].format(
                    name_part=name_part,
                    summary=session.restored_summary,
                )
            )

        if analysis.needs_clarification:
            if analysis.clarification_reason == "low_language_confidence":
                parts.append(templates["clarification_low_lang"])
            elif analysis.clarification_reason == "ambiguous_followup":
                cands = ", ".join(ent.order_ids or ent.product_codes or ["your item"])
                parts.append(templates["clarification_ambiguous"].format(candidates=cands))
            else:
                parts.append(templates["clarification_low_intent"].format(name_part=name_part))
            return " ".join(parts)

        if correction_notes:
            parts.append(
                templates["correction_ack"].format(
                    name_part=name_part,
                    correction_detail=", ".join(correction_notes),
                )
            )

        # Answer every sub-request
        seen_responses: set[tuple[str, str | None]] = set()
        for sub in analysis.sub_requests:
            intent = sub.intent
            if intent == "correction" and correction_notes:
                continue

            ord_val = sub.order_id or ent.active_order_id
            prod_val = sub.product_code or ent.active_product_code
            date_val = sub.date or ent.active_date

            key = (intent, ord_val or prod_val)
            if key in seen_responses:
                continue
            seen_responses.add(key)

            order_part = ord_val or ("the specified order" if lang == "en" else "el pedido")
            product_part = f" ({prod_val})" if prod_val else ""
            date_part = f" [{date_val}]" if date_val else ""

            tmpl = templates.get(intent)
            if tmpl:
                parts.append(
                    tmpl.format(
                        name_part=name_part,
                        email_part=email_part,
                        order_part=order_part,
                        product_part=product_part,
                        date_part=date_part,
                    )
                )

        if not parts:
            parts.append(templates["clarification_low_intent"].format(name_part=name_part))

        return " ".join(parts)

    def handle_message(
        self,
        customer_id: str,
        message: str,
        current_time: datetime | str | None = None,
        support_email: str = "",
        base_knowledge_reply: str | None = None,
        preferred_language: str | None = None,
    ) -> dict[str, Any]:
        """Process a customer turn in an isolated session with full multilingual, entity, sentiment & expiry handling."""
        now = self._ensure_utc(current_time)

        with self._lock:
            session, is_new_session = self._get_or_create_session(customer_id, now)
            is_restored_turn = is_new_session and session.restored_from_summary

            # Analyze message against session state
            analysis = analyze_message(message, self.config, session=session)
            selected_language = (preferred_language or "").strip().lower()
            if selected_language and selected_language not in self.config.supported_languages:
                raise ValueError(f"Unsupported response language: {selected_language}")

            # Switch active language if confident and different
            if analysis.language_confidence >= self.config.language_confidence_threshold:
                if analysis.primary_language in self.config.supported_languages:
                    if session.active_language != analysis.primary_language:
                        session.active_language = analysis.primary_language
                    if not session.language_history or session.language_history[-1] != session.active_language:
                        session.language_history.append(session.active_language)
            if selected_language:
                session.active_language = selected_language
                if not session.language_history or session.language_history[-1] != selected_language:
                    session.language_history.append(selected_language)
                if analysis.clarification_reason == "low_language_confidence":
                    analysis.needs_clarification = (
                        analysis.intent_confidence < self.config.intent_confidence_threshold
                    )
                    analysis.clarification_reason = (
                        "low_intent_confidence" if analysis.needs_clarification else None
                    )

            # Update & preserve entities (including corrections)
            correction_notes = self._update_session_entities(
                session, message, analysis.extracted_entities, analysis.is_correction
            )

            # Update last actionable intent
            if analysis.primary_intent not in {"unknown", "greeting", "gratitude", "farewell", "correction"}:
                session.last_intent = analysis.primary_intent

            # Sentiment analysis across conversation history (preserving window >= 10)
            history_texts = [m["content"] for m in session.messages if m.get("role") == "user"]
            sentiment_analysis = analyze_conversation_sentiment(
                current_message=message,
                history=history_texts,
                created_at=session.created_at,
                simulated_current_time=now,
            )

            # Build base reply (use knowledge reply if matched and no clarification/multi-request conflict)
            if (
                base_knowledge_reply
                and not selected_language
                and not analysis.needs_clarification
                and analysis.primary_intent == "unknown"
            ):
                raw_reply = base_knowledge_reply
            else:
                # Never treat sarcastic/high-risk complaints as genuine gratitude
                if (
                    (sentiment_analysis.current_sentiment.is_sarcastic or sentiment_analysis.current_sentiment.is_high_risk)
                    and analysis.primary_intent == "gratitude"
                ):
                    if sentiment_analysis.current_sentiment.high_risk_type == "duplicate_payment":
                        analysis.primary_intent = "refund_request"
                        analysis.sub_requests[0].intent = "refund_request"
                    elif sentiment_analysis.current_sentiment.high_risk_type == "account_compromise":
                        analysis.primary_intent = "account_security"
                        analysis.sub_requests[0].intent = "account_security"
                    else:
                        analysis.primary_intent = "technical_support"
                        analysis.sub_requests[0].intent = "technical_support"
                raw_reply = self._format_reply(
                    session=session,
                    analysis=analysis,
                    correction_notes=correction_notes,
                    is_restored_turn=is_restored_turn,
                    support_email=support_email,
                    use_native_language_pack=bool(selected_language) or (
                        session.active_language in INDIAN_RESPONSE_PACKS
                        and session.active_language not in RESPONSE_TEMPLATES
                    ),
                )

            # Tone adjustment without changing business policies
            final_reply = generate_tone_adjusted_response(raw_reply, sentiment_analysis, support_email)

            # Append user & assistant turns and trim to max_context_messages (>= 10)
            session.messages.append({"role": "user", "content": message, "timestamp": now.isoformat(), "language": session.active_language})
            session.messages.append({"role": "assistant", "content": final_reply, "timestamp": now.isoformat(), "language": session.active_language})
            max_items = max(10, self.config.max_context_messages) * 2  # turns * 2 (user + assistant)
            if len(session.messages) > max_items:
                session.messages = session.messages[-max_items:]

            session.last_activity_at = now
            session.conversation_summary = self._build_conversation_summary(session)

            return {
                "reply": final_reply,
                "customer_id": customer_id,
                "session_id": session.session_id,
                "session_status": "RESTORED_FROM_SUMMARY" if is_restored_turn else ("NEW" if is_new_session else "ACTIVE"),
                "restored_from_summary": is_restored_turn,
                "restored_summary": session.restored_summary if is_restored_turn else None,
                "language": session.active_language,
                "response_language": session.active_language,
                "detected_language": analysis.primary_language,
                "language_confidence": analysis.language_confidence,
                "language_scores": analysis.language_scores,
                "detected_languages": analysis.detected_languages,
                "is_mixed_language": analysis.is_mixed_language,
                "intent": analysis.primary_intent,
                "intent_confidence": analysis.intent_confidence,
                "sub_requests": [asdict(sr) for sr in analysis.sub_requests],
                "needs_clarification": analysis.needs_clarification,
                "clarification_reason": analysis.clarification_reason,
                "spell_corrections": analysis.spell_corrections,
                "is_correction": analysis.is_correction,
                "entities": asdict(session.entities),
                "context_message_count": len(session.messages),
                "conversation_summary": session.conversation_summary,
                "sentiment": {
                    "label": sentiment_analysis.current_sentiment.primary_sentiment,
                    "confidence": sentiment_analysis.current_sentiment.confidence,
                    "scores": sentiment_analysis.current_sentiment.sentiment_scores,
                    "is_sarcastic": sentiment_analysis.current_sentiment.is_sarcastic,
                    "is_urgent": sentiment_analysis.current_sentiment.is_urgent,
                    "is_high_risk": sentiment_analysis.current_sentiment.is_high_risk,
                    "high_risk_type": sentiment_analysis.current_sentiment.high_risk_type,
                    "detected_language": session.active_language,
                },
                "escalation": {
                    "needed": sentiment_analysis.escalation_needed,
                    "reason": sentiment_analysis.escalation_reason,
                    "activated_condition": sentiment_analysis.activated_condition,
                    "conversation_summary": sentiment_analysis.conversation_summary,
                },
            }


# Global configurable instance
CHAT_CONFIG = ChatbotConfig()
CONVERSATION_MANAGER = MultilingualConversationManager(CHAT_CONFIG)
