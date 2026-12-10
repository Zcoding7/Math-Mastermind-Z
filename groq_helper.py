import os
import streamlit as st
from openai import OpenAI

GROQ_URL = "https://api.groq.com/openai/v1"
MODELS = [
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "llama-3.3-70b-versatile"
]

def generate_response(
    prompt: str,
    temperature: float = 0.1,
    max_tokens: int = 1024,
    custom_key: str = ""
) -> str:
    key = custom_key.strip() or os.getenv("GROQ_API_KEY")
    if not key:
        try:
            key = st.secrets.get("GROQ_API_KEY", "")
        except Exception:
            key = ""

    if not key or key == "YOUR_GROQ_API_KEY":
        return "Error: GROQ_API_KEY missing. Add it to Streamlit Secrets or enter it in the sidebar."

    c = OpenAI(api_key=key, base_url=GROQ_URL)
    last_err = None

    for m in MODELS:
        try:
            extra = {"reasoning_effort": "low"} if "gpt-oss" in m else {}
            r = c.chat.completions.create(
                model=m,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
                **extra,
            )
            text = r.choices[0].message.content
            if text and text.strip():
                return text
            last_err = Exception(f"{m} gave an empty answer")
        except Exception as e:
            last_err = e

    return (
        "Groq model failed.\n"
        f"Tried models: {MODELS}\n"
        "Fix:\n"
        "1) Wait a minute and try again (the free plan has per-minute rate limits).\n"
        "2) Pick another active model from https://console.groq.com/docs/models and update MODELS in groq_helper.py.\n"
        f"Details: {type(last_err).__name__}: {last_err}"
    )
