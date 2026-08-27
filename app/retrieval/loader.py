"""Knowledge base document loader."""
import logging
import re
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


def load_kb_documents(kb_dir: Path | None = None) -> list[dict]:
    """Load all markdown files from the knowledge base directory."""
    from app.config import KB_DIR

    directory = kb_dir or KB_DIR
    documents = []

    if not directory.exists():
        logger.error("Knowledge base directory not found: %s", directory)
        return documents

    for md_file in sorted(directory.rglob("*.md")):
        try:
            content = md_file.read_text(encoding="utf-8")
            relative_path = md_file.relative_to(directory)
            category = relative_path.parts[0] if len(relative_path.parts) > 1 else "root"

            documents.append({
                "filename": md_file.name,
                "path": str(relative_path),
                "category": category,
                "content": content,
                "title": _extract_title(content),
            })
        except Exception as e:
            logger.warning("Failed to load %s: %s", md_file, e)

    logger.info("Loaded %d KB documents", len(documents))
    return documents


def _extract_title(content: str) -> str:
    """Extract the first H1 heading as document title."""
    match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
    return match.group(1).strip() if match else "Untitled"


def chunk_documents(documents: list[dict], chunk_size: int = 1000, overlap: int = 200) -> list[dict]:
    """Chunk documents into smaller pieces for retrieval."""
    chunks = []

    for doc in documents:
        content = doc["content"]
        # Split on --- horizontal rules first (major section boundaries)
        sections = re.split(r"\n---\n", content)

        for section_idx, section in enumerate(sections):
            section = section.strip()
            if not section:
                continue

            # If section is small enough, keep as one chunk
            if len(section) <= chunk_size:
                chunks.append({
                    "document": doc["filename"],
                    "path": doc["path"],
                    "category": doc["category"],
                    "title": doc["title"],
                    "chunk_index": section_idx,
                    "content": section,
                })
            else:
                # Split large sections into smaller chunks
                words = section.split()
                current_chunk = []
                current_len = 0

                for word in words:
                    current_chunk.append(word)
                    current_len += len(word) + 1

                    if current_len >= chunk_size:
                        chunk_text = " ".join(current_chunk)
                        chunks.append({
                            "document": doc["filename"],
                            "path": doc["path"],
                            "category": doc["category"],
                            "title": doc["title"],
                            "chunk_index": section_idx,
                            "content": chunk_text,
                        })
                        # Keep overlap
                        overlap_words = int(overlap / 5)  # approx words
                        current_chunk = current_chunk[-overlap_words:] if overlap_words > 0 else []
                        current_len = sum(len(w) + 1 for w in current_chunk)

                # Remaining content
                if current_chunk:
                    chunks.append({
                        "document": doc["filename"],
                        "path": doc["path"],
                        "category": doc["category"],
                        "title": doc["title"],
                        "chunk_index": section_idx,
                        "content": " ".join(current_chunk),
                    })

    logger.info("Created %d chunks from %d documents", len(chunks), len(documents))
    return chunks
