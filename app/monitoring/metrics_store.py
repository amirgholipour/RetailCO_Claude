"""SQLite-based metrics store for request logging and analytics."""
import sqlite3
import time
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "metrics.db"

_CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS request_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    session_id TEXT,
    query TEXT,
    agent TEXT,
    tokens_in INTEGER DEFAULT 0,
    tokens_out INTEGER DEFAULT 0,
    latency_ms REAL DEFAULT 0,
    cache_hit INTEGER DEFAULT 0,
    resolved INTEGER DEFAULT 1,
    blocked INTEGER DEFAULT 0,
    block_reason TEXT DEFAULT '',
    model TEXT DEFAULT '',
    retrieval_score REAL DEFAULT 0,
    cost_usd REAL DEFAULT 0
)
"""


def _get_conn() -> sqlite3.Connection:
    """Get a SQLite connection, creating the DB and table if needed."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute(_CREATE_TABLE)
    conn.commit()
    return conn


def log_request(
    session_id: str = "",
    query: str = "",
    agent: str = "",
    tokens_in: int = 0,
    tokens_out: int = 0,
    latency_ms: float = 0.0,
    cache_hit: bool = False,
    resolved: bool = True,
    blocked: bool = False,
    block_reason: str = "",
    model: str = "",
    retrieval_score: float = 0.0,
    cost_usd: float = 0.0,
):
    """Log a single request to the metrics database.

    Args:
        session_id: User session identifier.
        query: The user's query text.
        agent: Which agent handled the query.
        tokens_in: Input token count.
        tokens_out: Output token count.
        latency_ms: End-to-end latency in milliseconds.
        cache_hit: Whether the response came from cache.
        resolved: Whether the query was resolved.
        blocked: Whether the query was blocked by guardrails.
        block_reason: Reason for blocking (if applicable).
        model: LLM model used.
        retrieval_score: Top retrieval relevance score.
        cost_usd: Estimated cost in USD.
    """
    try:
        conn = _get_conn()
        conn.execute(
            """INSERT INTO request_logs
               (timestamp, session_id, query, agent, tokens_in, tokens_out,
                latency_ms, cache_hit, resolved, blocked, block_reason,
                model, retrieval_score, cost_usd)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                datetime.utcnow().isoformat(),
                session_id,
                query,
                agent,
                tokens_in,
                tokens_out,
                latency_ms,
                1 if cache_hit else 0,
                1 if resolved else 0,
                1 if blocked else 0,
                block_reason,
                model,
                retrieval_score,
                cost_usd,
            ),
        )
        conn.commit()
        conn.close()
    except Exception:
        pass


def _period_to_delta(period: str) -> timedelta:
    """Convert a period string to a timedelta."""
    mapping = {
        "hourly": timedelta(hours=1),
        "daily": timedelta(days=1),
        "weekly": timedelta(weeks=1),
        "monthly": timedelta(days=30),
        "yearly": timedelta(days=365),
    }
    return mapping.get(period, timedelta(days=1))


def get_metrics(period: str = "daily") -> dict:
    """Get aggregated metrics for the given period.

    Args:
        period: One of 'hourly', 'daily', 'weekly', 'monthly', 'yearly'.

    Returns:
        Dict with: requests_over_time, tokens_over_time, agent_breakdown,
        latencies, cache_stats, blocked, unresolved, summary.
    """
    try:
        conn = _get_conn()
        cutoff = (datetime.utcnow() - _period_to_delta(period)).isoformat()

        rows = conn.execute(
            "SELECT * FROM request_logs WHERE timestamp >= ? ORDER BY timestamp",
            (cutoff,),
        ).fetchall()

        if not rows:
            return _empty_metrics()

        # Build time series
        requests_over_time = {}
        tokens_over_time = {}
        agent_counts = {}
        latencies = []
        cache_hits = 0
        cache_misses = 0
        blocked_list = []
        unresolved_list = []
        total_cost = 0.0
        total_tokens_in = 0
        total_tokens_out = 0

        for row in rows:
            ts = row["timestamp"][:13]  # Group by hour (YYYY-MM-DDTHH)

            # Requests over time
            requests_over_time[ts] = requests_over_time.get(ts, 0) + 1

            # Tokens over time
            tok_in = row["tokens_in"] or 0
            tok_out = row["tokens_out"] or 0
            total_tokens_in += tok_in
            total_tokens_out += tok_out
            prev = tokens_over_time.get(ts, {"in": 0, "out": 0})
            tokens_over_time[ts] = {
                "in": prev["in"] + tok_in,
                "out": prev["out"] + tok_out,
            }

            # Agent breakdown
            agent = row["agent"] or "unknown"
            agent_counts[agent] = agent_counts.get(agent, 0) + 1

            # Latency
            latencies.append(row["latency_ms"] or 0)

            # Cache stats
            if row["cache_hit"]:
                cache_hits += 1
            else:
                cache_misses += 1

            # Blocked
            if row["blocked"]:
                blocked_list.append({
                    "timestamp": row["timestamp"],
                    "query": row["query"],
                    "reason": row["block_reason"],
                })

            # Unresolved
            if not row["resolved"]:
                unresolved_list.append({
                    "timestamp": row["timestamp"],
                    "query": row["query"],
                    "agent": row["agent"],
                })

            total_cost += row["cost_usd"] or 0

        total_requests = len(rows)
        avg_latency = sum(latencies) / len(latencies) if latencies else 0
        cache_hit_rate = cache_hits / total_requests if total_requests > 0 else 0

        conn.close()

        return {
            "requests_over_time": requests_over_time,
            "tokens_over_time": tokens_over_time,
            "agent_breakdown": agent_counts,
            "latencies": latencies,
            "cache_stats": {
                "hits": cache_hits,
                "misses": cache_misses,
                "hit_rate": round(cache_hit_rate, 4),
            },
            "blocked": blocked_list,
            "unresolved": unresolved_list,
            "summary": {
                "total_requests": total_requests,
                "avg_latency": round(avg_latency, 2),
                "cache_hit_rate": round(cache_hit_rate, 4),
                "total_cost": round(total_cost, 6),
                "unresolved_count": len(unresolved_list),
                "blocked_count": len(blocked_list),
                "total_tokens_in": total_tokens_in,
                "total_tokens_out": total_tokens_out,
            },
        }

    except Exception:
        return _empty_metrics()


def _empty_metrics() -> dict:
    """Return an empty metrics structure."""
    return {
        "requests_over_time": {},
        "tokens_over_time": {},
        "agent_breakdown": {},
        "latencies": [],
        "cache_stats": {"hits": 0, "misses": 0, "hit_rate": 0},
        "blocked": [],
        "unresolved": [],
        "summary": {
            "total_requests": 0,
            "avg_latency": 0,
            "cache_hit_rate": 0,
            "total_cost": 0,
            "unresolved_count": 0,
            "blocked_count": 0,
            "total_tokens_in": 0,
            "total_tokens_out": 0,
        },
    }
