"""Langfuse tracing client for observability. All calls are wrapped in try/except
so monitoring failures never crash the application."""
from langfuse import Langfuse
from app.config import Config

_client = None


def _get_client() -> Langfuse | None:
    """Lazy-init Langfuse client singleton."""
    global _client
    if _client is None:
        try:
            _client = Langfuse(
                public_key=Config.LANGFUSE_PUBLIC_KEY,
                secret_key=Config.LANGFUSE_SECRET_KEY,
                host=Config.LANGFUSE_HOST,
            )
        except Exception:
            return None
    return _client


def create_trace(session_id: str, user_input: str):
    """Create a new Langfuse trace for a user request.

    Args:
        session_id: The user's session ID.
        user_input: The raw user query.

    Returns:
        A Langfuse trace object, or None if tracing is unavailable.
    """
    try:
        client = _get_client()
        if not client:
            return None
        trace = client.trace(
            name="retailco-query",
            session_id=session_id,
            input=user_input,
            metadata={"app": "retailco-agent"},
        )
        return trace
    except Exception:
        return None


def log_span(trace, name: str, input_data, output_data):
    """Log a span within a trace (e.g., guardrail check, intent classification).

    Args:
        trace: The parent Langfuse trace.
        name: Name of the span (e.g., 'input_validation', 'intent_classification').
        input_data: The input to this step.
        output_data: The output of this step.
    """
    try:
        if trace is None:
            return None
        span = trace.span(
            name=name,
            input=input_data if isinstance(input_data, (str, dict)) else str(input_data),
            output=output_data if isinstance(output_data, (str, dict)) else str(output_data),
        )
        return span
    except Exception:
        return None


def log_generation(trace, name: str, model: str, input_text: str,
                   output_text: str, tokens_in: int = 0, tokens_out: int = 0):
    """Log an LLM generation within a trace.

    Args:
        trace: The parent Langfuse trace.
        name: Name of the generation step.
        model: Model name used.
        input_text: Prompt sent to the model.
        output_text: Model response.
        tokens_in: Input token count.
        tokens_out: Output token count.
    """
    try:
        if trace is None:
            return None
        generation = trace.generation(
            name=name,
            model=model,
            input=input_text,
            output=output_text,
            usage={
                "input": tokens_in,
                "output": tokens_out,
                "total": tokens_in + tokens_out,
            },
        )
        return generation
    except Exception:
        return None


def finalize_trace(trace, output, metadata: dict = None):
    """Finalize a trace with the final output and metadata.

    Args:
        trace: The Langfuse trace to finalize.
        output: The final response output.
        metadata: Additional metadata dict.
    """
    try:
        if trace is None:
            return
        trace.update(
            output=output if isinstance(output, (str, dict)) else str(output),
            metadata=metadata or {},
        )
        # Flush to ensure data is sent
        client = _get_client()
        if client:
            client.flush()
    except Exception:
        pass


def shutdown():
    """Flush and shut down the Langfuse client."""
    try:
        client = _get_client()
        if client:
            client.flush()
    except Exception:
        pass
