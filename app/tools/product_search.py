"""CrewAI tool for searching RetailCo product catalog."""
import re
import hashlib
from crewai.tools import tool
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
from app.config import Config
from app.models.embeddings import embed_text
from app.ingestion.hyde import rewrite_query_hyde
from app.cache.redis_client import cache_get, cache_set

PRODUCT_ID_PATTERN = re.compile(r"^[A-Z]+-\d+$")


def _format_product(payload: dict, score: float = None) -> str:
    """Format a product payload into a readable string."""
    parts = []
    name = payload.get("name", "Unknown Product")
    product_id = payload.get("product_id", "N/A")
    parts.append(f"**{name}** (ID: {product_id})")

    if payload.get("brand"):
        parts.append(f"  Brand: {payload['brand']}")
    if payload.get("category"):
        parts.append(f"  Category: {payload['category']}")
    if payload.get("price") is not None:
        parts.append(f"  Price: ${payload['price']}")
    if payload.get("description"):
        parts.append(f"  Description: {payload['description']}")
    if payload.get("stock") is not None:
        stock = payload["stock"]
        status = "In Stock" if stock > 0 else "Out of Stock"
        parts.append(f"  Stock: {stock} ({status})")
    if score is not None:
        parts.append(f"  Relevance: {score:.2f}")

    parts.append(f"  [Source: Product Catalog, ID {product_id}]")
    return "\n".join(parts)


@tool("ProductSearchTool")
def product_search(query: str) -> str:
    """Search RetailCo product catalog by name, description, category, or product ID.
    Use this tool when a customer asks about products, availability, pricing, or specifications.

    Args:
        query: The customer's product search query or a product ID (e.g., ELEC-001).
    """
    cache_key = f"tool:product:{hashlib.md5(query.encode()).hexdigest()}"
    cached = cache_get(cache_key)
    if cached:
        return cached.get("result", "")

    try:
        client = QdrantClient(host=Config.QDRANT_HOST, port=Config.QDRANT_PORT)
        query_clean = query.strip()

        # Exact product ID lookup
        if PRODUCT_ID_PATTERN.match(query_clean):
            results, _ = client.scroll(
                collection_name="products",
                scroll_filter=Filter(
                    must=[FieldCondition(key="product_id", match=MatchValue(value=query_clean))]
                ),
                limit=1,
            )
            if results:
                result = _format_product(results[0].payload)
                cache_set(cache_key, {"result": result}, ttl=Config.CACHE_TTL_PRODUCTS)
                return result
            return f"No product found with ID: {query_clean}"

        # Semantic search with HyDE
        hyde_doc = rewrite_query_hyde(query)
        query_embedding = embed_text(hyde_doc)

        results = client.search(
            collection_name="products",
            query_vector=query_embedding,
            limit=5,
            score_threshold=0.5,
        )

        if not results:
            return "No products found matching your query."

        formatted = []
        for hit in results:
            formatted.append(_format_product(hit.payload, hit.score))

        result = "\n\n---\n\n".join(formatted)
        cache_set(cache_key, {"result": result}, ttl=Config.CACHE_TTL_PRODUCTS)
        return result

    except Exception as e:
        return f"Error searching products: {str(e)}"
