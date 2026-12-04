"""Document processing for the swappable RAG chatbot engine.

Business-agnostic: loads supported documents from a folder (recursively),
parses and strips YAML frontmatter, cleans the text, splits it into
overlapping chunks, and attaches stable metadata to every chunk.
The result is consumed by the standalone ingestion command (embeddings
and Qdrant storage are later pipeline stages).

YAML frontmatter parsing uses PyYAML; everything else uses only the Python
standard library, so this component runs in any Python environment and is
easy to audit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from datetime import date, datetime

import yaml

SUPPORTED_EXTENSIONS = {".txt", ".md"}

DEFAULT_CHUNK_SIZE = 500
DEFAULT_CHUNK_OVERLAP = 50


class FrontmatterError(ValueError):
    """Raised for malformed or unsafe YAML frontmatter."""

    def __init__(self, filename: str, reason: str) -> None:
        self.filename = filename
        self.reason = reason
        super().__init__(f"Frontmatter error in {filename}: {reason}")


class BusinessIDMismatchError(ValueError):
    """Raised when frontmatter business_id doesn't match the ingestion target."""

    def __init__(self, filename: str, frontmatter_id: str, expected_id: str) -> None:
        self.filename = filename
        self.frontmatter_id = frontmatter_id
        self.expected_id = expected_id
        super().__init__(
            f"Business ID mismatch in {filename}: "
            f"frontmatter declares {frontmatter_id!r}, expected {expected_id!r}"
        )


class InactiveDocumentError(Exception):
    """Raised when a document's status is not active."""

    def __init__(self, status: str) -> None:
        self.status = status
        super().__init__(f"Inactive document (status: {status})")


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
    document_id: str | None = None
    document_type: str | None = None
    category: str | None = None
    status: str | None = None
    last_updated: str | None = None
    source_documents: list[str] | None = None


def discover_files(folder_path: str | Path) -> list[Path]:
    """Return sorted supported files in a folder (recursive).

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
        for path in folder.rglob("*")
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    )


def extract_frontmatter(text: str) -> tuple[dict[str, Any] | None, str]:
    """Extract YAML frontmatter from the top of a document.

    Returns ``(frontmatter_dict, body_without_frontmatter)``.
    If no frontmatter is present, returns ``(None, full_text)``.

    Raises :class:`FrontmatterError` for missing closing delimiters,
    invalid YAML, or a non-mapping YAML value.
    """
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None, text

    # Find the closing frontmatter delimiter.
    closing_index: int | None = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            closing_index = i
            break

    if closing_index is None:
        raise FrontmatterError("", "Missing closing frontmatter delimiter (---)")

    yaml_text = "\n".join(lines[1:closing_index])
    body = "\n".join(lines[closing_index + 1 :])

    try:
        parsed = yaml.safe_load(yaml_text)
    except yaml.YAMLError as exc:
        raise FrontmatterError("", f"Invalid YAML in frontmatter: {exc}") from exc

    if parsed is None:
        # Empty frontmatter (---\n---\n).
        return None, body

    if not isinstance(parsed, dict):
        raise FrontmatterError("", "Frontmatter must be a YAML mapping (key-value pairs)")

    return parsed, body


def _extract_title(path: Path, text: str) -> str:
    """Human-readable source title: looks for the first Markdown H1, else the
    filename stem. Callers prefer frontmatter ``title`` when present."""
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


def _normalize_scalar(value: Any) -> Any:
    """Convert YAML-parsed date/datetime to ISO strings for payload safety."""
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return value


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
    """Load, clean, and chunk one file and attach metadata to every chunk.

    Reads the file once, parses and strips YAML frontmatter, then chunks
    the body text. Frontmatter metadata (document_id, document_type,
    category, status, last_updated, source_documents) is preserved on each
    chunk when present.

    Raises:
        FrontmatterError: if the frontmatter is malformed.
        BusinessIDMismatchError: if frontmatter business_id disagrees with
            the ingestion target business_id.
        InactiveDocumentError: if the document status is not active.
    """
    if relative_path is None:
        relative_path = path.name
    text = path.read_text(encoding="utf-8")
    try:
        frontmatter, body = extract_frontmatter(text)
    except FrontmatterError as exc:
        raise FrontmatterError(relative_path, exc.reason) from exc

    # Business ID safety: frontmatter-declared business_id must match target.
    fm_business_id = frontmatter.get("business_id") if frontmatter else None
    if fm_business_id is not None and fm_business_id != business_id:
        raise BusinessIDMismatchError(relative_path, str(fm_business_id), business_id)

    # Status filtering: skip documents whose status is not active.
    status = frontmatter.get("status") if frontmatter else None
    if status is not None and status != "active":
        raise InactiveDocumentError(str(status))

    # Source title: frontmatter title > H1 > filename stem.
    title = frontmatter.get("title") if frontmatter else None
    if title:
        source_title = str(title).strip()
    else:
        source_title = _extract_title(path, body)

    # Clean and chunk the body only; frontmatter never enters embedded text.
    cleaned = clean_text(body)
    chunks = split_text(cleaned, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    source_id = _source_id(business_id, relative_path)

    return [
        DocumentChunk(
            content=chunk,
            business_id=business_id,
            source_filename=path.name,
            source_title=source_title,
            chunk_index=index,
            source_id=source_id,
            document_id=frontmatter.get("document_id") if frontmatter else None,
            document_type=frontmatter.get("document_type") if frontmatter else None,
            category=frontmatter.get("category") if frontmatter else None,
            status=frontmatter.get("status") if frontmatter else None,
            last_updated=_normalize_scalar(frontmatter.get("last_updated")) if frontmatter else None,
            source_documents=frontmatter.get("source_documents") if frontmatter else None,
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
    reason, inactive documents are skipped with a reason, and per-file
    processing errors are recorded without stopping the whole run.

    Frontmatter parsing errors and business-ID mismatches are NOT caught
    here — they propagate to abort the entire ingestion run before any
    cloud writes occur.
    """
    folder = Path(folder_path)
    if not folder.exists():
        raise FileNotFoundError(f"Knowledge-base folder not found: {folder}")
    if not folder.is_dir():
        raise NotADirectoryError(f"Not a directory: {folder}")

    all_files = sorted(path for path in folder.rglob("*") if path.is_file())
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
        except InactiveDocumentError as exc:
            skipped.append((path.name, f"status: {exc.status}"))
            continue
        except (FrontmatterError, BusinessIDMismatchError):
            raise  # Abort: do not treat as a skip, do not reach cloud writes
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
    except (FrontmatterError, BusinessIDMismatchError) as exc:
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
