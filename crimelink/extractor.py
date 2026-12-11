"""Hybrid Regex + Contextual Entity Extraction & Normalization Pipeline."""

from __future__ import annotations

import re
from typing import Dict, List, Any, Set


PHONE_REGEX = re.compile(r"(?:\+91[\s\-]?|0)?([6-9]\d{4}[\s\-]?\d{5})\b")
UPI_REGEX = re.compile(
    r"\b([a-zA-Z0-9._\-]{2,40}@(?:okaxis|okhdfcbank|okicici|oksbi|ybl|ibl|axl|paytm|upi|apl|icici|sbi|hdfcbank|kotak|fbl|indus))\b",
    re.IGNORECASE,
)
IFSC_REGEX = re.compile(r"\b([A-Z]{4}0[A-Z0-9]{6})\b")
# Match 9-18 digit numbers near bank/account context cues
ACCOUNT_CONTEXT_REGEX = re.compile(
    r"(?:account(?:\s*no\.?|\s*number)?|a/c(?:\s*no\.?)?|acct|beneficiary|remit(?:ted)?\s*to)\s*[:#\-]?\s*(\d{9,18})\b",
    re.IGNORECASE,
)
URL_REGEX = re.compile(
    r"\b((?:https?://)?[a-zA-Z0-9\-]+(?:\.[a-zA-Z0-9\-]+)*\.(?:in|co\.in|com|org|xyz|top|net|info)(?:/[^\s,.)]*)?)\b",
    re.IGNORECASE,
)
AMOUNT_REGEX = re.compile(r"(?:Rs\.?|INR|₹)\s*([\d,]+)", re.IGNORECASE)

MODUS_CUES = [
    "CBI", "TRAI", "Customs", "FedEx", "Narcotics", "Enforcement", "SEBI",
    "IPO", "KYC", "AnyDesk", "Telegram", "WhatsApp", "APK", "digital arrest",
    "escrow", "loan", "recovery", "tax fee", "block trading",
]

EMAIL_FALSE_DOMAINS = {"gmail.com", "yahoo.com", "outlook.com", "hotmail.com"}


def normalize_phone(raw: str) -> str:
    digits = re.sub(r"\D", "", raw)
    if len(digits) >= 10:
        digits = digits[-10:]
    return f"PHONE:+91{digits}"


def extract_entities(complaint: Dict[str, Any]) -> Dict[str, Any]:
    """Extract normalized forensic entities and modus cues from a complaint."""
    text = complaint.get("narrative", "") or ""
    entities: List[Dict[str, str]] = []
    seen_ids: Set[str] = set()

    def add_entity(kind: str, raw_val: str, canonical: str) -> None:
        if canonical not in seen_ids:
            seen_ids.add(canonical)
            entities.append({"kind": kind, "value": raw_val, "canonical_id": canonical})

    # Structured portal metadata (if present)
    if complaint.get("structured_phone"):
        sp = str(complaint["structured_phone"])
        canon = normalize_phone(sp)
        add_entity("PHONE", canon.replace("PHONE:", ""), canon)

    if complaint.get("structured_upi"):
        su = str(complaint["structured_upi"]).strip().lower()
        add_entity("UPI", su, f"UPI:{su}")

    # 1. Phone numbers from unstructured narrative
    phone_digit_strings: Set[str] = set()
    for m in PHONE_REGEX.finditer(text):
        digits = re.sub(r"\D", "", m.group(1))
        if len(digits) == 10:
            phone_digit_strings.add(digits)
            canon = f"PHONE:+91{digits}"
            add_entity("PHONE", f"+91{digits}", canon)

    # 2. UPI IDs
    for m in UPI_REGEX.finditer(text):
        upi_val = m.group(1).strip().lower()
        add_entity("UPI", upi_val, f"UPI:{upi_val}")

    # 3. IFSC codes
    for m in IFSC_REGEX.finditer(text):
        ifsc_val = m.group(1).strip().upper()
        add_entity("IFSC", ifsc_val, f"IFSC:{ifsc_val}")

    # 4. Bank account numbers (excluding already detected 10-digit phones)
    for m in ACCOUNT_CONTEXT_REGEX.finditer(text):
        acct = m.group(1).strip()
        if acct not in phone_digit_strings:
            add_entity("BANK_ACCOUNT", acct, f"BANK_ACCOUNT:{acct}")

    # 5. Suspicious Domains / URLs
    for m in URL_REGEX.finditer(text):
        url_val = m.group(1).strip().lower().rstrip(".,;")
        # Strip protocol and path to normalize to root domain
        domain = re.sub(r"^https?://", "", url_val).split("/")[0]
        if domain in EMAIL_FALSE_DOMAINS or "@" in url_val:
            continue
        # Ignore common abbreviations that match pattern accidentally
        if domain.startswith("rs.") or len(domain) < 5:
            continue
        add_entity("DOMAIN", domain, f"DOMAIN:{domain}")

    # 6. Contextual Modus Operandi Cues
    lower_text = text.lower()
    cues = [cue for cue in MODUS_CUES if cue.lower() in lower_text]

    # 7. Amount fallback
    amount_inr = complaint.get("amount_inr")
    if not amount_inr:
        amt_match = AMOUNT_REGEX.search(text)
        if amt_match:
            try:
                amount_inr = int(amt_match.group(1).replace(",", ""))
            except ValueError:
                amount_inr = 0
        else:
            amount_inr = 0

    return {
        "complaint_id": complaint["complaint_id"],
        "entities": entities,
        "cues": cues,
        "amount_inr": int(amount_inr),
    }


def mask_identifiers(text: str) -> str:
    """Mask out concrete identifiers so script similarity measures linguistic modus operandi."""
    masked = PHONE_REGEX.sub(" <PHONE> ", text)
    masked = UPI_REGEX.sub(" <UPI> ", masked)
    masked = IFSC_REGEX.sub(" <IFSC> ", masked)
    masked = ACCOUNT_CONTEXT_REGEX.sub(" <ACCOUNT> ", masked)
    masked = URL_REGEX.sub(" <URL> ", masked)
    masked = AMOUNT_REGEX.sub(" <AMOUNT> ", masked)
    return masked
