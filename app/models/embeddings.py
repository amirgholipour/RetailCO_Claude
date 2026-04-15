"""Embedding model wrapper using Google Gemini."""
from google import genai
from app.config import Config

_client = None
EMBEDDING_MODEL = "models/embedding-001"
EMBEDDING_DIM = 768


def get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=Config.GOOGLE_API_KEY)
    return _client


def embed_text(text: str) -> list[float]:
    """Embed a single text string."""
    client = get_client()
    result = client.models.embed_content(model=EMBEDDING_MODEL, content=text)
    return result.embeddings[0].values


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed multiple texts in batch."""
    client = get_client()
    results = []
    for i in range(0, len(texts), 100):
        batch = texts[i:i + 100]
        for text in batch:
            result = client.models.embed_content(model=EMBEDDING_MODEL, content=text)
            results.append(result.embeddings[0].values)
    return results
