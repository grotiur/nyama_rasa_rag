"""Construit l'index vectoriel à partir de knowledge/*.md."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from actions.rag.index import build_index  # noqa: E402

if __name__ == "__main__":
    embeddings, chunks = build_index()
    print(f"Index prêt : {len(chunks)} passages, dim={embeddings.shape[1]}")
