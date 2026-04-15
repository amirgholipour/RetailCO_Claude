"""RetailCo Chat Tab — Conversational interface with voice input."""
import io
import streamlit as st


def render_chat():
    """Render the chat tab with message history, voice input, and text input."""
    st.header("RetailCo AI Support Agent")

    # --- Display chat history ---
    for msg in st.session_state.messages:
        role = msg.get("role", "user")
        content = msg.get("content", "")

        with st.chat_message(role):
            st.markdown(content)

            if role == "assistant":
                # Expandable sources section
                sources = msg.get("sources", [])
                if sources:
                    with st.expander("Sources", expanded=False):
                        for src in sources:
                            if isinstance(src, dict):
                                file_name = src.get("file", "Unknown")
                                page = src.get("page", "")
                                detail = src.get("detail", "")
                                line = f"**{file_name}**"
                                if page:
                                    line += f" — Page {page}"
                                if detail:
                                    line += f" — {detail}"
                                st.markdown(f"- {line}")
                            else:
                                st.markdown(f"- {src}")

                # Metadata row
                meta = msg.get("metadata", {})
                if meta:
                    cols = st.columns(4)
                    cols[0].caption(f"Latency: {meta.get('latency_ms', 0):.0f} ms")
                    cols[1].caption(f"Agent: {meta.get('agent', 'N/A')}")
                    cols[2].caption(f"Cache: {'Hit' if meta.get('cache_hit') else 'Miss'}")
                    if meta.get("blocked"):
                        cols[3].caption(f"Blocked: {meta.get('block_reason', 'yes')}")
                    else:
                        cols[3].caption("Blocked: No")

    # --- Voice input ---
    with st.expander("Voice Input", expanded=False):
        audio_data = st.audio_input("Speak your question")
        if audio_data is not None:
            try:
                import speech_recognition as sr

                recognizer = sr.Recognizer()
                audio_bytes = audio_data.read()
                audio_file = io.BytesIO(audio_bytes)
                with sr.AudioFile(audio_file) as source:
                    audio = recognizer.record(source)

                transcription = recognizer.recognize_google(audio)
                st.success(f"Transcription: {transcription}")

                if st.button("Send voice query", key="voice_send"):
                    _process_and_display(transcription)
            except ImportError:
                st.error("speech_recognition library not available. Install it with: pip install SpeechRecognition")
            except Exception as e:
                st.error(f"Could not transcribe audio: {e}")

    # --- Text input ---
    user_input = st.chat_input("Ask about products, orders, policies, or anything RetailCo...")
    if user_input:
        _process_and_display(user_input)


def _process_and_display(query: str):
    """Send query to the agent, update session state, and rerun to display."""
    # Append user message
    st.session_state.messages.append({"role": "user", "content": query})

    with st.chat_message("user"):
        st.markdown(query)

    # Process with agent
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                from app.agents.crew import process_query

                result = process_query(query, st.session_state.session_id)

                response = result.get("response", "Sorry, I could not generate a response.")
                sources = result.get("sources", [])
                agent = result.get("agent", "unknown")
                metadata = result.get("metadata", {})

                # Track security counters
                if metadata.get("blocked"):
                    st.session_state.blocked_count = st.session_state.get("blocked_count", 0) + 1
                pii_map = result.get("pii_map", {})
                if pii_map:
                    st.session_state.pii_count = st.session_state.get("pii_count", 0) + 1

                # Build assistant message record
                assistant_msg = {
                    "role": "assistant",
                    "content": response,
                    "sources": sources,
                    "metadata": {
                        "latency_ms": metadata.get("latency_ms", 0),
                        "agent": agent,
                        "cache_hit": metadata.get("cache_hit", False),
                        "blocked": metadata.get("blocked", False),
                        "block_reason": metadata.get("block_reason", ""),
                    },
                }
                st.session_state.messages.append(assistant_msg)

                # Render response
                st.markdown(response)

                # Sources
                if sources:
                    with st.expander("Sources", expanded=False):
                        for src in sources:
                            if isinstance(src, dict):
                                file_name = src.get("file", "Unknown")
                                page = src.get("page", "")
                                detail = src.get("detail", "")
                                line = f"**{file_name}**"
                                if page:
                                    line += f" — Page {page}"
                                if detail:
                                    line += f" — {detail}"
                                st.markdown(f"- {line}")
                            else:
                                st.markdown(f"- {src}")

                # Metadata
                cols = st.columns(4)
                cols[0].caption(f"Latency: {metadata.get('latency_ms', 0):.0f} ms")
                cols[1].caption(f"Agent: {agent}")
                cols[2].caption(f"Cache: {'Hit' if metadata.get('cache_hit') else 'Miss'}")
                if metadata.get("blocked"):
                    cols[3].caption(f"Blocked: {metadata.get('block_reason', 'yes')}")
                else:
                    cols[3].caption("Blocked: No")

            except Exception as e:
                error_msg = f"An error occurred while processing your request: {e}"
                st.error(error_msg)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_msg,
                    "sources": [],
                    "metadata": {"latency_ms": 0, "agent": "error", "cache_hit": False, "blocked": False},
                })
