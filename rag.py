import os

import streamlit as st
from openai import OpenAI

SYSTEM_PROMPT = (
    "You are an assistant for questions about ISRO missions and the MOSDAC "
    "data portal. Answer ONLY using the context provided. If the context "
    "does not contain the answer, say you don't have that information. "
    "Be concise and mention the mission name when relevant."
)


def _setting(name, default=None):
    try:
        if name in st.secrets:
            return st.secrets[name]
    except Exception:
        pass
    return os.getenv(name, default)


def generate_answer(question, chunks):
    api_key = _setting("LLM_API_KEY")
    base_url = _setting("LLM_BASE_URL")
    model = _setting("LLM_MODEL")
    if not (api_key and base_url and model):
        return "LLM is not configured. Set LLM_API_KEY, LLM_BASE_URL and LLM_MODEL."

    context = "\n\n".join(f"[{i + 1}] {c}" for i, c in enumerate(chunks))
    user_prompt = f"Context:\n{context}\n\nQuestion: {question}\n\nAnswer:"

    try:
        client = OpenAI(api_key=api_key, base_url=base_url)
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            max_tokens=400,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        return f"Sorry, the language model call failed: {e}"
def stream_answer(question, chunks):
    api_key = _setting("LLM_API_KEY")
    base_url = _setting("LLM_BASE_URL")
    model = _setting("LLM_MODEL")
    if not (api_key and base_url and model):
        yield "LLM is not configured."
        return
    context = "\n\n".join(f"[{i + 1}] {c}" for i, c in enumerate(chunks))
    user_prompt = f"Context:\n{context}\n\nQuestion: {question}\n\nAnswer:"
    try:
        client = OpenAI(api_key=api_key, base_url=base_url)
        stream = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            max_tokens=250,
            stream=True,
        )
        for part in stream:
            delta = part.choices[0].delta.content
            if delta:
                yield delta
    except Exception as e:
        yield f"Sorry, the language model call failed: {e}"
def llm_configured():
    return all(_setting(k) for k in ("LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL"))