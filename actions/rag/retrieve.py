from typing import Dict, List, Optional

import numpy as np

from .index import embed_texts, load_or_build
from .query import (
    chunk_matches_topic,
    detect_topic,
    expanded_query,
    expanded_tokens,
    retrieval_query,
)

_cache = {"embeddings": None, "chunks": None}


def reset_cache() -> None:
    _cache["embeddings"] = None
    _cache["chunks"] = None


def _store():
    if _cache["embeddings"] is None:
        embeddings, chunks = load_or_build()
        _cache["embeddings"] = embeddings
        _cache["chunks"] = chunks
    return _cache["embeddings"], _cache["chunks"]


INDUSTRY_ALIASES = {
    "restaurant": ("restaurant", "restaurants"),
    "agence": ("agence", "agences", "agency", "travel"),
    "quincaillerie": ("quincaillerie", "quincailleries", "hardware"),
    "pharmacie": ("pharmacie", "pharmacies", "pharmacy"),
    "boulangerie": ("boulangerie", "boulangeries", "bakery"),
}


def _industry_bonus(query: str, chunk_text: str) -> float:
    query_l = (query or "").lower()
    chunk_l = (chunk_text or "").lower()
    mentioned = [
        name
        for name, aliases in INDUSTRY_ALIASES.items()
        if any(alias in query_l for alias in aliases)
    ]
    if not mentioned:
        return 0.0
    if any(alias in chunk_l for name in mentioned for alias in INDUSTRY_ALIASES[name]):
        return 0.16
    return -0.08


def _is_definition_chunk(text: str) -> bool:
    lowered = (text or "").lower()
    return "plateforme web" in lowered or "point-of-sale management platform" in lowered


def _is_operations_chunk(text: str) -> bool:
    lowered = (text or "").lower()
    return "centralise les opérations" in lowered or "centralizes operations" in lowered


def _lexical_score(query: str, chunk: Dict) -> float:
    query_tokens = set(expanded_tokens(query))
    if not query_tokens:
        return 0.0
    haystack = f"{chunk.get('title', '')} {chunk.get('text', '')}"
    doc_tokens = set(expanded_tokens(haystack))
    overlap = len(query_tokens & doc_tokens) / len(query_tokens)
    return min(1.0, overlap)


def _is_services_chunk(text: str) -> bool:
    lowered = (text or "").lower()
    return (
        "les services nyama" in lowered
        or "nyama services" in lowered
        or "propose ces services" in lowered
        or "offers these services" in lowered
    )


def _is_services_overview(text: str) -> bool:
    lowered = (text or "").lower()
    return "les services nyama couvrent" in lowered or "nyama services cover" in lowered


def _is_demo_process_chunk(text: str) -> bool:
    lowered = (text or "").lower()
    return (
        "la demande se fait en 3 étapes" in lowered
        or "the request takes 3 steps" in lowered
        or "démo guidée" in lowered
        or "guided demo" in lowered
    )


MODULE_PREFIXES = {
    "notifications": ("notifications :", "notifications:"),
    "catalog": ("catalogue :", "catalog:"),
    "orders": ("ventes et commandes :", "sales and orders:"),
    "invoicing": ("facturation :", "invoicing:"),
    "suppliers": ("fournisseurs et achats :", "suppliers and purchases:"),
    "accounting": ("comptabilité :", "accounting:"),
    "team": ("équipe :", "team:"),
    "dashboards": ("tableaux de bord :", "dashboards:"),
    "chatbot": ("conversation et chatbot :", "conversation and chatbot:"),
    "promotions": ("promotions et campagnes :", "promotions and campaigns:"),
    "loyalty": ("fidélisation :", "loyalty:"),
    "stock": ("stock et entrepôts :", "stock and warehouses:"),
}


def _is_module_chunk(text: str, topic: Optional[str]) -> bool:
    prefixes = MODULE_PREFIXES.get(topic or "")
    if not prefixes:
        return False
    lowered = (text or "").lower()
    return any(lowered.startswith(prefix) for prefix in prefixes)


def retrieve(
    query: str,
    top_k: int = 4,
    min_score: float = 0.34,
    language: str = None,
    last_question: Optional[str] = None,
    profile_hint: Optional[str] = None,
) -> List[Dict]:
    embeddings, chunks = _store()
    search_query = retrieval_query(query, last_question=last_question)
    topic = detect_topic(search_query)
    ranked_query = search_query
    if profile_hint and profile_hint.lower() not in ranked_query.lower():
        ranked_query = f"{ranked_query} {profile_hint}".strip()
    embed_query = expanded_query(ranked_query)
    if topic == "overview":
        embed_query = (
            f"{embed_query} Nyama plateforme présentation point de vente"
            if language != "en"
            else f"{embed_query} Nyama platform overview point of sale"
        )
    elif topic == "services":
        embed_query = (
            f"{embed_query} services Nyama modules fonctionnalités point de vente"
            if language != "en"
            else f"{embed_query} Nyama services modules features point of sale"
        )
    elif topic == "demo":
        embed_query = (
            f"{embed_query} démo Nyama demande 3 étapes sans carte bancaire"
            if language != "en"
            else f"{embed_query} Nyama demo request 3 steps no bank card"
        )
    query_vec = embed_texts([embed_query])[0]
    cosine_scores = embeddings @ query_vec

    ranked = []
    for idx, cosine in enumerate(cosine_scores):
        chunk = chunks[int(idx)]
        lexical = _lexical_score(ranked_query, chunk)
        topic_bonus = 0.22 if topic and chunk_matches_topic(chunk.get("text", ""), topic) else 0.0
        topic_penalty = 0.18 if topic and not chunk_matches_topic(chunk.get("text", ""), topic) else 0.0
        if topic == "overview" and _is_definition_chunk(chunk.get("text", "")):
            topic_bonus += 0.18
        elif topic == "overview" and _is_operations_chunk(chunk.get("text", "")):
            topic_bonus += 0.08
        if topic == "services" and _is_services_overview(chunk.get("text", "")):
            topic_bonus += 0.30
        elif topic == "services" and _is_services_chunk(chunk.get("text", "")):
            topic_bonus += 0.10
        if topic == "demo" and _is_demo_process_chunk(chunk.get("text", "")):
            topic_bonus += 0.28
        if _is_module_chunk(chunk.get("text", ""), topic):
            topic_bonus += 0.28
        industry_bonus = _industry_bonus(ranked_query, chunk.get("text", ""))
        hybrid = (
            0.62 * float(cosine)
            + 0.28 * lexical
            + topic_bonus
            - topic_penalty
            + industry_bonus
        )
        ranked.append((hybrid, float(cosine), lexical, int(idx)))
    ranked.sort(key=lambda item: item[0], reverse=True)

    def collect(lang_filter: str = None, require_topic: bool = True) -> List[Dict]:
        results = []
        for hybrid, cosine, lexical, idx in ranked:
            chunk = chunks[idx]
            if lang_filter and chunk.get("language") != lang_filter:
                continue
            if require_topic and topic and not chunk_matches_topic(chunk.get("text", ""), topic):
                continue
            topic_match = bool(topic and chunk_matches_topic(chunk.get("text", ""), topic))
            if topic_match:
                if cosine < 0.24 and lexical < 0.28:
                    continue
            elif cosine < min_score and lexical < 0.45:
                continue
            if hybrid < min_score - 0.08 and not topic_match:
                continue
            item = dict(chunk)
            item["score"] = round(hybrid, 4)
            item["cosine"] = round(cosine, 4)
            item["topic"] = topic
            results.append(item)
            if len(results) >= max(top_k * 2, 6):
                break
        if not results:
            return []
        best = results[0]["score"]
        focused = [hit for hit in results if hit["score"] >= best - 0.08]
        if topic == "overview":
            definition = next(
                (hit for hit in results if _is_definition_chunk(hit.get("text", ""))),
                None,
            )
            operations = next(
                (hit for hit in results if _is_operations_chunk(hit.get("text", ""))),
                None,
            )
            ordered = []
            for hit in (definition, operations):
                if hit and hit not in ordered:
                    ordered.append(hit)
            if ordered:
                return ordered[: max(top_k, 1)]
        if topic == "services":
            overview = next(
                (hit for hit in results if _is_services_overview(hit.get("text", ""))),
                None,
            ) or next(
                (hit for hit in results if _is_services_chunk(hit.get("text", ""))),
                None,
            )
            if overview:
                others = [hit for hit in focused if hit is not overview]
                return [overview] + others[: max(top_k - 1, 0)]
        if topic == "demo":
            process = next(
                (hit for hit in results if _is_demo_process_chunk(hit.get("text", ""))),
                None,
            )
            if process:
                others = [hit for hit in focused if hit is not process]
                return [process] + others[: max(top_k - 1, 0)]
        module_hit = next(
            (hit for hit in results if _is_module_chunk(hit.get("text", ""), topic)),
            None,
        )
        if module_hit:
            others = [hit for hit in focused if hit is not module_hit]
            return [module_hit] + others[: max(top_k - 1, 0)]
        return focused[: max(top_k, 1)]

    preferred = language if language in {"fr", "en"} else None
    hits = collect(preferred, require_topic=True) if preferred else collect(None, True)
    if not hits and preferred:
        hits = collect(None, True)
    if not hits:
        hits = collect(preferred, require_topic=False) if preferred else collect(None, False)
    if not hits and preferred:
        hits = collect(None, False)
    return hits
