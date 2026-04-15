"""Gemini API client with automatic model fallback."""
import streamlit as st
from google import genai
from google.genai import types
from app.config import Config

_client = None


def get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=Config.GOOGLE_API_KEY)
    return _client


def get_active_lite_model():
    """Returns the current lite model — user may have overridden via sidebar."""
    try:
        if st.session_state.get("force_primary_model", False):
            return Config.PRIMARY_MODEL
        return st.session_state.get("active_lite_model", Config.LITE_MODEL)
    except Exception:
        return Config.LITE_MODEL


def generate(prompt: str, model: str = None, temperature: float = 0.3, max_tokens: int = 4000) -> str:
    """Generate text with automatic model fallback for lite model failures."""
    client = get_client()
    target_model = model or Config.PRIMARY_MODEL

    try:
        response = client.models.generate_content(
            model=target_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
            ),
        )
        return response.text
    except Exception as e:
        if target_model == Config.LITE_MODEL and target_model != Config.PRIMARY_MODEL:
            try:
                st.session_state["active_lite_model"] = Config.PRIMARY_MODEL
                st.toast(f"⚠️ {Config.LITE_MODEL} unavailable — falling back to {Config.PRIMARY_MODEL}", icon="⚠️")
            except Exception:
                pass
            return generate(prompt, model=Config.PRIMARY_MODEL, temperature=temperature, max_tokens=max_tokens)
        raise


def generate_json(prompt: str, model: str = None, temperature: float = 0.1) -> str:
    """Generate with JSON response mime type."""
    client = get_client()
    target_model = model or Config.PRIMARY_MODEL

    try:
        response = client.models.generate_content(
            model=target_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=2000,
                response_mime_type="application/json",
            ),
        )
        return response.text
    except Exception as e:
        if target_model == Config.LITE_MODEL and target_model != Config.PRIMARY_MODEL:
            try:
                st.session_state["active_lite_model"] = Config.PRIMARY_MODEL
                st.toast(f"⚠️ {Config.LITE_MODEL} unavailable — falling back to {Config.PRIMARY_MODEL}", icon="⚠️")
            except Exception:
                pass
            return generate_json(prompt, model=Config.PRIMARY_MODEL, temperature=temperature)
        raise
