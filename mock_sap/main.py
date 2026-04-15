"""Mock SAP API — FastAPI server for RetailCo order status."""
import json
from pathlib import Path
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Mock SAP API - RetailCo", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

VALID_TOKEN = "retailco-secure-token-2026"
orders_data: dict = {}


@app.on_event("startup")
def load_orders():
    global orders_data
    orders_path = Path(__file__).parent / "data" / "orders.json"
    if not orders_path.exists():
        print(f"Warning: {orders_path} not found. Run 'python data/generate_orders.py' first.")
        return
    with open(orders_path) as f:
        orders_list = json.load(f)
    orders_data = {o["order_id"]: o for o in orders_list}
    print(f"Loaded {len(orders_data)} orders from {orders_path}")


@app.get("/api/sap/v1/orders/{order_id}")
def get_order(
    order_id: str,
    authorization: str = Header(...),
    x_customer_id: str = Header(None, alias="X-Customer-ID"),
):
    token = authorization.replace("Bearer ", "")
    if token != VALID_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid authorization token")
    if order_id not in orders_data:
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
    return orders_data[order_id]


@app.get("/api/sap/v1/orders")
def list_orders(
    authorization: str = Header(...),
    status: str = None,
    limit: int = 10,
):
    token = authorization.replace("Bearer ", "")
    if token != VALID_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid authorization token")
    results = list(orders_data.values())
    if status:
        results = [o for o in results if o["status"].lower() == status.lower()]
    return results[:limit]


@app.get("/health")
def health():
    return {"status": "ok", "orders_loaded": len(orders_data)}
