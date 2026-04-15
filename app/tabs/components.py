"""RetailCo Components Tab — Technology justification cards."""
import streamlit as st


COMPONENTS = [
    {
        "name": "CrewAI Flows + MCP Servers",
        "role": "Multi-agent orchestration with event-driven routing and interoperable tools",
        "why": (
            "CrewAI Flows provide a structured, event-driven framework for orchestrating multiple "
            "specialist agents with a shared state machine. The router pattern lets us classify intent "
            "once and dispatch to the right agent without complex conditional logic. "
            "Tools are exposed as MCP (Model Context Protocol) servers — each tool domain (policy, "
            "product, order) runs as an independent MCP server that CrewAI agents discover and invoke "
            "via MCPServerAdapter. This decouples tool implementation from agent logic, enables "
            "tool reuse across frameworks, and follows the emerging industry standard for AI tool "
            "interoperability."
        ),
        "alternatives": "LangGraph, AutoGen, custom state machine, Haystack pipelines, inline @tool decorators",
        "tradeoffs": (
            "MCP adds a subprocess per tool domain and the MCP handshake protocol. However, it "
            "provides framework-agnostic tool portability — the same MCP servers work with Claude "
            "Desktop, LangChain, or any MCP client. CrewAI's MCPServerAdapter handles the protocol "
            "transparently."
        ),
    },
    {
        "name": "Google Gemini",
        "role": "Free tier, Flash models for speed, with auto-fallback",
        "why": (
            "Gemini offers a generous free tier sufficient for development and demo workloads. "
            "Flash and Flash-Lite models deliver low-latency responses ideal for customer service, "
            "while the auto-fallback chain ensures availability if a model is temporarily down."
        ),
        "alternatives": "OpenAI GPT-4o, Anthropic Claude, Mistral, Llama via Groq",
        "tradeoffs": (
            "Free tier has rate limits that would not scale to production traffic. Model quality "
            "lags behind GPT-4o and Claude on complex reasoning, but is sufficient for scoped "
            "retail support tasks."
        ),
    },
    {
        "name": "Qdrant",
        "role": "Native hybrid search, metadata filtering",
        "why": (
            "Qdrant natively supports both dense and sparse vectors in a single collection, "
            "enabling true hybrid search without maintaining separate indices. Its payload-based "
            "metadata filtering lets us scope searches by document type, category, or date without "
            "post-retrieval filtering."
        ),
        "alternatives": "Pinecone, Weaviate, Milvus, ChromaDB, pgvector",
        "tradeoffs": (
            "Requires running a separate service (Docker). ChromaDB would be simpler for "
            "prototyping, but lacks native sparse vector and hybrid search support."
        ),
    },
    {
        "name": "Redis",
        "role": "Sub-ms cache reads, semantic cache, rate limiting",
        "why": (
            "Redis delivers sub-millisecond read latency for the semantic cache, making cache-hit "
            "responses nearly instant. Its atomic increment and TTL operations provide a robust "
            "foundation for sliding-window rate limiting without external dependencies."
        ),
        "alternatives": "Memcached, in-process LRU cache, DynamoDB DAX",
        "tradeoffs": (
            "Adds an infrastructure dependency. An in-process cache would be simpler but would "
            "not survive restarts or work across multiple Streamlit workers."
        ),
    },
    {
        "name": "Langfuse",
        "role": "Open-source LLM observability, trace/span hierarchy",
        "why": (
            "Langfuse provides full trace and span hierarchy for every request, making it easy to "
            "debug multi-agent flows. Being open-source and self-hosted, it avoids sending "
            "sensitive customer data to third-party observability platforms."
        ),
        "alternatives": "LangSmith, Helicone, Weights & Biases, OpenTelemetry + Jaeger",
        "tradeoffs": (
            "Self-hosting adds operational burden (Postgres dependency). LangSmith has tighter "
            "LangChain integration but is not open-source and requires external data egress."
        ),
    },
    {
        "name": "RAGAS",
        "role": "RAG evaluation (faithfulness, relevancy, precision, recall)",
        "why": (
            "RAGAS provides standardized, reference-based metrics specifically designed for RAG "
            "systems. Its four core metrics — faithfulness, answer relevancy, context precision, "
            "and context recall — cover both retrieval quality and generation quality in a single "
            "evaluation pass."
        ),
        "alternatives": "DeepEval, TruLens, custom LLM-as-judge, human evaluation",
        "tradeoffs": (
            "RAGAS evaluation requires LLM calls for scoring, adding cost and latency. Ground-truth "
            "answers must be manually curated, limiting scalability of the test set."
        ),
    },
    {
        "name": "HyDE (Hypothetical Document Embeddings)",
        "role": "Bridges vocabulary gap between questions and documents",
        "why": (
            "Customer questions rarely use the same terminology as policy documents. HyDE generates "
            "a hypothetical answer, embeds it, and searches for similar real documents, dramatically "
            "improving recall for natural-language queries against formal documentation."
        ),
        "alternatives": "Query expansion, multi-query retrieval, ColBERT late interaction",
        "tradeoffs": (
            "Adds one extra LLM call per query (mitigated by using Flash-Lite). If the hypothetical "
            "document hallucinates, it can pull irrelevant results, but RRF fusion with sparse "
            "search compensates."
        ),
    },
    {
        "name": "Hybrid Search (Dense + Sparse with RRF)",
        "role": "Dense + Sparse with RRF for IDs and semantics",
        "why": (
            "Dense embeddings capture semantic meaning but miss exact IDs, SKUs, and codes. Sparse "
            "BM25 excels at exact keyword match. Reciprocal Rank Fusion combines both ranked lists, "
            "giving the system strong performance on both semantic queries and ID lookups."
        ),
        "alternatives": "Dense-only search, keyword-only search, learned sparse (SPLADE)",
        "tradeoffs": (
            "Running two searches doubles retrieval compute. RRF is a simple fusion method that "
            "does not learn optimal weights, but it is robust and parameter-free."
        ),
    },
    {
        "name": "Presidio + Regex",
        "role": "NER-based + pattern PII detection for OWASP compliance",
        "why": (
            "Presidio uses spaCy NER models to detect named entities like names and locations, "
            "while regex patterns catch structured PII like credit cards, SSNs, and emails. This "
            "dual approach addresses OWASP LLM02 (Data Leakage) at both input and output stages."
        ),
        "alternatives": "AWS Comprehend PII, Google DLP API, custom regex-only, Phileas",
        "tradeoffs": (
            "Presidio requires a spaCy model download (~500 MB for en_core_web_lg). NER-based "
            "detection can produce false positives on common names that appear in product descriptions."
        ),
    },
    {
        "name": "Streamlit + Plotly",
        "role": "Rapid prototyping + interactive BI charts",
        "why": (
            "Streamlit enables full-stack prototyping in pure Python with zero frontend code. "
            "Plotly provides interactive, publication-quality charts that support hover, zoom, and "
            "export — essential for a monitoring dashboard that stakeholders need to explore."
        ),
        "alternatives": "Gradio, Dash, Panel, React + FastAPI, Retool",
        "tradeoffs": (
            "Streamlit reruns the entire script on each interaction, which can cause latency on "
            "heavy dashboards. It is not suited for production multi-tenant deployments but is "
            "ideal for demos and internal tools."
        ),
    },
]


def render_components():
    """Render technology component justification cards."""
    st.header("Components & Why")
    st.caption("Each technology choice, its role, alternatives considered, and trade-offs.")

    for comp in COMPONENTS:
        with st.expander(f"{comp['name']} — {comp['role']}", expanded=False):
            st.markdown(f"**Why:** {comp['why']}")
            st.markdown(f"**Alternatives considered:** {comp['alternatives']}")
            st.markdown(f"**Trade-offs:** {comp['tradeoffs']}")
