"""Redis connection singleton and cache helpers."""
import redis
import json
from app.config import Config

_pool = None


def get_redis() -> redis.Redis:
    global _pool
    if _pool is None:
        _pool = redis.ConnectionPool(
            host=Config.REDIS_HOST, port=Config.REDIS_PORT, db=0, decode_responses=True
        )
    return redis.Redis(connection_pool=_pool)


def cache_set(key: str, value: dict, ttl: int = 3600):
    r = get_redis()
    r.setex(key, ttl, json.dumps(value))


def cache_get(key: str) -> dict | None:
    r = get_redis()
    val = r.get(key)
    return json.loads(val) if val else None


def cache_flush():
    r = get_redis()
    r.flushdb()
