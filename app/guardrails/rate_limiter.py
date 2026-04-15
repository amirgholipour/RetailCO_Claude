"""Redis-backed request rate limiter."""
import time
from app.cache.redis_client import get_redis
from app.config import Config


def check_rate_limit(session_id: str) -> tuple[bool, int]:
    """Check if session has exceeded rate limit. Returns (allowed, remaining)."""
    try:
        r = get_redis()
        hour_window = int(time.time() // 3600)
        key = f"ratelimit:{session_id}:{hour_window}"

        current = r.get(key)
        current_count = int(current) if current else 0

        if current_count >= Config.MAX_REQUESTS_PER_HOUR:
            return False, 0

        pipe = r.pipeline()
        pipe.incr(key)
        pipe.expire(key, 3600)
        pipe.execute()

        remaining = Config.MAX_REQUESTS_PER_HOUR - current_count - 1
        return True, remaining
    except Exception:
        # If Redis is down, allow the request
        return True, Config.MAX_REQUESTS_PER_HOUR
