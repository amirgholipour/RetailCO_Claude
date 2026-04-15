"""RetailCo Architecture Tab — Mermaid diagrams for system documentation."""
import streamlit as st
import streamlit_mermaid as stmd


def render_architecture():
    """Render architecture diagrams using Mermaid."""
    st.header("System Architecture")

    # =========================================================================
    # 1. End-to-End Data Flow
    # =========================================================================
    st.subheader("End-to-End Data Flow")
    st.caption("Complete request lifecycle from user query to response delivery.")

    stmd.st_mermaid("""
flowchart TB
    User([User]) --> InputGuard[Input Guardrails]

    subgraph InputGuard[Input Guardrails]
        RL[Rate Limiter]
        PII[PII Detection]
        INJ[Injection Detection]
        TOP[Topic Boundary]
    end

    InputGuard --> Cache{Redis Semantic Cache}
    Cache -- Cache Hit --> OutputGuard
    Cache -- Cache Miss --> Router

    Router[Router Agent\ngemini-flash-lite] --> PolicyAgent[Policy Agent]
    Router --> ProductAgent[Product Agent]
    Router --> OrderAgent[Order Agent]
    Router --> GeneralAgent[General Agent]

    subgraph MCP[MCP Servers - stdio transport]
        PolicyMCP[Policy MCP Server]
        ProductMCP[Product MCP Server]
        OrderMCP[Order MCP Server]
    end

    PolicyAgent -- MCPServerAdapter --> PolicyMCP
    ProductAgent -- MCPServerAdapter --> ProductMCP
    OrderAgent -- MCPServerAdapter --> OrderMCP

    PolicyMCP --> QdrantPolicies[(Qdrant\nPolicies)]
    ProductMCP --> QdrantProducts[(Qdrant\nProducts)]
    OrderMCP --> SAPAPI[SAP API]
    GeneralAgent --> LLM[Gemini LLM]

    QdrantPolicies --> OutputGuard
    QdrantProducts --> OutputGuard
    SAPAPI --> OutputGuard
    LLM --> OutputGuard

    OutputGuard[Output Guardrails] --> User

    Langfuse[Langfuse Observability] -.-> Router
    Langfuse -.-> PolicyAgent
    Langfuse -.-> ProductAgent
    Langfuse -.-> OrderAgent
    SQLite[(SQLite Metrics)] -.-> Router
""")

    # =========================================================================
    # 2. Agent Reasoning Loop
    # =========================================================================
    st.subheader("Agent Reasoning Loop")
    st.caption("Sequence of operations from query to response with ReAct-style tool use.")

    stmd.st_mermaid("""
sequenceDiagram
    participant U as User
    participant IG as Input Guardrails
    participant R as Router Agent
    participant S as Specialist Agent
    participant MCP as MCP Server (stdio)
    participant H as HyDE Generator
    participant DB as Qdrant / SAP API
    participant OG as Output Guardrails

    U->>IG: Submit query
    IG->>IG: PII mask + injection check + rate limit + topic check
    IG->>R: Validated query

    R->>R: Classify intent (gemini-flash-lite)
    R->>S: Route to specialist

    loop ReAct Loop
        S->>S: Reason about next action
        S->>MCP: Call tool via MCP protocol
        MCP->>H: Generate hypothetical document
        H->>DB: Dense + Sparse search
        DB-->>MCP: Retrieved context
        MCP-->>S: Tool result
        S->>S: Evaluate if answer is sufficient
    end

    S->>OG: Draft response
    OG->>OG: PII scrub + output validation
    OG-->>U: Final response with sources
""")

    # =========================================================================
    # 3. Security Architecture
    # =========================================================================
    st.subheader("Security Architecture")
    st.caption("OWASP LLM Top-10 mitigations applied at each processing stage.")

    stmd.st_mermaid("""
flowchart LR
    subgraph Pre["Pre-Processing"]
        LLM01[LLM01: Prompt Injection\nDetection]
        LLM02a[LLM02: Input PII\nMasking]
        LLM04[LLM04: Rate\nLimiting]
        LLM06[LLM06: Prompt Leakage\nPrevention]
    end

    subgraph Process["Processing"]
        LLM09[LLM09: Misinformation\nGrounded RAG]
        TOPIC[Topic Boundary\nEnforcement]
    end

    subgraph Post["Post-Processing"]
        LLM02b[LLM02: Output PII\nScrubbing]
        LLM05[LLM05: Output\nValidation]
    end

    Pre --> Process --> Post
""")

    # =========================================================================
    # 4. Hybrid Search Strategy
    # =========================================================================
    st.subheader("Hybrid Search Strategy")
    st.caption("Dense + Sparse retrieval with Reciprocal Rank Fusion for optimal recall.")

    stmd.st_mermaid("""
flowchart TB
    Q[User Query] --> HyDE[HyDE Generator\nHypothetical Document]
    HyDE --> Dense[Dense Embedding\ngemini text-embedding]
    HyDE --> Sparse[Sparse BM25\nKeyword Tokens]

    Dense --> DSearch[Dense Vector Search\nQdrant HNSW]
    Sparse --> SSearch[Sparse Vector Search\nQdrant BM25 Index]

    DSearch --> RRF[Reciprocal Rank Fusion\nRRF Score = 1/k+rank]
    SSearch --> RRF

    RRF --> TopK[Top-K Results\nRe-ranked by RRF Score]
""")
