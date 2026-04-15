"""MCP Server — RetailCo Product Search & Filter.

Exposes product catalog search and filtering as MCP tools over stdio transport.
Connects to Qdrant vector store for semantic search with HyDE and exact ID lookups.

Usage:
    python -m app.mcp_servers.product_server
"""
import re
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

PRODUCT_ID_PATTERN = re.compile(r"^[A-Z]+-\d+$")

mcp = FastMCP(
    "RetailCo Product Server",
    description="Search and filter RetailCo product catalog (10,000 products across 10 categories).",
)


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


@mcp.tool()
def search_products(query: str) -> str:
    """Search RetailCo product catalog by name, description, category, or product ID.
    Use this when a customer asks about products, availability, pricing, or specifications.

    Args:
        query: The customer's product search query or a product ID (e.g., ELECT-05).
    """
    cache_key = f"tool:product:{hashlib.md5(query.encode()).hexdigest()}"
    cached = cache_get(cache_key)
    if cached:
        return cached.get("result", "")

    try:
        from qdrant_client import QdrantClient
        from qdrant_client.models import Filter, FieldCondition, MatchValue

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


def _parse_filter_params(params_str: str) -> dict:
    """Parse comma-separated filter parameters."""
    filters = {}
    for part in params_str.split(","):
        part = part.strip()
        if "=" not in part:
            continue
        key, value = part.split("=", 1)
        filters[key.strip().lower()] = value.strip()
    return filters


@mcp.tool()
def filter_products(filter_params: str) -> str:
    """Filter RetailCo products by category, price range, or stock availability.
    Use this when a customer wants to browse products with specific criteria.

    Args:
        filter_params: Comma-separated filters. Supported keys:
            category - Product category (e.g., Electronics, Apparel, Home)
            min_price - Minimum price
            max_price - Maximum price
            in_stock - true/false for stock availability
            brand - Filter by brand name
            Example: "category=Electronics, min_price=50, max_price=200, in_stock=true"
    """
    try:
        from qdrant_client import QdrantClient
        from qdrant_client.models import Filter, FieldCondition, MatchValue, Range

        params = _parse_filter_params(filter_params)
        if not params:
            return "No valid filter parameters provided. Use format: category=Electronics, min_price=50, max_price=200, in_stock=true"

        must_conditions = []

        if "category" in params:
            must_conditions.append(
                FieldCondition(key="category", match=MatchValue(value=params["category"]))
            )

        if "brand" in params:
            must_conditions.append(
                FieldCondition(key="brand", match=MatchValue(value=params["brand"]))
            )

        # Price range
        price_range = {}
        if "min_price" in params:
            try:
                price_range["gte"] = float(params["min_price"])
            except ValueError:
                pass
        if "max_price" in params:
            try:
                price_range["lte"] = float(params["max_price"])
            except ValueError:
                pass
        if price_range:
            must_conditions.append(FieldCondition(key="price", range=Range(**price_range)))

        # Stock availability
        if "in_stock" in params:
            if params["in_stock"].lower() in ("true", "yes", "1"):
                must_conditions.append(
                    FieldCondition(key="stock", range=Range(gt=0))
                )
            elif params["in_stock"].lower() in ("false", "no", "0"):
                must_conditions.append(
                    FieldCondition(key="stock", range=Range(lte=0))
                )

        if not must_conditions:
            return "No valid filter conditions could be built from the parameters."

        client = QdrantClient(host=Config.QDRANT_HOST, port=Config.QDRANT_PORT)
        results, _next_page = client.scroll(
            collection_name="products",
            scroll_filter=Filter(must=must_conditions),
            limit=20,
        )

        if not results:
            return f"No products found matching filters: {filter_params}"

        formatted = []
        for point in results:
            p = point.payload
            name = p.get("name", "Unknown")
            pid = p.get("product_id", "N/A")
            price = p.get("price", "N/A")
            stock = p.get("stock", "N/A")
            category = p.get("category", "N/A")
            brand = p.get("brand", "N/A")

            stock_status = "In Stock" if isinstance(stock, (int, float)) and stock > 0 else "Out of Stock"
            formatted.append(
                f"**{name}** (ID: {pid})\n"
                f"  Category: {category} | Brand: {brand}\n"
                f"  Price: ${price} | Stock: {stock} ({stock_status})\n"
                f"  [Source: Product Catalog, ID {pid}]"
            )

        header = f"Found {len(results)} product(s) matching: {filter_params}\n"
        return header + "\n\n---\n\n".join(formatted)

    except Exception as e:
        return f"Error filtering products: {str(e)}"


if __name__ == "__main__":
    mcp.run(transport="stdio")
