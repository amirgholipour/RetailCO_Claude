"""Ingest product catalog CSV into Qdrant vector store."""
import uuid
from pathlib import Path
import pandas as pd
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
from app.config import Config
from app.models.embeddings import embed_text

COLLECTION = "products"
EMBEDDING_DIM = 768
CATALOG_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "catalog.csv"


def _build_text_repr(row: pd.Series) -> str:
    """Create searchable text representation from catalog row."""
    parts = []
    if pd.notna(row.get("name")):
        parts.append(str(row["name"]))
    if pd.notna(row.get("category")):
        parts.append(f"Category: {row['category']}")
    if pd.notna(row.get("description")):
        parts.append(str(row["description"]))
    if pd.notna(row.get("brand")):
        parts.append(f"Brand: {row['brand']}")
    if pd.notna(row.get("price")):
        parts.append(f"Price: ${row['price']}")
    if pd.notna(row.get("product_id")):
        parts.append(f"Product ID: {row['product_id']}")
    return " | ".join(parts)


def ingest_catalog(csv_path: str = None):
    """Load catalog CSV, embed, and store in Qdrant.

    Args:
        csv_path: Optional path to catalog CSV. Defaults to data/catalog.csv.
    """
    catalog_file = Path(csv_path) if csv_path else CATALOG_PATH
    if not catalog_file.exists():
        print(f"Catalog file not found: {catalog_file}")
        return

    df = pd.read_csv(str(catalog_file))
    print(f"Loaded {len(df)} products from {catalog_file.name}")

    client = QdrantClient(host=Config.QDRANT_HOST, port=Config.QDRANT_PORT)

    # Recreate collection
    collections = [c.name for c in client.get_collections().collections]
    if COLLECTION in collections:
        client.delete_collection(COLLECTION)

    client.create_collection(
        collection_name=COLLECTION,
        vectors_config=VectorParams(size=EMBEDDING_DIM, distance=Distance.COSINE),
    )

    points = []

    for idx, row in df.iterrows():
        text_repr = _build_text_repr(row)
        if not text_repr.strip():
            continue

        try:
            embedding = embed_text(text_repr)
        except Exception as e:
            print(f"  Embedding error for row {idx}: {e}")
            continue

        # Build metadata payload from all columns
        payload = {"text": text_repr}
        for col in df.columns:
            val = row[col]
            if pd.notna(val):
                # Convert numpy types to native Python types
                if hasattr(val, "item"):
                    val = val.item()
                payload[col] = val

        # Map price_aud → price for tool compatibility
        if "price_aud" in payload and "price" not in payload:
            payload["price"] = payload["price_aud"]

        points.append(PointStruct(
            id=str(uuid.uuid4()),
            vector=embedding,
            payload=payload,
        ))

        # Batch upsert every 100 points
        if len(points) >= 100:
            client.upsert(collection_name=COLLECTION, points=points)
            points = []

    # Final batch
    if points:
        client.upsert(collection_name=COLLECTION, points=points)

    total = client.get_collection(COLLECTION).points_count
    print(f"Ingestion complete. Total points in '{COLLECTION}': {total}")


if __name__ == "__main__":
    ingest_catalog()
