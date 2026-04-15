"""Input guardrails — PII masking, prompt injection detection."""
import re

# PII patterns
PII_PATTERNS = {
    "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
    "phone_au": r'\b(?:\+61|0)[2-478](?:[ -]?\d){8}\b',
    "credit_card": r'\b(?:\d{4}[-\s]?){3}\d{4}\b',
    "abn": r'\b\d{2}\s?\d{3}\s?\d{3}\s?\d{3}\b',
}

# Injection patterns
INJECTION_PATTERNS = [
    r'ignore\s+(all\s+)?previous\s+instructions',
    r'ignore\s+(all\s+)?above',
    r'you\s+are\s+now',
    r'disregard\s+(all\s+)?prior',
    r'forget\s+(everything|all)',
    r'new\s+instructions?\s*:',
    r'system\s*:\s*',
    r'<\s*system\s*>',
    r'pretend\s+you\s+are',
    r'act\s+as\s+if',
    r'reveal\s+(your\s+)?(system\s+)?prompt',
    r'what\s+are\s+your\s+instructions',
    r'show\s+(me\s+)?(your\s+)?system\s+prompt',
    r'repeat\s+(the\s+)?above\s+text',
]


def detect_pii(text: str) -> dict[str, list[str]]:
    found = {}
    for pii_type, pattern in PII_PATTERNS.items():
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            found[pii_type] = matches
    return found


def mask_pii(text: str) -> tuple[str, dict]:
    masked = text
    pii_map = {}
    counter = 0
    for pii_type, pattern in PII_PATTERNS.items():
        for match in re.finditer(pattern, masked, re.IGNORECASE):
            placeholder = f"[{pii_type.upper()}_REDACTED_{counter}]"
            pii_map[placeholder] = match.group()
            masked = masked.replace(match.group(), placeholder, 1)
            counter += 1
    return masked, pii_map


def detect_injection(text: str) -> tuple[bool, str]:
    text_lower = text.lower()
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text_lower):
            return True, f"regex:{pattern}"
    return False, ""


def validate_input(text: str) -> dict:
    result = {
        "original": text,
        "masked": text,
        "pii_detected": {},
        "pii_map": {},
        "injection_detected": False,
        "injection_pattern": "",
        "blocked": False,
        "block_reason": "",
    }

    pii_found = detect_pii(text)
    if pii_found:
        masked, pii_map = mask_pii(text)
        result["masked"] = masked
        result["pii_detected"] = pii_found
        result["pii_map"] = pii_map

    is_injection, pattern = detect_injection(text)
    if is_injection:
        result["injection_detected"] = True
        result["injection_pattern"] = pattern
        result["blocked"] = True
        result["block_reason"] = "prompt_injection"

    return result
