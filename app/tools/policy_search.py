"""CrewAI tool for searching RetailCo policy documents."""
import hashlib
from crewai.tools import tool
from qdrant_client import QdrantClient
from app.config import Config
from app.models.embeddings import embed_text
from app.ingestion.hyde import rewrite_query_hyde
from app.cache.redis_client import cache_get, cache_set


@tool("PolicySearchTool")
def policy_search(query: str) -> str:
    """Search RetailCo policy documents for information about returns, shipping,
    warranty, refunds, loyalty programs, and other store policies.
    Use this tool when a customer asks about any RetailCo policy.

    Args:
        query: The customer's question about RetailCo policies.
    """
    # Check Redis cache first
    cache_key = f"tool:policy:{hashlib.md5(query.encode()).hexdigest()}"
    cached = cache_get(cache_key)
    if cached:
        return cached.get("result", "")

    try:
        # HyDE rewrite for better retrieval
        hyde_doc = rewrite_query_hyde(query)
        query_embedding = embed_text(hyde_doc)

        client = QdrantClient(host=Config.QDRANT_HOST, port=Config.QDRANT_PORT)
        results = client.search(
            collection_name="policies",
            query_vector=query_embedding,
            limit=5,
            score_threshold=0.5,
        )

        if not results:
            return "No relevant policy information found for this query."

        formatted_parts = []
        for i, hit in enumerate(results, 1):
            payload = hit.payload
            text = payload.get("text", "")
            source = payload.get("source_file", "unknown")
            page = payload.get("page_number", "?")
            score = hit.score

            formatted_parts.append(
                f"**Result {i}** (relevance: {score:.2f}):\n"
                f"{text}\n"
                f"[Source: {source}, Page {page}]"
            )

        result = "\n\n---\n\n".join(formatted_parts)

        # Cache the result
        cache_set(cache_key, {"result": result}, ttl=Config.CACHE_TTL_POLICIES)

        return result

    except Exception as e:
        return f"Error searching policies: {str(e)}"
