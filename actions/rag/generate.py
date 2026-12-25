import os
from typing import Dict, List, Optional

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

ALREADY = {
    "fr": "Je vous ai déjà répondu sur ce point. Voici l'essentiel :",
    "en": "I already answered that. Here is the key point:",
}


def fallback_text(language: str) -> str:
    return FALLBACK.get(language, FALLBACK["fr"])


def _format_hit(hit: Dict, include_title: bool = True) -> str:
    title = (hit.get("title") or "").strip()
    text = (hit.get("text") or "").strip()
    if include_title and title and title.lower() not in text.lower():
        return f"{title}\n{text}"
    return text


def _overview_answer(hits: List[Dict], language: str) -> str:
    definition = next(
        (
            hit
            for hit in hits
            if "plateforme web" in (hit.get("text") or "").lower()
            or "point-of-sale management platform" in (hit.get("text") or "").lower()
        ),
        None,
    )
    operations = next(
        (
            hit
            for hit in hits
            if "centralise les opérations" in (hit.get("text") or "").lower()
            or "centralizes operations" in (hit.get("text") or "").lower()
        ),
        None,
    )
    if definition is None:
        definition = hits[0]
    parts = [_format_hit(definition, include_title=False)]
    if operations and operations is not definition:
        parts.append(_format_hit(operations, include_title=False))
    # Un seul saut de ligne : Rasa découpe sinon la réponse en deux messages.
    return "\n".join(part for part in parts if part)


def extractive_answer(
    hits: List[Dict], language: str = "fr", already_answered: bool = False
) -> str:
    if not hits:
        return fallback_text(language)
    topic = hits[0].get("topic")
    if topic == "overview":
        text = _overview_answer(hits, language)
        if already_answered:
            prefix = ALREADY.get(language, ALREADY["fr"])
            return f"{prefix}\n{text}"
        return text
    selected = [hits[0]]
    if topic == "account":
        register_hit = next(
            (
                hit
                for hit in hits
                if "register" in (hit.get("text") or "").lower()
            ),
            None,
        )
        if register_hit:
            selected = [register_hit]
    elif (
        not already_answered
        and len(hits) > 1
        and hits[1].get("score", 0) >= hits[0].get("score", 0) - 0.04
        and hits[1].get("source") == hits[0].get("source")
    ):
        selected.append(hits[1])
    text = "\n\n".join(
        _format_hit(hit, include_title=(index == 0))
        for index, hit in enumerate(selected)
    )
    if len(text) > 800:
        text = text[:800].rsplit(" ", 1)[0] + "…"
    if already_answered:
        prefix = ALREADY.get(language, ALREADY["fr"])
        return f"{prefix}\n{text}"
    return text


def llm_messages(
    question: str,
    hits: List[Dict],
    language: str = "fr",
    history: Optional[str] = None,
    already_answered: bool = False,
    profile: Optional[Dict] = None,
) -> List[str]:
    text = llm_answer(
        question,
        hits,
        language,
        history=history,
        already_answered=already_answered,
        profile=profile,
    )
    if "|||" in text:
        return [part.strip() for part in text.split("|||") if part.strip()]
    return [part.strip() for part in text.split("\n") if part.strip()]


def llm_answer(
    question: str,
    hits: List[Dict],
    language: str = "fr",
    history: Optional[str] = None,
    already_answered: bool = False,
    profile: Optional[Dict] = None,
) -> str:
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key or not hits:
        from ..dialogue import compose_reply

        return "\n".join(
            compose_reply(
                question,
                hits,
                language,
                profile or {},
                already_answered=already_answered,
            )
        )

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
    history_block = f"PREVIOUS TURN:\n{history}\n\n" if history else ""
    repeat_line = (
        "The user already received this information. Give a shorter reminder, do not repeat a long answer.\n"
        if already_answered
        else ""
    )
    profile = profile or {}
    profile_line = (
        f"USER PROFILE: industry={profile.get('industry') or 'unknown'}; "
        f"has_account={profile.get('has_account') or 'unknown'}."
    )
    prompt = (
        "You are the Nyama assistant, speaking like a helpful human advisor. "
        f"{lang_line} Do not invent facts. Answer the CURRENT question, not a previous one. "
        "Use 2 to 4 short messages, separated by |||. "
        "Adapt the answer to the user profile when it is known. "
        "If the user has no account yet, end with a short invitation to create an account "
        "at https://nyama-app.com/register or request a demo at https://nyama-app.com/demos. "
        "If the context does not contain the answer, "
        f'reply exactly: "{refuse}"\n'
        f"{repeat_line}{profile_line}\n"
        f"{history_block}"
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
            content = " ".join(
                str(p.get("text", p) if isinstance(p, dict) else p) for p in content
            )
        text = str(content or "").strip()
        if text:
            return text
        from ..dialogue import compose_reply

        return "\n".join(
            compose_reply(
                question, hits, language, profile or {}, already_answered=already_answered
            )
        )
    except Exception:
        from ..dialogue import compose_reply

        return "\n".join(
            compose_reply(
                question, hits, language, profile or {}, already_answered=already_answered
            )
        )
