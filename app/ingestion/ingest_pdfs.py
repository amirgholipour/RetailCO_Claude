"""Ingest PDF policy documents into Qdrant vector store."""
import os
import uuid
from pathlib import Path
from pypdf import PdfReader
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
from app.config import Config
from app.models.embeddings import embed_text

COLLECTION = "policies"
EMBEDDING_DIM = 768
CHUNK_SIZE = 512
CHUNK_OVERLAP = 50
POLICIES_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "policies"


def _chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into overlapping chunks using recursive character splitting."""
    if len(text) <= chunk_size:
        return [text] if text.strip() else []

    separators = ["\n\n", "\n", ". ", " ", ""]
    chunks = []

    def _split(text_block: str, seps: list[str]) -> list[str]:
        if len(text_block) <= chunk_size:
            return [text_block] if text_block.strip() else []

        sep = seps[0] if seps else ""
        remaining_seps = seps[1:] if len(seps) > 1 else [""]

        if not sep:
            # Hard split at chunk_size
            result = []
            for i in range(0, len(text_block), chunk_size - overlap):
                piece = text_block[i:i + chunk_size]
                if piece.strip():
                    result.append(piece)
            return result

        parts = text_block.split(sep)
        result = []
        current = ""

        for part in parts:
            candidate = current + sep + part if current else part
            if len(candidate) <= chunk_size:
                current = candidate
            else:
                if current.strip():
                    result.append(current)
                if len(part) > chunk_size:
                    result.extend(_split(part, remaining_seps))
                    current = ""
                else:
                    current = part

        if current.strip():
            result.append(current)
        return result

    raw_chunks = _split(text, separators)

    # Add overlap from previous chunk
    for i, chunk in enumerate(raw_chunks):
        if i > 0 and overlap > 0:
            prev = raw_chunks[i - 1]
            overlap_text = prev[-overlap:] if len(prev) >= overlap else prev
            chunks.append(overlap_text + chunk)
        else:
            chunks.append(chunk)

    return chunks


def _detect_policy_type(filename: str) -> str:
    """Infer policy type from filename."""
    name = filename.lower()
    if "return" in name:
        return "returns"
    if "ship" in name or "delivery" in name:
        return "shipping"
    if "warrant" in name:
        return "warranty"
    if "privacy" in name:
        return "privacy"
    if "loyalty" in name or "reward" in name:
        return "loyalty"
    if "refund" in name:
        return "refunds"
    return "general"


def ingest_pdfs(directory: str = None):
    """Load PDFs, chunk, embed, and store in Qdrant.

    Args:
        directory: Optional path to policies directory. Defaults to data/policies/.
    """
    policies_dir = Path(directory) if directory else POLICIES_DIR
    if not policies_dir.exists():
        print(f"Policies directory not found: {policies_dir}")
        return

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
    chunk_id = 0

    pdf_files = list(policies_dir.glob("*.pdf"))
    print(f"Found {len(pdf_files)} PDF files in {policies_dir}")

    for pdf_path in pdf_files:
        print(f"Processing: {pdf_path.name}")
        try:
            reader = PdfReader(str(pdf_path))
        except Exception as e:
            print(f"  Error reading {pdf_path.name}: {e}")
            continue

        policy_type = _detect_policy_type(pdf_path.name)

        for page_num, page in enumerate(reader.pages):
            text = page.extract_text()
            if not text or not text.strip():
                continue

            chunks = _chunk_text(text)
            for chunk_text in chunks:
                try:
                    embedding = embed_text(chunk_text)
                except Exception as e:
                    print(f"  Embedding error on chunk {chunk_id}: {e}")
                    continue

                points.append(PointStruct(
                    id=str(uuid.uuid4()),
                    vector=embedding,
                    payload={
                        "text": chunk_text,
                        "source_file": pdf_path.name,
                        "page_number": page_num + 1,
                        "chunk_id": chunk_id,
                        "policy_type": policy_type,
                    },
                ))
                chunk_id += 1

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
    ingest_pdfs()
