from typing import Dict, List

import numpy as np

from .index import embed_texts, load_or_build

_cache = {"embeddings": None, "chunks": None}


def _store():
    if _cache["embeddings"] is None:
        embeddings, chunks = load_or_build()
        _cache["embeddings"] = embeddings
        _cache["chunks"] = chunks
    return _cache["embeddings"], _cache["chunks"]


def retrieve(
    query: str, top_k: int = 4, min_score: float = 0.28, language: str = None
) -> List[Dict]:
    embeddings, chunks = _store()
    query_vec = embed_texts([query])[0]
    scores = embeddings @ query_vec
    order = np.argsort(-scores)

    def collect(lang_filter: str = None) -> List[Dict]:
        results = []
        for idx in order:
            if lang_filter and chunks[int(idx)].get("language") != lang_filter:
                continue
            score = float(scores[idx])
            if score < min_score:
                continue
            item = dict(chunks[int(idx)])
            item["score"] = round(score, 4)
            results.append(item)
            if len(results) >= max(top_k, 1):
                break
        return results

    preferred = language if language in {"fr", "en"} else None
    hits = collect(preferred) if preferred else collect()
    if not hits and preferred:
        hits = collect()
    return hits
