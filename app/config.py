import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Google Gemini
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
    PRIMARY_MODEL = os.getenv("PRIMARY_MODEL", "gemini-3-flash-preview")
    LITE_MODEL = os.getenv("LITE_MODEL", "gemini-3.1-flash-lite-preview")
    FALLBACK_MODEL = os.getenv("FALLBACK_MODEL", "gemini-3-flash-preview")

    # Qdrant
    QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
    QDRANT_PORT = int(os.getenv("QDRANT_PORT", "6333"))

    # Redis
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))

    # Langfuse
    LANGFUSE_PUBLIC_KEY = os.getenv("LANGFUSE_PUBLIC_KEY", "pk-lf-local")
    LANGFUSE_SECRET_KEY = os.getenv("LANGFUSE_SECRET_KEY", "sk-lf-local")
    LANGFUSE_HOST = os.getenv("LANGFUSE_HOST", "http://localhost:3000")

    # Mock SAP
    SAP_API_URL = os.getenv("SAP_API_URL", "http://localhost:8000")
    SAP_API_TOKEN = os.getenv("SAP_API_TOKEN", "retailco-secure-token-2026")

    # Rate Limiting
    MAX_REQUESTS_PER_HOUR = int(os.getenv("MAX_REQUESTS_PER_HOUR", "50"))
    SESSION_TIMEOUT_MINUTES = int(os.getenv("SESSION_TIMEOUT_MINUTES", "30"))

    # Cache TTLs (seconds)
    CACHE_TTL_ORDERS = 300       # 5 minutes
    CACHE_TTL_PRODUCTS = 3600    # 1 hour
    CACHE_TTL_POLICIES = 86400   # 24 hours
    SEMANTIC_CACHE_THRESHOLD = 0.92
