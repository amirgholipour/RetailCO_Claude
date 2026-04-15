"""RetailCo Enterprise AI Agent — CrewAI Flow orchestration with MCP servers."""
import re
import json
import sys
import time
from pathlib import Path

from crewai import Agent, Task, Crew
from crewai.flow.flow import Flow, start, listen, router

from app.config import Config
from app.models.gemini_client import generate_json
from app.guardrails.input_guard import validate_input
from app.guardrails.output_guard import validate_output
from app.guardrails.topic_boundary import check_topic_boundary
from app.guardrails.rate_limiter import check_rate_limit
from app.cache.semantic_cache import check_semantic_cache, store_semantic_cache
from app.monitoring.langfuse_client import create_trace, log_span, finalize_trace
from app.monitoring.metrics_store import log_request

SOURCE_PATTERN = re.compile(r"\[Source:\s*([^\]]+)\]")

INTENT_PROMPT = """You are a query classifier for RetailCo, an online retail store.
Classify the following customer query into exactly one intent category.

Categories:
- "policy" — questions about return policy, shipping policy, warranty, refunds, loyalty program, store policies
- "product" — questions about products, catalog, pricing, availability, specifications, comparisons
- "order" — questions about order status, tracking, delivery updates, order history
- "general" — greetings, general help, store hours, contact info, or anything that doesn't fit above

Customer query: {query}

Respond with JSON: {{"intent": "<category>"}}"""


# ---------------------------------------------------------------------------
# MCP Server tool loading
# ---------------------------------------------------------------------------
# The project root is needed to locate MCP server scripts
_PROJECT_ROOT = str(Path(__file__).resolve().parent.parent.parent)


def _load_mcp_tools(server_module: str) -> list:
    """Load tools from an MCP server using CrewAI's MCPServerAdapter.

    Falls back to legacy @tool imports if MCP loading fails (e.g. missing deps).

    Args:
        server_module: Dotted module path (e.g. 'app.mcp_servers.policy_server')

    Returns:
        List of CrewAI-compatible tool objects.
    """
    try:
        from crewai_tools import MCPServerAdapter
        from mcp import StdioServerParameters

        server_params = StdioServerParameters(
            command=sys.executable,
            args=["-m", server_module],
            cwd=_PROJECT_ROOT,
        )
        adapter = MCPServerAdapter(server_params=server_params)
        tools = adapter.tools
        if tools:
            return tools
    except Exception:
        pass

    # Fallback: import the legacy @tool functions directly
    return _load_legacy_tools(server_module)


def _load_legacy_tools(server_module: str) -> list:
    """Fallback: import legacy @tool decorated functions."""
    tools = []
    try:
        if "policy" in server_module:
            from app.tools.policy_search import policy_search
            tools.append(policy_search)
        elif "product" in server_module:
            from app.tools.product_search import product_search
            from app.tools.product_filter import product_filter
            tools.extend([product_search, product_filter])
        elif "order" in server_module:
            from app.tools.order_status import order_status
            tools.append(order_status)
    except Exception:
        pass
    return tools


# Cache loaded tools at module level to avoid re-spawning MCP servers per request
_policy_tools = None
_product_tools = None
_order_tools = None


def _get_policy_tools() -> list:
    global _policy_tools
    if _policy_tools is None:
        _policy_tools = _load_mcp_tools("app.mcp_servers.policy_server")
    return _policy_tools


def _get_product_tools() -> list:
    global _product_tools
    if _product_tools is None:
        _product_tools = _load_mcp_tools("app.mcp_servers.product_server")
    return _product_tools


def _get_order_tools() -> list:
    global _order_tools
    if _order_tools is None:
        _order_tools = _load_mcp_tools("app.mcp_servers.order_server")
    return _order_tools


# ---------------------------------------------------------------------------
# CrewAI Flow
# ---------------------------------------------------------------------------
class RetailCoFlow(Flow):
    """Main orchestration flow for RetailCo customer service agent."""

    @start()
    def validate_input_step(self):
        """Run input guardrails: PII masking, injection detection, rate limiting."""
        query = self.state.get("query", "")
        session_id = self.state.get("session_id", "anonymous")
        self.state["start_time"] = time.time()
        self.state["tokens_in"] = 0
        self.state["tokens_out"] = 0

        # Create Langfuse trace
        trace = create_trace(session_id, query)
        self.state["trace"] = trace

        # Rate limit check
        allowed, remaining = check_rate_limit(session_id)
        if not allowed:
            self.state["blocked"] = True
            self.state["block_reason"] = "rate_limit_exceeded"
            self.state["response"] = "You've exceeded the maximum number of requests. Please try again later."
            self.state["agent"] = "guardrail"
            self.state["sources"] = []
            return "blocked"

        # Input validation (PII mask + injection detection)
        validation = validate_input(query)
        log_span(trace, "input_validation", query, validation)

        if validation["blocked"]:
            self.state["blocked"] = True
            self.state["block_reason"] = validation["block_reason"]
            self.state["response"] = "I'm sorry, but I can't process that request. Please rephrase your question."
            self.state["agent"] = "guardrail"
            self.state["sources"] = []
            return "blocked"

        # Topic boundary check
        on_topic, reason = check_topic_boundary(query)
        if not on_topic:
            self.state["blocked"] = True
            self.state["block_reason"] = f"off_topic:{reason}"
            self.state["response"] = (
                "I'm RetailCo's customer service assistant and can only help with "
                "product inquiries, orders, returns, policies, and other retail-related questions. "
                "How can I assist you with your RetailCo needs?"
            )
            self.state["agent"] = "guardrail"
            self.state["sources"] = []
            return "blocked"

        self.state["masked_query"] = validation["masked"]
        self.state["pii_map"] = validation.get("pii_map", {})
        self.state["blocked"] = False
        self.state["block_reason"] = ""
        return "validated"

    @router(validate_input_step)
    def route_query(self):
        """Route to the appropriate handler based on intent classification."""
        if self.state.get("blocked"):
            return "blocked"

        query = self.state.get("masked_query", self.state.get("query", ""))
        trace = self.state.get("trace")

        # Check semantic cache
        cache_result = check_semantic_cache(query)
        if cache_result:
            self.state["response"] = cache_result["response"]
            self.state["sources"] = cache_result.get("sources", [])
            self.state["agent"] = cache_result.get("agent", "cached")
            self.state["cache_hit"] = True
            log_span(trace, "semantic_cache_hit", query, cache_result["response"])
            return "cached"

        self.state["cache_hit"] = False

        # Classify intent with Gemini Flash Lite
        try:
            prompt = INTENT_PROMPT.format(query=query)
            result = generate_json(prompt, model=Config.LITE_MODEL, temperature=0.1)
            intent_data = json.loads(result)
            intent = intent_data.get("intent", "general").lower()
            if intent not in ("policy", "product", "order", "general"):
                intent = "general"
        except Exception:
            intent = "general"

        self.state["intent"] = intent
        log_span(trace, "intent_classification", query, intent)
        return intent

    @listen("blocked")
    def handle_blocked(self):
        """Handle blocked requests — response already set in validation."""
        return self.state.get("response", "Request blocked.")

    @listen("cached")
    def handle_cached(self):
        """Handle cache hits — response already set from cache."""
        return self.state.get("response", "")

    @listen("policy")
    def handle_policy(self):
        """Handle policy-related queries with a dedicated policy agent via MCP."""
        query = self.state.get("masked_query", self.state.get("query", ""))
        trace = self.state.get("trace")

        agent = Agent(
            role="RetailCo Policy Specialist",
            goal="Provide accurate, helpful answers about RetailCo store policies using official policy documents.",
            backstory=(
                "You are a knowledgeable RetailCo policy specialist. You have access to all "
                "official policy documents including return policies, shipping policies, warranty "
                "terms, loyalty programs, and more. Always cite your sources."
            ),
            tools=_get_policy_tools(),
            llm=f"gemini/{Config.PRIMARY_MODEL}",
            verbose=False,
        )

        task = Task(
            description=(
                f"Answer this customer's policy question accurately using the policy search tool. "
                f"Include [Source: filename, Page X] references.\n\n"
                f"Customer question: {query}"
            ),
            expected_output="A clear, accurate answer with source references from RetailCo policy documents.",
            agent=agent,
        )

        crew = Crew(agents=[agent], tasks=[task], verbose=False)
        result = crew.kickoff()

        response = str(result)
        self.state["agent"] = "policy"
        self.state["response"] = response
        self.state["sources"] = SOURCE_PATTERN.findall(response)
        log_span(trace, "policy_agent", query, response)
        return response

    @listen("product")
    def handle_product(self):
        """Handle product-related queries with a dedicated product agent via MCP."""
        query = self.state.get("masked_query", self.state.get("query", ""))
        trace = self.state.get("trace")

        agent = Agent(
            role="RetailCo Product Specialist",
            goal="Help customers find products, check availability, compare options, and get detailed product information.",
            backstory=(
                "You are RetailCo's product expert. You can search the full product catalog, "
                "filter by category/price/stock, and provide detailed product information. "
                "Always include product IDs and source references."
            ),
            tools=_get_product_tools(),
            llm=f"gemini/{Config.PRIMARY_MODEL}",
            verbose=False,
        )

        task = Task(
            description=(
                f"Help the customer with their product query using the product search and filter tools. "
                f"Include [Source: Product Catalog, ID X] references.\n\n"
                f"Customer question: {query}"
            ),
            expected_output="Detailed product information with source references from the RetailCo catalog.",
            agent=agent,
        )

        crew = Crew(agents=[agent], tasks=[task], verbose=False)
        result = crew.kickoff()

        response = str(result)
        self.state["agent"] = "product"
        self.state["response"] = response
        self.state["sources"] = SOURCE_PATTERN.findall(response)
        log_span(trace, "product_agent", query, response)
        return response

    @listen("order")
    def handle_order(self):
        """Handle order-related queries with a dedicated order agent via MCP."""
        query = self.state.get("masked_query", self.state.get("query", ""))
        trace = self.state.get("trace")

        agent = Agent(
            role="RetailCo Order Specialist",
            goal="Help customers check order status, track deliveries, and resolve order-related questions.",
            backstory=(
                "You are RetailCo's order management specialist with access to the SAP order system. "
                "You can look up any order by its ID and provide real-time status updates. "
                "Always include [Source: SAP API] references."
            ),
            tools=_get_order_tools(),
            llm=f"gemini/{Config.PRIMARY_MODEL}",
            verbose=False,
        )

        task = Task(
            description=(
                f"Help the customer with their order query using the order status tool. "
                f"Include [Source: SAP API] references.\n\n"
                f"Customer question: {query}"
            ),
            expected_output="Order status details with source references from the SAP system.",
            agent=agent,
        )

        crew = Crew(agents=[agent], tasks=[task], verbose=False)
        result = crew.kickoff()

        response = str(result)
        self.state["agent"] = "order"
        self.state["response"] = response
        self.state["sources"] = SOURCE_PATTERN.findall(response)
        log_span(trace, "order_agent", query, response)
        return response

    @listen("general")
    def handle_general(self):
        """Handle general queries with a conversational agent (no tools)."""
        query = self.state.get("masked_query", self.state.get("query", ""))
        trace = self.state.get("trace")

        agent = Agent(
            role="RetailCo Customer Service Representative",
            goal="Provide friendly, helpful responses to general customer service inquiries for RetailCo.",
            backstory=(
                "You are a friendly RetailCo customer service representative. You help with "
                "general questions, greetings, and guide customers to the right resources. "
                "You represent RetailCo, an online retail store."
            ),
            tools=[],
            llm=f"gemini/{Config.PRIMARY_MODEL}",
            verbose=False,
        )

        task = Task(
            description=(
                f"Respond helpfully to this general customer inquiry. Be friendly and "
                f"professional as a RetailCo representative.\n\n"
                f"Customer message: {query}"
            ),
            expected_output="A friendly, helpful response from a RetailCo customer service representative.",
            agent=agent,
        )

        crew = Crew(agents=[agent], tasks=[task], verbose=False)
        result = crew.kickoff()

        response = str(result)
        self.state["agent"] = "general"
        self.state["response"] = response
        self.state["sources"] = []
        log_span(trace, "general_agent", query, response)
        return response

    @listen(handle_blocked, handle_cached, handle_policy, handle_product, handle_order, handle_general)
    def format_response(self):
        """Apply output guardrails, cache result, log metrics, and return final response."""
        response = self.state.get("response", "")
        query = self.state.get("masked_query", self.state.get("query", ""))
        session_id = self.state.get("session_id", "anonymous")
        agent_name = self.state.get("agent", "unknown")
        trace = self.state.get("trace")
        cache_hit = self.state.get("cache_hit", False)
        blocked = self.state.get("blocked", False)
        block_reason = self.state.get("block_reason", "")

        # Output guardrails
        if not blocked:
            response = validate_output(response)

        # Extract sources
        sources = self.state.get("sources", [])
        if not sources:
            sources = SOURCE_PATTERN.findall(response)

        # Calculate latency
        start_time = self.state.get("start_time", time.time())
        latency_ms = (time.time() - start_time) * 1000

        # Store in semantic cache (skip if blocked or already cached)
        if not blocked and not cache_hit:
            store_semantic_cache(query, response, sources, agent_name)

        # Finalize Langfuse trace
        metadata = {
            "agent": agent_name,
            "cache_hit": cache_hit,
            "blocked": blocked,
            "latency_ms": latency_ms,
        }
        finalize_trace(trace, response, metadata)

        # Log to metrics store
        try:
            log_request(
                session_id=session_id,
                query=query,
                agent=agent_name,
                tokens_in=self.state.get("tokens_in", 0),
                tokens_out=self.state.get("tokens_out", 0),
                latency_ms=latency_ms,
                cache_hit=cache_hit,
                blocked=blocked,
                block_reason=block_reason,
                model=Config.PRIMARY_MODEL,
            )
        except Exception:
            pass

        # Build final result
        result = {
            "response": response,
            "sources": sources,
            "agent": agent_name,
            "metadata": {
                "cache_hit": cache_hit,
                "blocked": blocked,
                "block_reason": block_reason,
                "model": Config.PRIMARY_MODEL,
                "latency_ms": round(latency_ms, 2),
                "tokens_in": self.state.get("tokens_in", 0),
                "tokens_out": self.state.get("tokens_out", 0),
            },
        }

        self.state["final_result"] = result
        return result


def process_query(query: str, session_id: str) -> dict:
    """Process a customer query through the RetailCo AI agent flow.

    Args:
        query: The customer's question or message.
        session_id: Unique session identifier for tracking.

    Returns:
        Dict with response, sources, agent, and metadata.
    """
    try:
        flow = RetailCoFlow()
        flow.state["query"] = query
        flow.state["session_id"] = session_id
        result = flow.kickoff()

        # The final result is stored in state by format_response
        final = flow.state.get("final_result")
        if final:
            return final

        # Fallback if state wasn't set properly
        if isinstance(result, dict):
            return result

        return {
            "response": str(result) if result else "I'm sorry, I couldn't process your request.",
            "sources": [],
            "agent": flow.state.get("agent", "unknown"),
            "metadata": {
                "cache_hit": flow.state.get("cache_hit", False),
                "blocked": flow.state.get("blocked", False),
                "block_reason": flow.state.get("block_reason", ""),
                "model": Config.PRIMARY_MODEL,
                "latency_ms": 0.0,
                "tokens_in": 0,
                "tokens_out": 0,
            },
        }

    except Exception as e:
        return {
            "response": "I apologize, but I encountered an error processing your request. Please try again.",
            "sources": [],
            "agent": "error",
            "metadata": {
                "cache_hit": False,
                "blocked": False,
                "block_reason": "",
                "model": Config.PRIMARY_MODEL,
                "latency_ms": 0.0,
                "tokens_in": 0,
                "tokens_out": 0,
                "error": str(e),
            },
        }
