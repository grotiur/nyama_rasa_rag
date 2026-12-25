from pathlib import Path
from typing import Dict, List


def chunk_language(path: Path) -> str:
    name = path.name.lower()
    if name.endswith(".en.md") or path.parent.name.lower() in {"en", "english"}:
        return "en"
    return "fr"


def _push_chunk(
    chunks: List[Dict[str, str]],
    text: str,
    source: str,
    title: str,
    language: str,
) -> None:
    body = (text or "").strip()
    if not body:
        return
    chunks.append(
        {
            "text": body,
            "source": source,
            "title": title or source,
            "language": language,
        }
    )


def split_markdown(
    text: str, source: str, language: str = "fr", max_chars: int = 900
) -> List[Dict[str, str]]:
    blocks = [b.strip() for b in text.replace("\r\n", "\n").split("\n\n") if b.strip()]
    chunks: List[Dict[str, str]] = []
    title = source
    for block in blocks:
        if block.startswith("#"):
            title = block.lstrip("#").strip() or source
            continue
        if len(block) <= max_chars:
            _push_chunk(chunks, block, source, title, language)
            continue
        sentences = [s.strip() for s in block.replace("\n", " ").split(". ") if s.strip()]
        buffer = ""
        for sentence in sentences:
            piece = sentence if sentence.endswith(".") else f"{sentence}."
            candidate = f"{buffer} {piece}".strip() if buffer else piece
            if len(candidate) > max_chars and buffer:
                _push_chunk(chunks, buffer, source, title, language)
                buffer = piece
            else:
                buffer = candidate
        _push_chunk(chunks, buffer, source, title, language)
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
