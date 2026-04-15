# RetailCo Enterprise AI Agent — Design Specification

**Date:** 2026-04-15
**Status:** Approved
**Purpose:** Enterprise AI support agent for RetailCo, built for a Lead Data & AI Technical Architect interview demonstration.

---

## 1. System Overview

An autonomous, multi-agent customer support system for RetailCo that retrieves and reasons across three distinct data sources (policy PDFs, product catalog, SAP orders), enforces enterprise-grade security (OWASP LLM Top-10), and provides full observability via monitoring dashboards.

### Tech Stack

| Component | Choice | Rationale |
|---|---|---|
| Orchestration | CrewAI | Multi-agent framework with clear role/goal/tool separation |
| LLM (reasoning) | gemini-3-flash-preview | Free tier, strong reasoning for specialist agents |
| LLM (routing) | gemini-3.1-flash-lite-preview | Fast, cheap classification; auto-fallback to flash-preview if unavailable |
| Vector Store | Qdrant | Native hybrid search (dense + sparse), metadata filtering |
| Cache | Redis | Semantic cache + API response cache + rate limiting |
| Monitoring | Langfuse (local Docker) | Full trace/span logging, token tracking, cost estimation |
| Evaluation | RAGAS | Faithfulness, relevancy, context precision/recall scoring |
| UI | Streamlit | Rapid prototyping, tabs, Plotly charts, voice input |
| Mock API | FastAPI | Mock SAP order status endpoint |
| Embeddings | Google embedding-001 | Native Gemini embedding model, consistent ecosystem |
| PII Detection | Presidio + regex | Microsoft's NER-based PII detection, augmented with regex patterns |

### Model Fallback Mechanism

- On any `gemini-3.1-flash-lite-preview` failure (503, model not found, timeout):
  1. Streamlit toast notification: "Flash Lite unavailable — falling back to Flash Preview"
  2. Automatic retry with `gemini-3-flash-preview`
  3. Sidebar toggle to manually force all calls to `gemini-3-flash-preview`
  4. Current active model displayed in sidebar at all times

---

## 2. Data Layer

### 2.1 Data Assets

| Source | Count | Format | Description |
|---|---|---|---|
| Policy PDFs | 100 | PDF | Returns, Shipping, Warranty, Privacy, Price Match, Gift Cards, Loyalty, Store Credit, Exchange, Layaway, Refund Exceptions, International Shipping, Damaged Goods, etc. |
| Product Catalog | 10,000 | CSV | Columns: product_id, name, category, subcategory, stock, price_aud, description, brand, rating, weight_kg. Categories: Apparel, Electronics, Home, Sports, Beauty, Outdoor, Kitchen, Office, Toys, Pets |
| SAP Orders | 100 | JSON | Statuses: Shipped, Processing, Delivered, Cancelled, Returned, Backordered. Fields: order_id, status, tracking_ref, delivery, customer_id, items, total_aud |
| RAGAS Test Set | 50 | JSON | Question-answer-context triples covering all 3 data sources |

### 2.2 Ingestion Pipeline

**PDFs -> Qdrant (Collection: `policies`)**
1. Load via PyPDFLoader
2. Chunk: RecursiveCharacterTextSplitter (chunk_size=512, overlap=50)
3. Embed: Google embedding-001 (dense) + BM25 (sparse)
4. Store in Qdrant with metadata: source_file, page_number, chunk_id, policy_type

**CSV -> Qdrant (Collection: `products`)**
1. Load with pandas
2. Text representation: concatenate name + category + description + brand
3. Embed: Google embedding-001 (dense) + BM25 (sparse)
4. Store with full row as metadata (product_id as keyword for exact-match)

**SAP Orders -> FastAPI Mock**
1. 100 orders loaded from JSON at startup
2. Served at `/api/sap/v1/orders/{order_id}`
3. Auth: Bearer token + X-Customer-ID headers

### 2.3 HyDE (Hypothetical Document Embeddings)

Before retrieval, the user query is sent to Gemini Flash to generate a hypothetical ideal answer. That answer is embedded and used for similarity search. Improves retrieval for vague/conversational queries.

### 2.4 Hybrid Search Strategy

- **Semantic**: Dense cosine similarity for meaning-based retrieval
- **Keyword**: Sparse BM25 for exact matches (product IDs, order IDs)
- **Fusion**: Reciprocal Rank Fusion (RRF) combines both result sets
- Ensures exact ID lookups AND semantic understanding both work

---

## 3. Agent Architecture

### 3.1 Crew Configuration

**Crew**: "RetailCo Support Crew" (Sequential process)

**Router Agent**
- Role: Customer Intent Classifier
- LLM: gemini-3.1-flash-lite-preview (with fallback)
- Output: JSON `{ "intent": "policy|product|order|general", "entities": [...], "confidence": float }`
- No tools — pure reasoning

**Policy Agent**
- Role: Policy Knowledge Specialist
- LLM: gemini-3-flash-preview
- Tools: PolicySearchTool (HyDE rewrite -> hybrid search Qdrant `policies`)
- Output: Answer + source references (file, page, chunk, relevance score)

**Product Agent**
- Role: Product Catalog Specialist
- LLM: gemini-3-flash-preview
- Tools: ProductSearchTool (HyDE -> hybrid search), ProductFilterTool (metadata filters)
- Output: Answer + product details + source references

**Order Agent**
- Role: Order Status Specialist
- LLM: gemini-3-flash-preview
- Tools: OrderStatusTool (HTTP GET to mock SAP API with auth headers)
- Output: Order details + tracking info + source (SAP API endpoint)

**General Agent**
- Role: RetailCo General Assistant
- LLM: gemini-3-flash-preview
- No tools — handles greetings, deflects off-topic, general help

### 3.2 Reasoning Loop

1. Router Agent classifies intent + extracts entities
2. Appropriate specialist receives the delegated task
3. Specialist uses tools: HyDE rewrite -> search/API call -> observe results
4. Specialist synthesizes answer with citations
5. Response includes structured source references

### 3.3 Source Reference Format

Every response includes:
- **Policy queries**: filename, page number, chunk ID, relevance score
- **Product queries**: product_id, catalog row details
- **Order queries**: SAP API endpoint, order_id

---

## 4. Security — OWASP LLM Top-10 Compliance

### 4.1 Input Guardrails

| Threat | ID | Mitigation |
|---|---|---|
| Prompt Injection | LLM01 | Regex patterns for known injection phrases + Gemini classifier (score > 0.7 = block) + input sandboxing with delimiters |
| Sensitive Info Disclosure | LLM02 | Presidio NER + regex for emails, phones, credit cards, ABNs, addresses. PII masked before reaching agents |
| System Prompt Leakage | LLM06 | System prompts isolated from user input. Deflection response for prompt extraction attempts |
| Misinformation | LLM09 | Agents only answer from retrieved sources. Confidence threshold: top result < 0.6 = refuse |

### 4.2 Output Guardrails

| Threat | ID | Mitigation |
|---|---|---|
| Improper Output Handling | LLM05 | Regex strips code blocks, URLs, script tags. Response length capped at 2000 tokens |
| Unbounded Consumption | LLM04 | 50 requests/hour per session. 30s timeout per query. 4000 token budget per agent. 30-min inactivity expiry |
| Topic Boundary | — | Router classifies off-topic queries -> General Agent deflects. Deny-list + classifier |
| PII in Output | LLM02 | Same PII regex runs on output before display (double protection) |

### 4.3 Audit Trail

All blocked requests logged with: reason, timestamp, session_id, original query (masked). Visible in dashboard.

---

## 5. Caching Strategy (Redis)

### 5.1 Semantic Cache (Tier 1)

- Embed incoming query, check Redis for cached response with cosine similarity > 0.92
- Hit: return cached response (~50ms). Miss: process normally, cache result
- TTL: 1 hour (orders), 24 hours (policy/product)

### 5.2 Data Cache (Tier 2)

- SAP API responses: cached by order_id, TTL 5 minutes
- Product search results: cached by query hash, TTL 1 hour
- Qdrant retrieval results: cached by query hash, TTL 6 hours

### 5.3 Rate Limiting

- Redis INCR/EXPIRE pattern: `ratelimit:{session_id}:{hour_window}`
- Max 50 requests per hour per session

### 5.4 Cache Controls

- Manual flush button in sidebar
- Automatic TTL-based expiry
- Cache hit/miss tracked and displayed on dashboard

---

## 6. Monitoring & Evaluation

### 6.1 Langfuse Tracing

Every request produces a trace with spans:
- `guardrails_input` — PII/injection/topic checks
- `router_agent` — intent classification
- `specialist_agent` — tool calls + reasoning
  - `hyde_rewrite` — query transformation
  - `qdrant_retrieval` or `sap_api_call` — data fetch
- `guardrails_output` — output validation
- `redis_cache_write` — cache storage

Tracked per trace: tokens_in, tokens_out, latency_ms, model, agent, cache_hit, guardrail_flags, retrieval_scores, estimated cost.

### 6.2 RAGAS Evaluation

- 50 pre-built test triples (question, expected answer, expected context)
- Metrics: faithfulness, answer_relevancy, context_precision, context_recall
- Triggered via "Run Evaluation" button in dashboard
- Historical runs stored and compared

### 6.3 Metrics Persistence

- Langfuse stores raw traces
- SQLite aggregates for dashboard queries (hourly/daily/weekly/monthly/yearly rollups)

---

## 7. UI Layout (Streamlit)

### 7.1 Tab Structure

Four tabs: **Chat** | **Dashboard** | **Architecture** | **Components & Why**

### 7.2 Chat Tab

- Chat message history with expandable source references
- Voice input button (browser Web Speech API via speech_recognition)
- Sidebar: model status with fallback toggle, session stats, cache controls, security log

### 7.3 Dashboard Tab (BI-Style, Plotly)

**KPI Cards Row**: Total Requests, Avg Latency, Cache Hit Rate, Token Cost, Unresolved Requests

**Time-Series Charts** (period selector: hourly/daily/weekly/monthly/yearly):
- Requests Over Time (bar chart)
- Token Consumption (stacked bars: input vs output)

**Performance Charts**:
- Latency Distribution (histogram with p50/p90/p99)
- Agent Breakdown (pie chart)
- Cache Hit vs Miss (bar chart over time)

**Security & Quality**:
- Blocked Requests by reason (bar chart)
- Unresolved Requests (data table)
- Retrieval Quality — avg similarity scores over time

### 7.4 Architecture Tab

Three Mermaid.js diagrams:
1. End-to-end data flow
2. Agent reasoning loop
3. Security layer

Each with descriptive text underneath.

### 7.5 Components & Why Tab

Card-style layout per component: Name, Role, Why This Over Alternatives, Trade-offs.
Covers all 10+ components in the stack.

---

## 8. Infrastructure

### 8.1 Docker Compose Services

| Service | Port | Purpose |
|---|---|---|
| streamlit-app | 8501 | Main application |
| mock-sap-api | 8000 | FastAPI mock SAP |
| qdrant | 6333 | Vector database |
| redis | 6379 | Cache + rate limiting |
| langfuse-server | 3000 | Monitoring UI |
| langfuse-db | 5432 | Postgres for Langfuse |

### 8.2 Startup Sequence

1. `docker-compose up -d` — infrastructure services
2. `python -m app.ingestion.ingest_pdfs` — PDFs -> Qdrant
3. `python -m app.ingestion.ingest_catalog` — CSV -> Qdrant
4. `uvicorn mock_sap.main:app --port 8000` — mock SAP API
5. `streamlit run app/main.py` — UI

Single `make run` script orchestrates all steps.

### 8.3 Project Structure

```
RetailCO_Claude/
├── docker-compose.yml
├── .env.example
├── requirements.txt
├── Makefile
├── app/
│   ├── main.py
│   ├── tabs/ (chat.py, dashboard.py, architecture.py, components.py)
│   ├── agents/ (crew.py, router_agent.py, policy_agent.py, product_agent.py, order_agent.py, general_agent.py)
│   ├── tools/ (policy_search.py, product_search.py, product_filter.py, order_status.py)
│   ├── guardrails/ (input_guard.py, output_guard.py, rate_limiter.py, topic_boundary.py)
│   ├── cache/ (semantic_cache.py, redis_client.py)
│   ├── monitoring/ (langfuse_client.py, metrics_store.py, ragas_eval.py)
│   ├── ingestion/ (ingest_pdfs.py, ingest_catalog.py, hyde.py)
│   └── models/ (gemini_client.py, embeddings.py)
├── mock_sap/ (main.py, orders.json)
├── data/ (policies/, catalog.csv, ragas_testset.json)
└── docs/
```

### 8.4 Key Dependencies

```
crewai[tools], google-genai, qdrant-client, redis, langfuse, ragas,
streamlit, streamlit-mermaid, plotly, fastapi, uvicorn, pypdf, pandas,
speechrecognition, presidio-analyzer, presidio-anonymizer
```
