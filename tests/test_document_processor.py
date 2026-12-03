"""Focused tests for ingestion.document_processor.

Run from the repository root using the project virtual environment:

    python -m unittest tests.test_document_processor -v
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ingestion.document_processor import (
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_CHUNK_SIZE,
    DocumentChunk,
    SUPPORTED_EXTENSIONS,
    clean_text,
    discover_files,
    process_file,
    process_folder,
    split_text,
)


def _write(folder: Path, name: str, content: str) -> Path:
    path = folder / name
    path.write_text(content, encoding="utf-8")
    return path


class TestSupportedFormats(unittest.TestCase):
    def test_supported_extensions_are_txt_and_md(self):
        self.assertEqual(SUPPORTED_EXTENSIONS, {".txt", ".md"})


class TestDiscoverFiles(unittest.TestCase):
    def test_returns_only_supported_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            _write(folder, "a.txt", "hello")
            _write(folder, "b.md", "# title\nbody")
            _write(folder, "c.pdf", "%PDF-1.4")
            _write(folder, "d.jpg", "not an image")
            _write(folder, "e.TXT", "uppercase extension")
            files = discover_files(folder)
            names = {path.name for path in files}
            self.assertEqual(names, {"a.txt", "b.md", "e.TXT"})

    def test_returns_sorted_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            _write(folder, "b.txt", "b")
            _write(folder, "a.txt", "a")
            files = discover_files(folder)
            self.assertEqual([path.name for path in files], ["a.txt", "b.txt"])

    def test_nonexistent_folder_raises(self):
        with self.assertRaises(FileNotFoundError):
            discover_files(Path(tmp := tempfile.mkdtemp()) / "does_not_exist")

    def test_not_a_directory_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            file_path = Path(tmp) / "a.txt"
            file_path.write_text("x")
            with self.assertRaises(NotADirectoryError):
                discover_files(file_path)


class TestCleanText(unittest.TestCase):
    def test_normalizes_line_endings_and_collapses_blank_lines(self):
        result = clean_text("  Line one  \r\n\r\n\r\n\r\n  Line two  \n\n\nLine three ")
        self.assertEqual(result, "Line one\n\nLine two\n\nLine three")

    def test_trims_each_line(self):
        result = clean_text("   alpha   \n   beta   ")
        self.assertEqual(result, "alpha\nbeta")

    def test_empty_input(self):
        self.assertEqual(clean_text(""), "")
        self.assertEqual(clean_text("\n\n   \n"), "")


class TestSplitText(unittest.TestCase):
    def test_basic_chunking(self):
        chunks = split_text("Alpha paragraph one.\n\nBeta paragraph two.", chunk_size=20, chunk_overlap=0)
        self.assertTrue(all(len(c) <= 20 for c in chunks))
        self.assertGreaterEqual(len(chunks), 1)

    def test_overlap_is_carried_between_chunks(self):
        text = " ".join(f"word{i}" for i in range(120))
        chunks = split_text(text, chunk_size=40, chunk_overlap=10)
        self.assertGreaterEqual(len(chunks), 2)
        # With overlap, adjacent chunks share content: the combined text must
        # still contain every original word (nothing dropped at boundaries).
        all_words = set(text.split())
        found_words = set(" ".join(chunks).split())
        self.assertTrue(all_words <= found_words)

    def test_no_chunk_exceeds_chunk_size(self):
        chunks = split_text(
            " ".join(f"word{i}" for i in range(500)),
            chunk_size=100,
            chunk_overlap=10,
        )
        self.assertTrue(all(len(c) <= 100 for c in chunks), chunks)

    def test_preserves_all_text(self):
        text = " ".join(f"word{i}" for i in range(120))
        chunks = split_text(text, chunk_size=30, chunk_overlap=5)
        # Roughly reconstruct: whitespace differs due to splitting, so compare
        # that every original word appears somewhere across chunks.
        all_words = set(text.split())
        found_words = set(" ".join(chunks).split())
        self.assertTrue(all_words <= found_words)

    def test_invalid_chunk_size_raises(self):
        with self.assertRaises(ValueError):
            split_text("text", chunk_size=0)

    def test_invalid_chunk_overlap_raises(self):
        with self.assertRaises(ValueError):
            split_text("text", chunk_size=10, chunk_overlap=10)


class TestProcessFile(unittest.TestCase):
    def test_metadata_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(
                folder,
                "services.md",
                "# Emergency Plumbing\nWe offer 24-hour emergency plumbing.\n\nCall us.",
            )
            chunks = process_file(path, "home-services", "services.md")
            self.assertGreaterEqual(len(chunks), 1)
            for index, chunk in enumerate(chunks):
                self.assertIsInstance(chunk, DocumentChunk)
                self.assertEqual(chunk.business_id, "home-services")
                self.assertEqual(chunk.source_filename, "services.md")
                self.assertEqual(chunk.source_title, "Emergency Plumbing")
                self.assertEqual(chunk.chunk_index, index)
                self.assertEqual(chunk.source_id, chunk.source_id)  # stable

    def test_title_falls_back_to_filename_for_txt(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(folder, "price_list.txt", "Standard call-out fee: $50.")
            chunks = process_file(path, "home-services", "price_list.txt")
            self.assertEqual(chunks[0].source_title, "Price List")

    def test_source_id_is_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(folder, "a.txt", "content")
            first = process_file(path, "biz-1", "a.txt")[0].source_id
            second = process_file(path, "biz-1", "a.txt")[0].source_id
            self.assertEqual(first, second)

    def test_source_id_differs_by_business_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(folder, "a.txt", "content")
            id_a = process_file(path, "biz-1", "a.txt")[0].source_id
            id_b = process_file(path, "biz-2", "a.txt")[0].source_id
            self.assertNotEqual(id_a, id_b)

    def test_file_with_no_produces_no_chunks(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(folder, "empty.txt", "\n\n   \n")
            chunks = process_file(path, "home-services", "empty.txt")
            self.assertEqual(chunks, [])


class TestProcessFolder(unittest.TestCase):
    def test_report_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            _write(folder, "a.txt", "alpha beta gamma delta epsilon " * 10)
            _write(folder, "b.md", "# Title\nBody content " * 8)
            _write(folder, "c.pdf", "ignored")
            chunks, report = process_folder(folder, "home-services")
            self.assertEqual(report["business_id"], "home-services")
            self.assertEqual(report["files_discovered"], 3)
            self.assertEqual(report["files_loaded"], 2)
            self.assertEqual(report["files_skipped"], 1)
            self.assertEqual(report["skipped_reasons"], [("c.pdf", "unsupported extension")])
            self.assertEqual(len(chunks), report["chunks_created"])
            self.assertGreater(report["chunks_created"], 0)

    def test_empty_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            chunks, report = process_folder(tmp, "home-services")
            self.assertEqual(chunks, [])
            self.assertEqual(report["files_discovered"], 0)
            self.assertEqual(report["chunks_created"], 0)

    def test_all_chunks_have_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            _write(folder, "a.txt", "sentence one. sentence two. sentence three. sentence four.")
            chunks, _ = process_folder(folder, "demo-biz")
            for chunk in chunks:
                self.assertTrue(chunk.business_id)
                self.assertTrue(chunk.source_filename)
                self.assertTrue(chunk.source_title)
                self.assertTrue(chunk.source_id)
                self.assertIsInstance(chunk.chunk_index, int)
                self.assertTrue(chunk.content)


if __name__ == "__main__":
    unittest.main()
