"""Topic boundary guardrail — keeps RetailCo agent on-domain."""
import re

ALLOWED_TOPICS = [
    "product", "order", "return", "refund", "shipping", "delivery",
    "warranty", "exchange", "price", "stock", "availability", "tracking",
    "policy", "loyalty", "rewards", "gift card", "store credit", "payment",
    "size", "catalog", "headphones", "apparel", "electronics", "home",
    "sports", "beauty", "kitchen", "office", "toys", "outdoor", "pets",
    "retailco", "customer service", "support", "help",
]

OFF_TOPIC_DENY = [
    "politics", "religion", "medical advice", "legal advice", "competitor",
    "amazon", "ebay", "investment", "crypto", "personal opinion", "dating",
    "violence", "weapons",
]

GREETING_PATTERNS = [
    r"^\s*(hi|hello|hey|good\s*(morning|afternoon|evening)|greetings|howdy|sup|yo)\b",
    r"^\s*(thanks|thank\s*you|cheers|bye|goodbye|see\s*you)\b",
    r"^\s*(how\s+are\s+you|what'?s\s+up)\b",
]


def _is_greeting(query: str) -> bool:
    q = query.strip().lower()
    for pattern in GREETING_PATTERNS:
        if re.search(pattern, q, re.IGNORECASE):
            return True
    return False


def check_topic_boundary(query: str) -> tuple[bool, str]:
    """Check if a query is within RetailCo's domain.

    Returns:
        (is_on_topic, reason) — True means allowed.
    """
    if not query or not query.strip():
        return True, "empty_query"

    if _is_greeting(query):
        return True, "greeting"

    q_lower = query.lower()

    # Check deny list first
    for denied in OFF_TOPIC_DENY:
        if denied in q_lower:
            return False, f"off_topic:{denied}"

    # Check allow list
    for allowed in ALLOWED_TOPICS:
        if allowed in q_lower:
            return True, f"on_topic:{allowed}"

    # If no explicit match either way, allow it (benefit of the doubt)
    # The agent will still respond within its retail context
    return True, "no_explicit_match"
