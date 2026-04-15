"""CrewAI tool for filtering RetailCo products by category, price, and stock."""
from crewai.tools import tool
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue, Range
from app.config import Config


def _parse_filter_params(params_str: str) -> dict:
    """Parse comma-separated filter parameters.

    Expected format: "category=Electronics, min_price=50, max_price=200, in_stock=true"
    """
    filters = {}
    for part in params_str.split(","):
        part = part.strip()
        if "=" not in part:
            continue
        key, value = part.split("=", 1)
        filters[key.strip().lower()] = value.strip()
    return filters


@tool("ProductFilterTool")
def product_filter(filter_params: str) -> str:
    """Filter RetailCo products by category, price range, or stock availability.
    Use this tool when a customer wants to browse products with specific criteria.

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
