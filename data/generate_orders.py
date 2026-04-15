"""Generate 100 mock SAP order records for RetailCo."""
import json
import random
from pathlib import Path
from datetime import datetime, timedelta

OUTPUT_DIR = Path("mock_sap/data")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT = OUTPUT_DIR / "orders.json"
random.seed(42)

STATUSES = (
    ["Shipped"] * 30 + ["Processing"] * 20 + ["Delivered"] * 20 +
    ["Cancelled"] * 10 + ["Returned"] * 10 + ["Backordered"] * 10
)
random.shuffle(STATUSES)

SHIPPING_METHODS = ["Standard", "Express", "Click & Collect", "International"]
CARRIERS = ["AUS-POST", "FEDEX-AU", "STARTRACK"]

SAMPLE_PRODUCTS = [
    ("APRL-0001", "Classic Crew Tee", 25.00),
    ("APRL-0045", "Denim Jacket", 129.00),
    ("APRL-0102", "Slim Fit Jeans", 89.95),
    ("ELECT-0001", "Wireless Earbuds", 79.00),
    ("ELECT-05", "Noise-Cancelling Headphones", 299.00),
    ("ELECT-0050", "Portable Bluetooth Speaker", 59.95),
    ("ELECT-0100", "10-inch Tablet", 449.00),
    ("HOME-0010", "Soy Wax Candle", 24.95),
    ("HOME-0055", "Velvet Cushion", 49.95),
    ("SPORT-0001", "Standard Yoga Mat", 29.95),
    ("SPORT-0050", "Adjustable Dumbbell", 149.00),
    ("BEAUTY-0010", "Vitamin C Serum", 34.95),
    ("BEAUTY-0050", "Eau de Parfum 50ml", 89.00),
    ("KITCH-0001", "Personal Blender", 49.95),
    ("KITCH-0050", "Chef Knife 20cm", 79.00),
    ("OFFIC-0001", "Standing Desk", 499.00),
    ("OFFIC-0050", "Ergonomic Office Chair", 349.00),
    ("TOYS-0001", "Classic Board Game Set", 29.95),
    ("TOYS-0050", "1000-Piece Jigsaw Puzzle", 24.95),
    ("OUTDR-0001", "2-Person Tent", 149.00),
    ("OUTDR-0050", "Daypack 25L", 69.95),
    ("PETS-0001", "Dry Dog Food 10kg", 54.95),
    ("PETS-0050", "Feather Wand Toy", 12.95),
    ("TSHIRT-01", "Classic White Tee", 35.00),
]


def gen_order(idx, status):
    order_id = f"RC-{9900 + idx:04d}" if idx < 83 else f"RC-{random.randint(1000, 9899):04d}"
    # Override for spec-required order
    if idx == 82:
        return {
            "order_id": "RC-9982",
            "status": "Shipped",
            "tracking_ref": "AUS-POST-7721",
            "delivery": "2026-04-20",
            "customer_id": "CUST-0042",
            "items": [
                {"product_id": "ELECT-05", "name": "Noise-Cancelling Headphones", "quantity": 1, "price": 299.00},
                {"product_id": "TSHIRT-01", "name": "Classic White Tee", "quantity": 2, "price": 35.00},
            ],
            "total_aud": 369.00,
            "order_date": "2026-04-10",
            "shipping_method": "Express",
        }

    customer_id = f"CUST-{random.randint(1, 500):04d}"
    order_date = datetime(2026, 1, 1) + timedelta(days=random.randint(0, 104))
    delivery_days = random.randint(3, 14)
    delivery_date = order_date + timedelta(days=delivery_days)

    num_items = random.randint(1, 4)
    items = []
    selected = random.sample(SAMPLE_PRODUCTS, min(num_items, len(SAMPLE_PRODUCTS)))
    for pid, pname, pprice in selected:
        qty = random.randint(1, 3)
        items.append({
            "product_id": pid,
            "name": pname,
            "quantity": qty,
            "price": pprice,
        })

    total = sum(item["price"] * item["quantity"] for item in items)
    shipping = random.choice(SHIPPING_METHODS)
    carrier = random.choice(CARRIERS)
    tracking = f"{carrier}-{random.randint(1000, 9999)}"

    if status in ("Cancelled", "Processing"):
        tracking = "N/A"
    if status == "Backordered":
        delivery_date = order_date + timedelta(days=random.randint(21, 45))

    return {
        "order_id": order_id,
        "status": status,
        "tracking_ref": tracking,
        "delivery": delivery_date.strftime("%Y-%m-%d"),
        "customer_id": customer_id,
        "items": items,
        "total_aud": round(total, 2),
        "order_date": order_date.strftime("%Y-%m-%d"),
        "shipping_method": shipping,
    }


def main():
    print("Generating 100 SAP order records...")
    orders = []
    for i in range(100):
        status = STATUSES[i]
        orders.append(gen_order(i, status))

    # Ensure unique order_ids
    seen = set()
    for o in orders:
        while o["order_id"] in seen:
            o["order_id"] = f"RC-{random.randint(1000, 9999):04d}"
        seen.add(o["order_id"])

    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(orders, f, indent=2)

    print(f"Done! Generated {len(orders)} orders at {OUTPUT}")
    # Verify spec order
    spec_order = [o for o in orders if o["order_id"] == "RC-9982"]
    if spec_order:
        print(f"  Spec order RC-9982: status={spec_order[0]['status']}, tracking={spec_order[0]['tracking_ref']}")


if __name__ == "__main__":
    main()
