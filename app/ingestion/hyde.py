"""HyDE (Hypothetical Document Embeddings) query rewriter.

Generates a hypothetical answer document for a query, which is then
embedded for better semantic search retrieval.
"""
from app.models.gemini_client import generate


HYDE_PROMPT = """You are a RetailCo customer service knowledge base.
Given the customer question below, write a short hypothetical document (2-3 sentences)
that would perfectly answer this question. Write it as if it were an excerpt from
RetailCo's official policy documents or product catalog.

Customer question: {query}

Hypothetical document:"""


def rewrite_query_hyde(query: str) -> str:
    """Generate a hypothetical document from a customer query for better retrieval.

    Args:
        query: The original customer query.

    Returns:
        A hypothetical document string suitable for embedding.
    """
    try:
        prompt = HYDE_PROMPT.format(query=query)
        hypothetical_doc = generate(prompt, temperature=0.3, max_tokens=300)
        return hypothetical_doc.strip()
    except Exception:
        # Fall back to original query if generation fails
        return query
