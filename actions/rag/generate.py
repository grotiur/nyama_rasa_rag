import os
from typing import Dict, List

import requests

FALLBACK = {
    "fr": (
        "Je ne dispose pas de cette information dans la documentation Nyama. "
        "Contactez le support : support@nyama-app.com ou https://nyama-app.com/contact"
    ),
    "en": (
        "I do not have that information in the Nyama documentation. "
        "Please contact support: support@nyama-app.com or https://nyama-app.com/contact"
    ),
}


def fallback_text(language: str) -> str:
    return FALLBACK.get(language, FALLBACK["fr"])


def extractive_answer(hits: List[Dict], language: str = "fr") -> str:
    if not hits:
        return fallback_text(language)
    parts = []
    for hit in hits[:3]:
        parts.append(hit["text"].strip())
    text = "\n\n".join(parts)
    if len(text) > 900:
        text = text[:900].rsplit(" ", 1)[0] + "…"
    return text


def llm_answer(question: str, hits: List[Dict], language: str = "fr") -> str:
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key or not hits:
        return extractive_answer(hits, language)

    context = "\n\n".join(
        f"[{i + 1}] {hit.get('title', '')}\n{hit['text']}" for i, hit in enumerate(hits)
    )
    model = os.getenv("OPENROUTER_MODEL", "inclusionai/ling-3.2-flash:free")
    url = os.getenv("OPENROUTER_URL", "https://openrouter.ai/api/v1/chat/completions")
    lang_line = (
        "Answer in English, clearly, using ONLY the CONTEXT."
        if language == "en"
        else "Réponds en français, clairement et uniquement avec le CONTEXTE."
    )
    refuse = fallback_text(language)
    prompt = (
        "You are the Nyama assistant. "
        f"{lang_line} Do not invent facts. If the context does not contain the answer, "
        f'reply exactly: "{refuse}"\n\n'
        f"CONTEXT:\n{context}\n\nQUESTION: {question}"
    )
    try:
        response = requests.post(
            url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://nyama-app.com",
                "X-Title": "Nyama Rasa RAG",
            },
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 400,
            },
            timeout=25,
        )
        data = response.json()
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        if isinstance(content, list):
            content = " ".join(str(p.get("text", p) if isinstance(p, dict) else p) for p in content)
        text = str(content or "").strip()
        return text or extractive_answer(hits, language)
    except Exception:
        return extractive_answer(hits, language)
