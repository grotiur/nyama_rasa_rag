from pathlib import Path
from typing import Dict, List


def chunk_language(path: Path) -> str:
    name = path.name.lower()
    if name.endswith(".en.md") or path.parent.name.lower() in {"en", "english"}:
        return "en"
    return "fr"


def split_markdown(
    text: str, source: str, language: str = "fr", max_chars: int = 700
) -> List[Dict[str, str]]:
    blocks = [b.strip() for b in text.replace("\r\n", "\n").split("\n\n") if b.strip()]
    chunks: List[Dict[str, str]] = []
    buffer = ""
    title = source
    for block in blocks:
        if block.startswith("#"):
            title = block.lstrip("#").strip() or source
            if buffer.strip():
                chunks.append(
                    {"text": buffer.strip(), "source": source, "title": title, "language": language}
                )
                buffer = ""
            continue
        candidate = f"{buffer}\n\n{block}".strip() if buffer else block
        if len(candidate) > max_chars and buffer:
            chunks.append(
                {"text": buffer.strip(), "source": source, "title": title, "language": language}
            )
            buffer = block
        else:
            buffer = candidate
    if buffer.strip():
        chunks.append(
            {"text": buffer.strip(), "source": source, "title": title, "language": language}
        )
    return chunks


def load_knowledge(knowledge_dir: Path) -> List[Dict[str, str]]:
    chunks: List[Dict[str, str]] = []
    for path in sorted(knowledge_dir.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        chunks.extend(
            split_markdown(text, source=path.name, language=chunk_language(path))
        )
    if not chunks:
        raise FileNotFoundError(f"Aucun document .md dans {knowledge_dir}")
    return chunks
