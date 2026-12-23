import json
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
KNOWLEDGE_DIR = ROOT / "knowledge"
INDEX_DIR = ROOT / "data" / "index"
EMBED_PATH = INDEX_DIR / "embeddings.npy"
CHUNKS_PATH = INDEX_DIR / "chunks.json"
MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

_model = None


def get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer

        _model = SentenceTransformer(MODEL_NAME)
    return _model


def embed_texts(texts: List[str]) -> np.ndarray:
    vectors = get_model().encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return np.asarray(vectors, dtype=np.float32)


def build_index(knowledge_dir: Path = KNOWLEDGE_DIR, index_dir: Path = INDEX_DIR) -> Tuple[np.ndarray, List[Dict[str, str]]]:
    from .chunk import load_knowledge

    chunks = load_knowledge(knowledge_dir)
    embeddings = embed_texts([c["text"] for c in chunks])
    index_dir.mkdir(parents=True, exist_ok=True)
    np.save(EMBED_PATH, embeddings)
    CHUNKS_PATH.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    return embeddings, chunks


def load_or_build() -> Tuple[np.ndarray, List[Dict[str, str]]]:
    if EMBED_PATH.exists() and CHUNKS_PATH.exists():
        embeddings = np.load(EMBED_PATH)
        chunks = json.loads(CHUNKS_PATH.read_text(encoding="utf-8"))
        if len(chunks) == embeddings.shape[0]:
            return embeddings, chunks
    return build_index()
