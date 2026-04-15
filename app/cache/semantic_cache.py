"""Semantic cache — embedding-similarity based cache using Redis."""
import json
import hashlib
import numpy as np
from app.cache.redis_client import get_redis
from app.models.embeddings import embed_text
from app.config import Config


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    a_arr, b_arr = np.array(a), np.array(b)
    norm_a, norm_b = np.linalg.norm(a_arr), np.linalg.norm(b_arr)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a_arr, b_arr) / (norm_a * norm_b))


def check_semantic_cache(query: str) -> dict | None:
    """Check if a semantically similar query was recently answered."""
    try:
        r = get_redis()
        query_embedding = embed_text(query)

        cache_keys = r.keys("cache:semantic:*")
        best_match = None
        best_score = 0.0

        for key in cache_keys:
            cached = r.get(key)
            if not cached:
                continue
            cached_data = json.loads(cached)
            cached_embedding = cached_data.get("embedding")
            if not cached_embedding:
                continue
            score = _cosine_similarity(query_embedding, cached_embedding)
            if score > best_score:
                best_score = score
                best_match = cached_data

        if best_score >= Config.SEMANTIC_CACHE_THRESHOLD and best_match:
            best_match["hit_count"] = best_match.get("hit_count", 0) + 1
            cache_key = f"cache:semantic:{best_match['hash']}"
            ttl = r.ttl(cache_key)
            if ttl and ttl > 0:
                r.setex(cache_key, ttl, json.dumps(best_match))
            return {
                "response": best_match["response"],
                "sources": best_match.get("sources", []),
                "agent": best_match.get("agent", "cached"),
                "cache_hit": True,
                "similarity": best_score,
            }
    except Exception:
        pass
    return None


def store_semantic_cache(query: str, response: str, sources: list, agent: str, ttl: int = 3600):
    """Store a query-response pair in the semantic cache."""
    try:
        r = get_redis()
        query_embedding = embed_text(query)
        query_hash = hashlib.sha256(query.encode()).hexdigest()[:16]

        cache_data = {
            "hash": query_hash,
            "query": query,
            "embedding": query_embedding,
            "response": response,
            "sources": sources,
            "agent": agent,
            "hit_count": 0,
        }
        r.setex(f"cache:semantic:{query_hash}", ttl, json.dumps(cache_data))
    except Exception:
        pass
