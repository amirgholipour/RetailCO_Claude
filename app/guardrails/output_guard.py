"""Output guardrails — PII scrub, output sanitization."""
import re

MAX_RESPONSE_LENGTH = 8000

DANGEROUS_PATTERNS = [
    r'<script[^>]*>.*?</script>',
    r'javascript:',
    r'on\w+\s*=\s*["\']',
    r'<iframe[^>]*>',
    r'eval\s*\(',
    r'exec\s*\(',
]


def scrub_pii(text: str) -> str:
    from app.guardrails.input_guard import PII_PATTERNS
    scrubbed = text
    for pii_type, pattern in PII_PATTERNS.items():
        scrubbed = re.sub(pattern, f"[{pii_type.upper()}_REDACTED]", scrubbed, flags=re.IGNORECASE)
    return scrubbed


def sanitize_output(text: str) -> str:
    sanitized = text
    for pattern in DANGEROUS_PATTERNS:
        sanitized = re.sub(pattern, "[REMOVED]", sanitized, flags=re.IGNORECASE | re.DOTALL)
    if len(sanitized) > MAX_RESPONSE_LENGTH:
        sanitized = sanitized[:MAX_RESPONSE_LENGTH] + "\n\n[Response truncated for safety]"
    return sanitized


def validate_output(text: str) -> str:
    text = scrub_pii(text)
    text = sanitize_output(text)
    return text
