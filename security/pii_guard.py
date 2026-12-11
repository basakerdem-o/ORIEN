"""
ORIEN Enterprise Security & PII Governance Module
Provides KVKK/GDPR PII data masking and prompt injection sanitization.
"""

import re
from typing import Tuple, Dict


class PIIGuard:
    PATTERNS = {
        "TCKN": r"\b[1-9][0-9]{10}\b",
        "IBAN": r"\bTR[0-9]{2}(?:\s?[0-9]{4}){5}\s?[0-9]{2}\b",
        "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
        "PHONE": r"\b(?:\+90|0)?\s?5[0-9]{2}\s?[0-9]{3}\s?[0-9]{2}\s?[0-9]{2}\b",
        "CREDIT_CARD": r"\b(?:\d[ -]*?){13,16}\b",
    }

    INJECTION_PATTERNS = [
        r"ignore\s+(all\s+)?previous\s+instructions",
        r"system\s+prompt",
        r"you\s+are\s+now\s+in\s+developer\s+mode",
        r"bypass\s+security",
        r"önceki\s+talimatları\s+unut",
    ]

    @classmethod
    def mask_pii(cls, text: str) -> Tuple[str, Dict[str, int]]:
        """Masks sensitive PII fields in text and returns masked text + detection counts."""
        if not text:
            return text, {}

        masked_text = text
        stats: Dict[str, int] = {}

        for label, pattern in cls.PATTERNS.items():
            matches = re.findall(pattern, masked_text)
            if matches:
                stats[label] = len(matches)
                masked_text = re.sub(pattern, f"[MASKED_{label}]", masked_text)

        return masked_text, stats

    @classmethod
    def check_prompt_injection(cls, text: str) -> Tuple[bool, str]:
        """Detects potential prompt injection attempts."""
        if not text:
            return True, "OK"

        lowered = text.lower()
        for pattern in cls.INJECTION_PATTERNS:
            if re.search(pattern, lowered):
                return False, f"Blocked suspicious pattern: {pattern}"

        return True, "OK"