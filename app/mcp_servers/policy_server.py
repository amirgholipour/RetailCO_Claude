"""MCP Server — RetailCo Policy Search.

Exposes policy document search as an MCP tool over stdio transport.
Connects to Qdrant vector store for hybrid retrieval with HyDE query rewriting.

Usage:
    python -m app.mcp_servers.policy_server
"""
import sys
import hashlib
from pathlib import Path

from mcp.server.fastmcp import FastMCP

# Ensure project root is on sys.path for imports
_root = str(Path(__file__).resolve().parent.parent.parent)
if _root not in sys.path:
    sys.path.insert(0, _root)

from app.config import Config
from app.models.embeddings import embed_text
from app.ingestion.hyde import rewrite_query_hyde
from app.cache.redis_client import cache_get, cache_set

mcp = FastMCP(
    "RetailCo Policy Server",
    description="Search RetailCo policy documents (returns, shipping, warranty, loyalty, etc.)",
)


@mcp.tool()
def search_policies(query: str) -> str:
    """Search RetailCo policy documents for information about returns, shipping,
    warranty, refunds, loyalty programs, and other store policies.

    Args:
        query: The customer's question about RetailCo policies.
    """
    # Check Redis cache first
    cache_key = f"tool:policy:{hashlib.md5(query.encode()).hexdigest()}"
    cached = cache_get(cache_key)
    if cached:
        return cached.get("result", "")

    try:
        from qdrant_client import QdrantClient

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


if __name__ == "__main__":
    mcp.run(transport="stdio")
