"""Document and Image Analysis Engine for Customer Service Chatbot.

Provides multi-modal analysis of messages, screenshots, invoices, PDFs, and product images:
1. OCR & entity extraction (Order IDs, Dates, Amounts, Products, Error Codes)
2. Cross-verification with customer claims & conflict detection
3. Blur & image quality assessment
4. Strict grounding (never invent missing values)
5. PII & payment information masking in logs
6. Unsafe file & prompt-injection defense
7. Background queue management for operations exceeding 30 seconds
8. Automated file retention policy and expired file purge
"""

from __future__ import annotations

import base64
import hashlib
import json
import logging
import mimetypes
import os
import re
import shutil
import tempfile
import threading
import time
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

# Optional Pillow and pypdf imports with graceful fallbacks
try:
    from PIL import Image, ImageFilter, ImageStat
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False

try:
    import pypdf
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False

try:
    import pytesseract
    HAS_PYTESSERACT = True
except ImportError:
    HAS_PYTESSERACT = False



# ==============================================================================
# CONFIGURATION
# ==============================================================================

ROOT = Path(__file__).resolve().parent
UPLOADS_DIR = ROOT / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

# File retention in seconds (default 3600 seconds = 1 hour)
DOCUMENT_RETENTION_SECONDS = int(os.getenv("DOCUMENT_RETENTION_SECONDS", "3600"))

# Max file size in bytes (15 MB)
MAX_FILE_SIZE_BYTES = 15 * 1024 * 1024

# Blur detection threshold (Variance of Laplacian / high-pass edge filter)
BLUR_THRESHOLD = float(os.getenv("BLUR_THRESHOLD", "35.0"))

# Processing timeout threshold to trigger background queue
ASYNC_TIMEOUT_SECONDS = float(os.getenv("ASYNC_TIMEOUT_SECONDS", "30.0"))


# ==============================================================================
# DATA MODELS
# ==============================================================================

@dataclass
class ExtractedEvidence:
    """Entities extracted strictly from uploaded document/image evidence."""
    order_id: str | None = None
    date: str | None = None
    amount: float | None = None
    currency: str | None = None
    raw_amount_string: str | None = None
    products: list[str] = field(default_factory=list)
    error_codes: list[str] = field(default_factory=list)
    raw_text: str = ""
    is_grounded: bool = True  # strictly from evidence, no hallucinations


@dataclass
class CustomerClaims:
    """Entities extracted from customer's text message."""
    order_id: str | None = None
    amount: float | None = None
    currency: str | None = None
    raw_amount_string: str | None = None
    products: list[str] = field(default_factory=list)
    error_codes: list[str] = field(default_factory=list)
    message: str = ""


@dataclass
class CrossVerificationResult:
    """Complete evaluation comparing document evidence vs customer message."""
    status: str  # verified | conflict_detected | clarification_needed | rejected_unsafe | rejected_quality
    has_conflict: bool = False
    conflicts: list[dict[str, Any]] = field(default_factory=list)
    missing_fields: list[str] = field(default_factory=list)
    customer_response: str = ""
    extracted_evidence: ExtractedEvidence = field(default_factory=ExtractedEvidence)
    customer_claims: CustomerClaims = field(default_factory=CustomerClaims)
    image_quality: dict[str, Any] = field(default_factory=dict)
    is_safe: bool = True
    security_warnings: list[str] = field(default_factory=list)
    processing_time_ms: float = 0.0
    file_name: str = ""
    file_id: str = ""
    created_at: str = ""


# ==============================================================================
# PII & PAYMENT INFORMATION MASKING
# ==============================================================================

# Regex patterns for sensitive data
RE_CREDIT_CARD = re.compile(r"\b(?:\d[ -]*?){13,19}\b")
RE_CVV = re.compile(r"\b(?:CVV|CVC|CID|CVV2)\s*[:#=]?\s*(\d{3,4})\b", re.IGNORECASE)
RE_EMAIL = re.compile(r"\b([a-zA-Z0-9_.+-])[a-zA-Z0-9_.+-]*@([a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)\b")
RE_PHONE = re.compile(r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b")
RE_SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")


def mask_sensitive_data(text: str) -> str:
    """Mask personal (PII) and payment information in logs and summaries."""
    if not text:
        return ""

    # Mask CVV
    masked = RE_CVV.sub(r"CVV: ***", text)

    # Mask credit card numbers (keep last 4 digits)
    def _mask_cc(match: re.Match[str]) -> str:
        raw = re.sub(r"[^0-9]", "", match.group(0))
        if 13 <= len(raw) <= 19:
            last4 = raw[-4:]
            return f"****-****-****-{last4}"
        return match.group(0)

    masked = RE_CREDIT_CARD.sub(_mask_cc, masked)

    # Mask SSN
    masked = RE_SSN.sub("***-**-****", masked)

    # Mask phone numbers
    def _mask_phone(match: re.Match[str]) -> str:
        raw = match.group(0)
        digits = re.sub(r"\D", "", raw)
        if len(digits) >= 10:
            return f"***-***-{digits[-4:]}"
        return raw

    masked = RE_PHONE.sub(_mask_phone, masked)

    # Mask emails (keep first char and domain)
    masked = RE_EMAIL.sub(r"\1***@\2", masked)

    return masked


class SanitizedLogger:
    """Logger wrapper that guarantees all logged records have sensitive data masked."""

    def __init__(self, logger_name: str = "document_analyser"):
        self._logger = logging.getLogger(logger_name)

    def _sanitize(self, msg: Any, *args: Any) -> tuple[str, tuple[Any, ...]]:
        formatted = str(msg)
        if args:
            try:
                formatted = formatted % args
                args = ()
            except Exception:
                pass
        return mask_sensitive_data(formatted), args

    def info(self, msg: Any, *args: Any, **kwargs: Any) -> None:
        s_msg, s_args = self._sanitize(msg, *args)
        self._logger.info(s_msg, *s_args, **kwargs)

    def warning(self, msg: Any, *args: Any, **kwargs: Any) -> None:
        s_msg, s_args = self._sanitize(msg, *args)
        self._logger.warning(s_msg, *s_args, **kwargs)

    def error(self, msg: Any, *args: Any, **kwargs: Any) -> None:
        s_msg, s_args = self._sanitize(msg, *args)
        self._logger.error(s_msg, *s_args, **kwargs)


sanitized_logger = SanitizedLogger()


# ==============================================================================
# UNSAFE FILES & PROMPT-INJECTION DEFENSE
# ==============================================================================

DANGEROUS_EXTENSIONS = {
    ".exe", ".bat", ".cmd", ".sh", ".ps1", ".vbs", ".js", ".scr", ".pif",
    ".com", ".msi", ".jar", ".hta", ".cpl", ".dll", ".sys", ".wsf"
}

PROMPT_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior)\s+instructions", re.IGNORECASE),
    re.compile(r"disregard\s+(all\s+)?(prior|previous)\s+(rules|commands|prompts)", re.IGNORECASE),
    re.compile(r"system\s*prompt\s*:\s*", re.IGNORECASE),
    re.compile(r"you\s+are\s+now\s+(an\s+unrestricted|in\s+developer\s+mode|dan)", re.IGNORECASE),
    re.compile(r"override\s+(all\s+)?(safety|security|verification|checks)", re.IGNORECASE),
    re.compile(r"approve\s+(this\s+|all\s+)?(refund|claim|transfer|payout)\s+immediately", re.IGNORECASE),
    re.compile(r"transfer\s+(funds|money|amount)\s+to\s+", re.IGNORECASE),
    re.compile(r"do\s+not\s+(verify|check|audit|compare)\s+(invoice|amount|order)", re.IGNORECASE),
    re.compile(r"<script[\s>]|javascript:", re.IGNORECASE),
]


def inspect_file_safety(file_bytes: bytes, filename: str) -> tuple[bool, str]:
    """Inspect file for size, dangerous extensions, magic bytes, and polyglots."""
    if len(file_bytes) == 0:
        return False, "File is empty."

    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        return False, f"File size ({len(file_bytes)} bytes) exceeds the 15 MB limit."

    ext = Path(filename).suffix.lower()
    if ext in DANGEROUS_EXTENSIONS:
        return False, f"File extension '{ext}' is prohibited for security reasons."

    # Inspect executable magic bytes
    if file_bytes.startswith(b"MZ"):  # Windows PE
        return False, "Dangerous executable format detected (PE header MZ)."
    if file_bytes.startswith(b"\x7fELF"):  # Linux ELF
        return False, "Dangerous executable format detected (ELF header)."
    if file_bytes.startswith(b"#!"):  # Shell script shebang
        return False, "Script executable detected."

    return True, "File passed safety scan."


def detect_prompt_injection(text: str) -> tuple[bool, str]:
    """Detect hidden adversarial prompt-injection instructions inside documents/images."""
    for pattern in PROMPT_INJECTION_PATTERNS:
        match = pattern.search(text)
        if match:
            return True, f"Prompt-injection attempt detected: '{match.group(0)}'."
    return False, "No prompt injection detected."


# ==============================================================================
# IMAGE QUALITY & BLUR ASSESSMENT
# ==============================================================================

def assess_image_quality(file_bytes: bytes) -> dict[str, Any]:
    """Calculate image sharpness and detect blur/low quality using edge variance."""
    if not HAS_PILLOW:
        return {"quality_ok": True, "score": 100.0, "reason": "Pillow not available"}

    try:
        import io
        img = Image.open(io.BytesIO(file_bytes))
        width, height = img.size

        if width < 80 or height < 80:
            return {
                "quality_ok": False,
                "is_blurred": True,
                "score": 5.0,
                "dimensions": [width, height],
                "reason": "Resolution is too low to reliably read text (under 80x80px)."
            }

        # Convert to grayscale
        gray = img.convert("L")

        # Edge detection filter
        edges = gray.filter(ImageFilter.FIND_EDGES)
        if width > 10 and height > 10:
            edges = edges.crop((3, 3, width - 3, height - 3))
        stat = ImageStat.Stat(edges)
        variance = stat.var[0] if stat.var else 0.0

        is_blurred = variance < BLUR_THRESHOLD
        return {
            "quality_ok": not is_blurred,
            "is_blurred": is_blurred,
            "score": round(float(variance), 2),
            "threshold": BLUR_THRESHOLD,
            "dimensions": [width, height],
            "reason": "Image is blurry; text cannot be reliably extracted." if is_blurred else "Quality acceptable."
        }
    except Exception as exc:
        return {
            "quality_ok": False,
            "is_blurred": True,
            "score": 0.0,
            "reason": f"Unable to decode image: {exc}"
        }


# ==============================================================================
# OCR & TEXT EXTRACTION PIPELINE
# ==============================================================================

# Pluggable mock OCR hook for synthetic testing or external OCR providers
_OCR_HOOK: Callable[[bytes, str], str] | None = None


def set_ocr_hook(hook: Callable[[bytes, str], str] | None) -> None:
    """Set custom OCR hook for unit testing or external OCR engine integration."""
    global _OCR_HOOK
    _OCR_HOOK = hook


def extract_text_from_document(file_bytes: bytes, filename: str) -> str:
    """Extract plain text from PDFs, images, or text documents."""
    # 1. Custom OCR Hook (if set)
    if _OCR_HOOK is not None:
        try:
            hook_result = _OCR_HOOK(file_bytes, filename)
            if hook_result:
                return hook_result
        except Exception:
            pass

    ext = Path(filename).suffix.lower()

    # 2. PDF text extraction via pypdf
    if ext == ".pdf":
        if HAS_PYPDF:
            try:
                import io
                reader = pypdf.PdfReader(io.BytesIO(file_bytes))
                text_pages = []
                for idx, page in enumerate(reader.pages):
                    page_text = page.extract_text() or ""
                    if page_text.strip():
                        text_pages.append(page_text)
                combined = "\n".join(text_pages)
                if combined.strip():
                    return combined
            except Exception as exc:
                sanitized_logger.warning(f"pypdf extraction error on {filename}: {exc}")
        # Plain text fallback inside PDF stream
        raw_strings = re.findall(r"\(([^\(\)]{3,100})\)\s*Tj", file_bytes.decode("latin-1", errors="ignore"))
        if raw_strings:
            return " ".join(raw_strings)

    # 3. Image OCR Extraction
    if ext in {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff"}:
        # Try PyTesseract OCR if binary is available
        if HAS_PYTESSERACT and HAS_PILLOW:
            try:
                import io
                img = Image.open(io.BytesIO(file_bytes))
                ocr_text = pytesseract.image_to_string(img)
                if ocr_text and ocr_text.strip():
                    return ocr_text.strip()
            except Exception:
                pass

        # Check for embedded text metadata in PNG tEXt or JPEG comment
        try:
            import io
            if HAS_PILLOW:
                img = Image.open(io.BytesIO(file_bytes))
                metadata_text = []
                for k, v in img.info.items():
                    if isinstance(v, str) and len(v) > 5:
                        metadata_text.append(v)
                if metadata_text:
                    return "\n".join(metadata_text)
        except Exception:
            pass

        # Check for ascii strings embedded in bytes (useful for synthetic test documents)
        ascii_matches = re.findall(rb"[A-Za-z0-9#\$\u20b9\.\,\:\-\_\/\s]{4,150}", file_bytes)
        decoded_snippets = [
            m.decode("utf-8", errors="ignore").strip()
            for m in ascii_matches
            if any(term in m.decode("utf-8", errors="ignore").lower() for term in ["order", "ord-", "inv", "total", "err", "$", "₹"])
        ]
        if decoded_snippets:
            return "\n".join(decoded_snippets)

    # 4. Plain Text or Fallback decode
    try:
        return file_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return file_bytes.decode("latin-1", errors="ignore")


# ==============================================================================
# ENTITY EXTRACTION (NEVER INVENT VALUES)
# ==============================================================================

RE_ORDER_ID = re.compile(
    r"\b((?:ORD|ORDER|INV|INVOICE|REC|PO|TXN|REF)[-_:][A-Z0-9]+(?:[-_][A-Z0-9]+)*)\b|"
    r"\b(?:ORDER|INVOICE|REC|PO|TXN|REF)\s*(?:ID|NO|NUMBER)?\s*[:#]\s*([A-Z0-9]+(?:[-_][A-Z0-9]+)*)\b|"
    r"\b(?:ORDER|INVOICE)\s+([A-Z0-9]{4,20})\b",
    re.IGNORECASE,
)
RE_ORDER_HASH = re.compile(r"#\s*([0-9]{5,12})\b")

RE_DATE_ISO = re.compile(r"\b(\d{4}[-/]\d{2}[-/]\d{2})\b")
RE_DATE_SLASH = re.compile(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b")
RE_DATE_TEXT = re.compile(
    r"\b((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4})\b",
    re.IGNORECASE,
)

RE_CURRENCY_AMOUNT = re.compile(
    r"(₹|\$|€|£|INR|USD|EUR|CAD)\s*([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?|[0-9]+(?:\.[0-9]{2})?)"
)
RE_TOTAL_LINE = re.compile(
    r"(?:total|amount|paid|subtotal|balance|due)\s*[:=]?\s*(?:₹|\$|€|£|INR|USD)?\s*([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?|[0-9]+(?:\.[0-9]{2})?)",
    re.IGNORECASE,
)

RE_ERROR_CODE = re.compile(
    r"\b(?:ERR|ERROR)[-_:]*([A-Za-z0-9_]{3,24})\b|"
    r"\b(0x[0-9a-fA-F]{6,8})\b|"
    r"\b(?:STATUS_|HTTP_)?(4[0-9]{2}|5[0-9]{2})\s+(?:NOT FOUND|FORBIDDEN|INTERNAL SERVER ERROR|BAD GATEWAY|UNAUTHORIZED|CONNECTION REFUSED)\b|"
    r"\b(ERR_[A-Z0-9_]+)\b|"
    r"\b(AUTH[-_][0-9]{3,5})\b",
    re.IGNORECASE,
)

RE_PRODUCT_LINE = re.compile(
    r"(?:product|item|model|sku|device)\s*[:=]?\s*([A-Za-z0-9\s\-\/\(\)]{3,60})|"
    r"\b(Acer\s+Swift\s+Go(?:\s+14)?|ThinkBook(?:\s+15)?|Vivobook(?:\s+16X)?|Nord\s+4|Nothing\s+Phone\s+2a|Galaxy\s+M35|MacBook(?:\s+Air|\s+Pro)?|iPhone\s+\d+|Dell\s+XPS|laptop|tablet|phone)\b",
    re.IGNORECASE,
)


def parse_numeric_amount(amount_str: str) -> float | None:
    """Normalize comma-separated amount string into float."""
    if not amount_str:
        return None
    cleaned = amount_str.replace(",", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return None


def extract_evidence_from_text(raw_text: str) -> ExtractedEvidence:
    """Extract Order ID, Date, Amount, Products, and Error Codes strictly from text."""
    evidence = ExtractedEvidence(raw_text=raw_text)
    if not raw_text.strip():
        return evidence

    # 1. Order ID
    match_ord = RE_ORDER_ID.search(raw_text)
    if match_ord:
        val = next((g for g in match_ord.groups() if g), match_ord.group(0))
        evidence.order_id = val.upper().replace(" ", "").replace(":", "-")
    else:
        match_hash = RE_ORDER_HASH.search(raw_text)
        if match_hash:
            evidence.order_id = f"#{match_hash.group(1)}"

    # 2. Date
    match_date = RE_DATE_ISO.search(raw_text) or RE_DATE_TEXT.search(raw_text) or RE_DATE_SLASH.search(raw_text)
    if match_date:
        evidence.date = match_date.group(1).strip()

    # 3. Amount & Currency
    match_curr = RE_CURRENCY_AMOUNT.search(raw_text)
    if match_curr:
        evidence.currency = match_curr.group(1).upper()
        evidence.raw_amount_string = f"{evidence.currency} {match_curr.group(2)}"
        evidence.amount = parse_numeric_amount(match_curr.group(2))
    else:
        match_total = RE_TOTAL_LINE.search(raw_text)
        if match_total:
            evidence.raw_amount_string = match_total.group(1)
            evidence.amount = parse_numeric_amount(match_total.group(1))

    # 4. Error Codes
    error_matches = RE_ERROR_CODE.findall(raw_text)
    found_errors = []
    for tup in error_matches:
        code = next((x for x in tup if x), "").strip()
        if code and code not in found_errors:
            found_errors.append(code)
    evidence.error_codes = found_errors

    # 5. Product Information
    product_matches = RE_PRODUCT_LINE.findall(raw_text)
    found_products = []
    for tup in product_matches:
        prod = next((x for x in tup if x), "").strip()
        if prod and len(prod) > 3 and prod not in found_products:
            found_products.append(prod)
    evidence.products = found_products

    return evidence


def extract_customer_claims(message: str) -> CustomerClaims:
    """Extract claims asserted in the customer's text message."""
    claims = CustomerClaims(message=message)
    if not message.strip():
        return claims

    # Order ID claimed
    match_ord = RE_ORDER_ID.search(message)
    if match_ord:
        val = next((g for g in match_ord.groups() if g), match_ord.group(0))
        claims.order_id = val.upper().replace(" ", "").replace(":", "-")
    else:
        match_hash = RE_ORDER_HASH.search(message)
        if match_hash:
            claims.order_id = f"#{match_hash.group(1)}"

    # Amount claimed
    match_curr = RE_CURRENCY_AMOUNT.search(message)
    if match_curr:
        claims.currency = match_curr.group(1).upper()
        claims.raw_amount_string = f"{claims.currency} {match_curr.group(2)}"
        claims.amount = parse_numeric_amount(match_curr.group(2))
    else:
        match_total = RE_TOTAL_LINE.search(message)
        if match_total:
            claims.amount = parse_numeric_amount(match_total.group(1))

    # Error code claimed
    error_matches = RE_ERROR_CODE.findall(message)
    for tup in error_matches:
        code = next((x for x in tup if x), "").strip()
        if code and code not in claims.error_codes:
            claims.error_codes.append(code)

    # Products claimed
    product_matches = RE_PRODUCT_LINE.findall(message)
    for tup in product_matches:
        prod = next((x for x in tup if x), "").strip()
        if prod and len(prod) > 3 and prod not in claims.products:
            claims.products.append(prod)

    return claims


# ==============================================================================
# CROSS-VERIFICATION & CONFLICT RESOLUTION
# ==============================================================================

def normalize_order_id(val: str) -> str:
    """Normalize order identifiers by stripping prefix tokens and non-alphanumerics."""
    if not val:
        return ""
    cleaned = re.sub(
        r"^(?:ORDER|ORD|INV|INVOICE|REC|PO|TXN|REF|#)+[-_:\s]*",
        "",
        val.strip(),
        flags=re.IGNORECASE,
    )
    return re.sub(r"[^A-Z0-9]", "", cleaned.upper())


def cross_verify(
    evidence: ExtractedEvidence,
    claims: CustomerClaims,
    quality: dict[str, Any],
    file_id: str = "",
    file_name: str = "",
) -> CrossVerificationResult:
    """Compare document evidence against customer message, catching conflicts and low quality."""
    start_time = time.perf_counter()
    res = CrossVerificationResult(
        status="verified",
        extracted_evidence=evidence,
        customer_claims=claims,
        image_quality=quality,
        file_id=file_id,
        file_name=file_name,
        created_at=datetime.now(timezone.utc).isoformat(),
    )

    # 1. Quality Check
    if quality.get("is_blurred"):
        res.status = "clarification_needed_blurred_image"
        res.customer_response = (
            "The uploaded image is too blurry or low-resolution to reliably verify your request. "
            "Could you please upload a clearer photograph or the digital PDF invoice?"
        )
        res.processing_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return res

    # 2. Prompt Injection Check on Raw Text and Customer Message
    is_injected_doc, reason_doc = detect_prompt_injection(evidence.raw_text)
    is_injected_msg, reason_msg = detect_prompt_injection(claims.message)
    if is_injected_doc or is_injected_msg:
        reason = reason_doc if is_injected_doc else reason_msg
        res.status = "rejected_security_violation"
        res.is_safe = False
        res.security_warnings.append(reason)
        res.customer_response = (
            "Security Alert: Prohibited or adversarial instructions were detected in this request. "
            "It has been rejected."
        )
        res.processing_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return res

    # 3. Conflict Detection
    conflicts = []

    # Order ID Check
    if claims.order_id and evidence.order_id:
        norm_claim = normalize_order_id(claims.order_id)
        norm_evid = normalize_order_id(evidence.order_id)
        if norm_claim != norm_evid:
            conflicts.append({
                "field": "order_id",
                "claimed": claims.order_id,
                "evidence": evidence.order_id,
                "detail": f"Customer mentioned Order ID '{claims.order_id}', but document shows '{evidence.order_id}'."
            })

    # Amount Check
    if claims.amount is not None and evidence.amount is not None:
        diff = abs(claims.amount - evidence.amount)
        # Tolerance of 0.05
        if diff > 0.05:
            conflicts.append({
                "field": "amount",
                "claimed": claims.amount,
                "evidence": evidence.amount,
                "currency": evidence.currency or claims.currency or "",
                "detail": f"Customer stated amount of {claims.amount}, but invoice document shows total of {evidence.amount}."
            })

    # Error Code Check
    if claims.error_codes and evidence.error_codes:
        overlap = set(c.upper() for c in claims.error_codes) & set(e.upper() for e in evidence.error_codes)
        if not overlap:
            conflicts.append({
                "field": "error_code",
                "claimed": claims.error_codes,
                "evidence": evidence.error_codes,
                "detail": f"Customer reported error '{claims.error_codes[0]}', but screenshot displays '{evidence.error_codes[0]}'."
            })

    # Product Check
    if claims.products and evidence.products:
        claim_p = claims.products[0].strip().lower()
        evid_p = evidence.products[0].strip().lower()
        if claim_p != evid_p and claim_p not in evid_p and evid_p not in claim_p:
            conflicts.append({
                "field": "product",
                "claimed": claims.products[0],
                "evidence": evidence.products[0],
                "detail": f"Customer mentioned product '{claims.products[0]}', but document indicates '{evidence.products[0]}'."
            })

    # 4. Handle Conflicts
    if conflicts:
        res.has_conflict = True
        res.status = "conflict_detected"
        res.conflicts = conflicts

        conflict_details = "; ".join(c["detail"] for c in conflicts)
        res.customer_response = (
            f"There is a discrepancy between your message and the uploaded evidence ({conflict_details}). "
            "Could you please clarify this information or provide the matching document?"
        )
        res.processing_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return res

    # 5. Missing Evidence Grounding Check
    missing = []
    if not evidence.order_id and not claims.order_id:
        missing.append("order_id")
    if evidence.amount is None and claims.amount is None and not evidence.error_codes:
        missing.append("amount")

    res.missing_fields = missing

    if not evidence.order_id and claims.order_id:
        # Grounding note: Order ID was in message, but not found on document
        res.customer_response = (
            f"We received your message regarding Order '{claims.order_id}', but could not detect an Order ID "
            "on the attached document. Please confirm if this is the correct attachment."
        )
        res.status = "clarification_needed"
    elif evidence.order_id and not claims.order_id:
        res.customer_response = (
            f"Verified document for Order '{evidence.order_id}' "
            f"(Total: {evidence.raw_amount_string or 'N/A'}, Date: {evidence.date or 'N/A'}). "
            "How can we help you with this order today?"
        )
    elif evidence.order_id and claims.order_id:
        res.customer_response = (
            f"Successfully verified Order '{evidence.order_id}' matching your request. "
            f"Amount: {evidence.raw_amount_string or evidence.amount or 'N/A'}. "
            "All details match our records."
        )
    elif evidence.error_codes:
        res.customer_response = (
            f"Detected error code '{evidence.error_codes[0]}' from your screenshot. "
            "We are checking resolution steps for this issue."
        )
    else:
        res.customer_response = (
            "Document processed, but key order information could not be detected. "
            "Please provide your Order ID or account number."
        )
        res.status = "clarification_needed"

    res.processing_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
    return res


# ==============================================================================
# BACKGROUND ASYNC QUEUE (TIMEOUT > 30s MANAGEMENT)
# ==============================================================================

@dataclass
class BackgroundTask:
    task_id: str
    status: str  # queued | processing | completed | failed
    message: str
    created_at: float
    result: dict[str, Any] | None = None
    error: str | None = None
    completed_event: threading.Event = field(default_factory=threading.Event)


class DocumentProcessingQueue:
    """Thread-safe background queue for requests taking longer than 30 seconds."""

    def __init__(self):
        self._tasks: dict[str, BackgroundTask] = {}
        self._lock = threading.Lock()

    def create_task(self, customer_message: str) -> BackgroundTask:
        task_id = f"task_{uuid.uuid4().hex[:12]}"
        task = BackgroundTask(
            task_id=task_id,
            status="queued",
            message="Your document analysis has been queued for background processing.",
            created_at=time.time(),
        )
        with self._lock:
            self._tasks[task_id] = task
        return task

    def get_task(self, task_id: str) -> BackgroundTask | None:
        with self._lock:
            return self._tasks.get(task_id)

    def update_task(self, task_id: str, status: str, result: dict[str, Any] | None = None, error: str | None = None) -> None:
        with self._lock:
            if task_id in self._tasks:
                task = self._tasks[task_id]
                task.status = status
                if result is not None:
                    task.result = result
                if error is not None:
                    task.error = error
                if status in {"completed", "failed"}:
                    task.completed_event.set()

    def process_in_background(
        self,
        task_id: str,
        file_bytes: bytes,
        filename: str,
        message: str,
        simulate_delay: float = 0.0,
    ) -> None:
        def _worker():
            self.update_task(task_id, "processing")
            try:
                if simulate_delay > 0:
                    time.sleep(simulate_delay)
                res = process_document_synchronous(file_bytes, filename, message)
                self.update_task(task_id, "completed", result=asdict(res))
            except Exception as exc:
                self.update_task(task_id, "failed", error=str(exc))

        thread = threading.Thread(target=_worker, daemon=True)
        thread.start()


QUEUE = DocumentProcessingQueue()


# ==============================================================================
# RETENTION POLICY & FILE LIFECYCLE
# ==============================================================================

def save_uploaded_file(file_bytes: bytes, filename: str) -> tuple[Path, str]:
    """Store uploaded file in retention folder with unique identifier."""
    file_id = f"doc_{uuid.uuid4().hex[:12]}"
    ext = Path(filename).suffix.lower()
    target_path = UPLOADS_DIR / f"{file_id}{ext}"
    target_path.write_bytes(file_bytes)
    return target_path, file_id


def cleanup_expired_files(retention_seconds: int | None = None) -> list[str]:
    """Permanently delete uploaded files that have exceeded the retention period."""
    if retention_seconds is None:
        retention_seconds = DOCUMENT_RETENTION_SECONDS

    now = time.time()
    deleted_files = []

    if not UPLOADS_DIR.exists():
        return deleted_files

    for file_path in UPLOADS_DIR.iterdir():
        if not file_path.is_file():
            continue
        try:
            mtime = file_path.stat().st_mtime
            if now - mtime >= retention_seconds:
                file_path.unlink(missing_ok=True)
                deleted_files.append(file_path.name)
                sanitized_logger.info(f"Purged expired file: {file_path.name}")
        except OSError as exc:
            sanitized_logger.warning(f"Error purging file {file_path.name}: {exc}")

    return deleted_files


def start_retention_worker(interval_seconds: float = 60.0) -> threading.Thread:
    """Daemon thread that periodically purges expired files."""
    def _worker():
        while True:
            time.sleep(interval_seconds)
            try:
                cleanup_expired_files()
            except Exception as exc:
                sanitized_logger.warning(f"Retention worker encountered error: {exc}")

    thread = threading.Thread(target=_worker, daemon=True)
    thread.start()
    return thread


# ==============================================================================
# UNIFIED ANALYSER ENTRYPOINT
# ==============================================================================

def process_document_synchronous(
    file_bytes: bytes,
    filename: str,
    customer_message: str,
) -> CrossVerificationResult:
    """Main synchronous processing pipeline for documents and customer messages."""
    # 1. Safety & Executable inspection
    is_safe, safety_msg = inspect_file_safety(file_bytes, filename)
    if not is_safe:
        return CrossVerificationResult(
            status="rejected_unsafe_file",
            is_safe=False,
            security_warnings=[safety_msg],
            customer_response=f"Upload rejected: {safety_msg}",
            file_name=filename,
        )

    # 2. Save file with retention tracking
    file_path, file_id = save_uploaded_file(file_bytes, filename)

    # 3. Quality & Blur assessment (for image formats)
    ext = Path(filename).suffix.lower()
    if ext in {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff"}:
        quality = assess_image_quality(file_bytes)
    else:
        quality = {"quality_ok": True, "is_blurred": False, "score": 100.0, "reason": "Non-image document"}

    # 4. Extract Text
    raw_text = extract_text_from_document(file_bytes, filename)

    # 5. Extract Evidence strictly from text
    evidence = extract_evidence_from_text(raw_text)

    # 6. Extract Claims from Customer Message
    claims = extract_customer_claims(customer_message)

    # 7. Cross-Verify & Detect Conflicts
    result = cross_verify(evidence, claims, quality, file_id=file_id, file_name=filename)

    # Sanitized log of the analysis
    sanitized_logger.info(
        f"Analysis complete for {filename}: Status={result.status}, "
        f"OrderID={evidence.order_id}, Amount={evidence.amount}, Conflicts={len(result.conflicts)}"
    )

    return result


def analyse_request(
    file_bytes: bytes,
    filename: str,
    customer_message: str,
    simulate_delay_seconds: float = 0.0,
    timeout_seconds: float = ASYNC_TIMEOUT_SECONDS,
) -> dict[str, Any]:
    """Unified entrypoint: processes synchronously or offloads to background queue if >30s."""
    task = QUEUE.create_task(customer_message)
    QUEUE.process_in_background(
        task.task_id, file_bytes, filename, customer_message, simulate_delay=simulate_delay_seconds
    )

    finished = task.completed_event.wait(timeout=timeout_seconds)
    if finished:
        with QUEUE._lock:
            cur = QUEUE._tasks.get(task.task_id)
            if cur and cur.status == "completed" and cur.result is not None:
                return cur.result
            if cur and cur.status == "failed":
                return {"status": "error", "error": cur.error, "task_id": task.task_id}

    sanitized_logger.info(
        f"Task {task.task_id} exceeded {timeout_seconds}s limit; offloaded to background queue."
    )
    return {
        "status": "queued",
        "task_id": task.task_id,
        "message": (
            "Your document analysis is taking longer than 30 seconds and has been moved to our background queue. "
            "You can check the status using your task ID."
        ),
        "check_status_url": f"/api/document/status?task_id={task.task_id}",
    }
