"""CrewAI tool for checking order status from mock SAP API."""
import hashlib
import requests
from crewai.tools import tool
from app.config import Config
from app.cache.redis_client import cache_get, cache_set


@tool("OrderStatusTool")
def order_status(order_id: str) -> str:
    """Look up the status of a RetailCo order by order ID.
    Use this tool when a customer asks about their order status, delivery, or tracking.

    Args:
        order_id: The customer's order ID (e.g., ORD-20250101-ABC123).
    """
    order_id = order_id.strip()
    if not order_id:
        return "Please provide a valid order ID."

    # Check cache first
    cache_key = f"tool:order:{hashlib.md5(order_id.encode()).hexdigest()}"
    cached = cache_get(cache_key)
    if cached:
        return cached.get("result", "")

    try:
        url = f"{Config.SAP_API_URL}/api/sap/v1/orders/{order_id}"
        headers = {
            "Authorization": f"Bearer {Config.SAP_API_TOKEN}",
            "Content-Type": "application/json",
        }
        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 404:
            return f"Order {order_id} not found. Please check the order ID and try again."

        if response.status_code == 401:
            return "Authentication error with order system. Please contact support."

        response.raise_for_status()
        data = response.json()

        # Format the order details
        parts = [f"**Order Status for {order_id}**\n"]

        if data.get("status"):
            parts.append(f"  Status: {data['status']}")
        if data.get("order_date"):
            parts.append(f"  Order Date: {data['order_date']}")
        if data.get("delivery"):
            parts.append(f"  Estimated Delivery: {data['delivery']}")
        if data.get("tracking_ref"):
            parts.append(f"  Tracking Reference: {data['tracking_ref']}")
        if data.get("shipping_method"):
            parts.append(f"  Shipping Method: {data['shipping_method']}")
        if data.get("customer_id"):
            parts.append(f"  Customer ID: {data['customer_id']}")

        # Order items
        items = data.get("items", [])
        if items:
            parts.append("\n  **Items:**")
            for item in items:
                name = item.get("name", "Unknown Item")
                qty = item.get("quantity", 1)
                price = item.get("price", "N/A")
                parts.append(f"    - {name} (x{qty}) - ${price}")

        if data.get("total_aud") is not None:
            parts.append(f"\n  **Total: ${data['total_aud']} AUD**")

        parts.append(f"\n  [Source: SAP API]")

        result = "\n".join(parts)

        # Cache with 5-minute TTL
        cache_set(cache_key, {"result": result}, ttl=Config.CACHE_TTL_ORDERS)

        return result

    except requests.exceptions.Timeout:
        return "Order system is taking too long to respond. Please try again shortly."
    except requests.exceptions.ConnectionError:
        return "Unable to connect to the order system. Please try again later."
    except Exception as e:
        return f"Error checking order status: {str(e)}"
