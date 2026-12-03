"""Document processing for the swappable RAG chatbot ingestion pipeline.

Business-agnostic: loads supported documents from a folder, cleans the text,
splits it into overlapping chunks, and attaches stable metadata to every
chunk. The result is consumed by the standalone ingestion command (embeddings
and Qdrant storage are later pipeline stages).

No external dependencies: only the Python standard library is used, so this
component runs in any Python environment and is easy to audit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

SUPPORTED_EXTENSIONS = {".txt", ".md"}

DEFAULT_CHUNK_SIZE = 500
DEFAULT_CHUNK_OVERLAP = 50


@dataclass(frozen=True)
class DocumentChunk:
    """A single text chunk with the metadata needed downstream.

    All metadata fields are populated by the processor and are safe to store
    in a vector payload. No secrets or personal data are included.
    """

    content: str
    business_id: str
    source_filename: str
    source_title: str
    chunk_index: int
    source_id: str


def discover_files(folder_path: str | Path) -> list[Path]:
    """Return sorted supported files in a folder (non-recursive).

    Raises FileNotFoundError / NotADirectoryError for invalid input so the
    caller can validate the folder before processing.
    """
    folder = Path(folder_path)
    if not folder.exists():
        raise FileNotFoundError(f"Knowledge-base folder not found: {folder}")
    if not folder.is_dir():
        raise NotADirectoryError(f"Not a directory: {folder}")
    return sorted(
        path
        for path in folder.iterdir()
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    )


def _extract_title(path: Path, text: str) -> str:
    """Human-readable source title: first Markdown H1, else the filename stem."""
    if path.suffix.lower() == ".md":
        match = re.match(r"^#\s+(.+)$", text.strip(), flags=re.MULTILINE)
        if match:
            return match.group(1).strip()
    return path.stem.replace("_", " ").replace("-", " ").title()


def clean_text(text: str) -> str:
    """Clean extracted text deterministically.

    Normalizes line endings, trims each line, collapses runs of blank lines
    into a single blank line (paragraph separator), and strips the result.
    Paragraph breaks are preserved so downstream chunking can split on them.
    """
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.strip() for line in text.split("\n")]
    collapsed: list[str] = []
    previous_blank = False
    for line in lines:
        is_blank = line == ""
        if is_blank and previous_blank:
            continue
        collapsed.append(line)
        previous_blank = is_blank
    text = "\n".join(collapsed)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _split_paragraphs(text: str) -> list[str]:
    return [paragraph.strip() for paragraph in text.split("\n\n") if paragraph.strip()]


def _best_cut(block: str, chunk_size: int) -> int:
    """Return a split index <= chunk_size, preferring a sentence boundary."""
    window = block[:chunk_size]
    sentence_end = max(
        window.rfind(". "),
        window.rfind("? "),
        window.rfind("! "),
    )
    if sentence_end != -1:
        return sentence_end + 2  # include the punctuation and the following space
    space = window.rfind(" ")
    return space if space != -1 else chunk_size


def split_text(
    text: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[str]:
    """Split text into overlapping chunks.

    Strategy: fill each chunk with whole paragraphs up to chunk_size. When a
    paragraph would overflow, start a new chunk seeded with an overlap tail
    from the previous chunk so context is not lost at boundaries. A paragraph
    larger than chunk_size is split at sentence boundaries, then by
    characters as a last resort.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if not 0 <= chunk_overlap < chunk_size:
        raise ValueError("chunk_overlap must be non-negative and smaller than chunk_size")

    chunks: list[str] = []
    current = ""

    def flush(block: str) -> None:
        """Append a block to chunks, splitting it if it exceeds chunk_size."""
        while len(block) > chunk_size:
            cut = _best_cut(block, chunk_size)
            chunks.append(block[:cut].strip())
            start = cut - chunk_overlap if chunk_overlap and cut > chunk_overlap else cut
            block = block[start:]
        if block.strip():
            chunks.append(block.strip())

    for paragraph in _split_paragraphs(text):
        addition = ("\n\n" + paragraph) if current else paragraph
        if current and len(current) + len(addition) > chunk_size:
            flush(current)
            tail = current[-chunk_overlap:] if chunk_overlap else ""
            current = (tail + "\n\n" + paragraph) if tail else paragraph
        else:
            current = current + addition if current else paragraph
    flush(current)
    return chunks


def _source_id(business_id: str, relative_path: str) -> str:
    """Stable, deterministic document identifier derived from business ID and path."""
    return hashlib.sha256(f"{business_id}:{relative_path}".encode("utf-8")).hexdigest()


def process_file(
    path: Path,
    business_id: str,
    relative_path: str | None = None,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[DocumentChunk]:
    """Load, clean, and chunk one file and attach metadata to every chunk."""
    if relative_path is None:
        relative_path = path.name
    text = path.read_text(encoding="utf-8")
    title = _extract_title(path, text)
    cleaned = clean_text(text)
    chunks = split_text(cleaned, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    source_id = _source_id(business_id, relative_path)
    return [
        DocumentChunk(
            content=chunk,
            business_id=business_id,
            source_filename=path.name,
            source_title=title,
            chunk_index=index,
            source_id=source_id,
        )
        for index, chunk in enumerate(chunks)
    ]


def process_folder(
    folder_path: str | Path,
    business_id: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> tuple[list[DocumentChunk], dict]:
    """Process all supported files in a folder.

    Returns the chunks and a small report dict (files discovered / loaded /
    skipped, chunks created). Every file in the folder is accounted for:
    supported files are processed, unsupported extensions are skipped with a
    reason, and per-file processing errors are recorded without stopping the
    whole run.
    """
    folder = Path(folder_path)
    if not folder.exists():
        raise FileNotFoundError(f"Knowledge-base folder not found: {folder}")
    if not folder.is_dir():
        raise NotADirectoryError(f"Not a directory: {folder}")

    all_files = sorted(path for path in folder.iterdir() if path.is_file())
    chunks: list[DocumentChunk] = []
    skipped: list[tuple[str, str]] = []
    files_loaded = 0

    for path in all_files:
        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            skipped.append((path.name, "unsupported extension"))
            continue
        try:
            chunks.extend(
                process_file(
                    path,
                    business_id,
                    str(path.relative_to(folder)),
                    chunk_size=chunk_size,
                    chunk_overlap=chunk_overlap,
                )
            )
            files_loaded += 1
        except Exception as exc:  # keep processing remaining files
            skipped.append((path.name, f"{type(exc).__name__}: {exc}"))

    report = {
        "business_id": business_id,
        "source_folder": str(folder),
        "files_discovered": len(all_files),
        "files_loaded": files_loaded,
        "files_skipped": len(skipped),
        "skipped_reasons": skipped,
        "chunks_created": len(chunks),
    }
    return chunks, report


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for document processing only (no embeddings, no Qdrant)."""
    parser = argparse.ArgumentParser(
        description="Process business knowledge-base documents into chunks with metadata.",
    )
    parser.add_argument("--source", required=True, help="Folder path containing business documents")
    parser.add_argument("--business-id", required=True, help="Business identifier (routing slug)")
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=DEFAULT_CHUNK_SIZE,
        help="Maximum characters per chunk",
    )
    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=DEFAULT_CHUNK_OVERLAP,
        help="Overlapping characters carried between chunks",
    )
    args = parser.parse_args(argv)

    try:
        chunks, report = process_folder(
            args.source,
            args.business_id,
            chunk_size=args.chunk_size,
            chunk_overlap=args.chunk_overlap,
        )
    except (FileNotFoundError, NotADirectoryError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(report, indent=2))
    for chunk in chunks:
        print(
            f"chunk {chunk.chunk_index:02d} | {chunk.source_filename} | "
            f"{chunk.source_title} | {len(chunk.content)} chars | id={chunk.source_id[:12]}..."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
