"""RetailCo AI Support Agent — Streamlit Entry Point."""
import streamlit as st
import uuid

st.set_page_config(
    page_title="RetailCo AI Support Agent",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Session state init
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())[:8]
if "messages" not in st.session_state:
    st.session_state.messages = []
if "force_primary_model" not in st.session_state:
    st.session_state.force_primary_model = False
if "active_lite_model" not in st.session_state:
    from app.config import Config
    st.session_state.active_lite_model = Config.LITE_MODEL
if "blocked_count" not in st.session_state:
    st.session_state.blocked_count = 0
if "pii_count" not in st.session_state:
    st.session_state.pii_count = 0

# Sidebar
from app.config import Config

with st.sidebar:
    st.title("Settings")

    st.subheader("Model Status")
    active_lite = st.session_state.get("active_lite_model", Config.LITE_MODEL)
    if active_lite == Config.PRIMARY_MODEL:
        st.warning(f"Lite model unavailable, using: {Config.PRIMARY_MODEL}")
    else:
        st.success(f"Lite: {active_lite}")
    st.info(f"Primary: {Config.PRIMARY_MODEL}")

    st.session_state.force_primary_model = st.toggle(
        "Force Primary Model for all calls",
        value=st.session_state.force_primary_model,
    )

    st.divider()
    st.subheader("Session Info")
    st.text(f"Session: {st.session_state.session_id}")
    st.text(f"Messages: {len(st.session_state.messages)}")

    if st.button("Clear Cache"):
        from app.cache.redis_client import cache_flush
        try:
            cache_flush()
            st.success("Cache cleared!")
        except Exception:
            st.warning("Redis not available")

    if st.button("New Session"):
        st.session_state.session_id = str(uuid.uuid4())[:8]
        st.session_state.messages = []
        st.session_state.blocked_count = 0
        st.session_state.pii_count = 0
        st.rerun()

    st.divider()
    st.subheader("Security Log")
    st.text(f"Blocked: {st.session_state.blocked_count}")
    st.text(f"PII detected: {st.session_state.pii_count}")

# Main tabs
tab1, tab2, tab3, tab4 = st.tabs(["Chat", "Dashboard", "Architecture", "Components & Why"])

with tab1:
    from app.tabs.chat import render_chat
    render_chat()

with tab2:
    from app.tabs.dashboard import render_dashboard
    render_dashboard()

with tab3:
    from app.tabs.architecture import render_architecture
    render_architecture()

with tab4:
    from app.tabs.components import render_components
    render_components()
