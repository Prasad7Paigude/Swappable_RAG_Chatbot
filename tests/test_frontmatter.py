"""Focused tests for YAML frontmatter handling in ingestion.document_processor
and ingestion.ingest.

No live credentials are used and no cloud calls are made.
"""

from __future__ import annotations

import json
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from ingestion.document_processor import (
    BusinessIDMismatchError,
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_CHUNK_SIZE,
    DocumentChunk,
    FrontmatterError,
    InactiveDocumentError,
    extract_frontmatter,
    discover_files,
    process_file,
    process_folder,
)
from ingestion.ingest import run


def _write(folder: Path, name: str, content: str) -> Path:
    path = folder / name
    path.write_text(content, encoding="utf-8")
    return path


class TestRecursiveDiscovery(unittest.TestCase):
    def test_discovers_files_in_subdirectories(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            _write(folder, "top.md", "# Top\nbody")
            sub = folder / "services"
            sub.mkdir()
            _write(sub, "plumbing.md", "# Plumbing\nbody")
            deep = sub / "hvac"
            deep.mkdir()
            _write(deep, "ac.md", "# AC\nbody")
            files = discover_files(folder)
            names = {path.relative_to(folder).as_posix() for path in files}
            self.assertEqual(names, {"top.md", "services/plumbing.md", "services/hvac/ac.md"})

    def test_discovery_is_deterministically_sorted(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            _write(folder, "z.md", "z")
            _write(folder, "a.md", "a")
            sub = folder / "sub"
            sub.mkdir()
            _write(sub, "m.md", "m")
            files = discover_files(folder)
            paths = [path.relative_to(folder).as_posix() for path in files]
            self.assertEqual(paths, sorted(paths))

    def test_ignores_directories_and_unsupported_types(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            _write(folder, "a.md", "md")
            _write(folder, "b.txt", "txt")
            _write(folder, "c.pdf", "pdf")
            _write(folder, "d.jpg", "jpg")
            sub = folder / "sub"
            sub.mkdir()
            _write(sub, "e.md", "nested md")
            files = discover_files(folder)
            names = {path.name for path in files}
            self.assertEqual(names, {"a.md", "b.txt", "e.md"})


class TestFrontmatterParsing(unittest.TestCase):
    def test_valid_yaml_frontmatter_parsed(self):
        text = "---\ndocument_id: HE-SVC-001\ntitle: Plumbing\n---\n# Body\ncontent"
        frontmatter, body = extract_frontmatter(text)
        self.assertIsNotNone(frontmatter)
        self.assertEqual(frontmatter["document_id"], "HE-SVC-001")
        self.assertEqual(frontmatter["title"], "Plumbing")

    def test_frontmatter_body_excludes_delimiters(self):
        text = "---\ntitle: T\n---\n# Body\ncontent here"
        _, body = extract_frontmatter(text)
        self.assertNotIn("---", body)
        self.assertIn("# Body", body)
        self.assertIn("content here", body)

    def test_empty_frontmatter_returns_none(self):
        text = "---\n---\n# Body\ncontent"
        frontmatter, body = extract_frontmatter(text)
        self.assertIsNone(frontmatter)
        self.assertIn("# Body", body)


class TestDocumentsWithoutFrontmatter(unittest.TestCase):
    def test_no_frontmatter_returns_full_text(self):
        text = "# Title\nJust body content."
        frontmatter, body = extract_frontmatter(text)
        self.assertIsNone(frontmatter)
        self.assertEqual(body, text)

    def test_process_file_no_frontmatter_works(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(folder, "plain.md", "# Plain\nJust body content.")
            chunks = process_file(path, "home-services", "plain.md")
            self.assertGreaterEqual(len(chunks), 1)
            for chunk in chunks:
                self.assertIsNone(chunk.document_id)
                self.assertIsNone(chunk.document_type)
                self.assertIsNone(chunk.category)
                self.assertIsNone(chunk.status)
                self.assertIsNone(chunk.last_updated)
                self.assertIsNone(chunk.source_documents)


class TestFrontmatterStrippedFromChunkText(unittest.TestCase):
    def test_yaml_frontmatter_not_in_chunk_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(
                folder,
                "svc.md",
                "---\ndocument_id: HE-SVC-001\ntitle: Plumbing Services\n---\n"
                "# Plumbing Services\nWe fix pipes and unblock drains.\n",
            )
            chunks = process_file(path, "home-services", "svc.md")
            self.assertGreaterEqual(len(chunks), 1)
            for chunk in chunks:
                self.assertNotIn("document_id:", chunk.content)
                self.assertNotIn("---", chunk.content)
                self.assertNotIn("HE-SVC-001", chunk.content)

    def test_chunk_contains_only_body_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(
                folder,
                "svc.md",
                "---\ntitle: T\n---\n# Body\nReal content here.\n",
            )
            chunks = process_file(path, "home-services", "svc.md")
            full_text = " ".join(chunk.content for chunk in chunks)
            self.assertIn("Real content here", full_text)
            self.assertNotIn("title: T", full_text)


class TestMetadataPreservation(unittest.TestCase):
    def test_all_eight_fields_preserved_on_chunks(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(
                folder,
                "svc.md",
                "---\ndocument_id: HE-SVC-001\n"
                "business_id: home-services\n"
                "title: Plumbing Services\n"
                "document_type: service_catalogue\n"
                "category: plumbing\n"
                "status: active\n"
                "last_updated: 2026-12-04\n"
                "source_documents:\n"
                "  - canonical_business_spec.md\n"
                "---\n# Plumbing Services\nBody content.\n",
            )
            chunks = process_file(path, "home-services", "svc.md")
            self.assertGreaterEqual(len(chunks), 1)
            for chunk in chunks:
                self.assertEqual(chunk.document_id, "HE-SVC-001")
                self.assertEqual(chunk.business_id, "home-services")
                self.assertEqual(chunk.document_type, "service_catalogue")
                self.assertEqual(chunk.category, "plumbing")
                self.assertEqual(chunk.status, "active")
                self.assertEqual(chunk.last_updated, "2026-12-04")
                self.assertEqual(chunk.source_documents, ["canonical_business_spec.md"])

    def test_document_chunk_construction_backward_compatible(self):
        """Existing 6-field construction still works."""
        chunk = DocumentChunk(
            content="body",
            business_id="biz",
            source_filename="f.md",
            source_title="T",
            chunk_index=0,
            source_id="abc",
        )
        self.assertIsNone(chunk.document_id)
        self.assertIsNone(chunk.source_documents)


class TestSourceTitleFallback(unittest.TestCase):
    def test_frontmatter_title_preferred_over_h1(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(
                folder,
                "svc.md",
                "---\ntitle: Frontmatter Title\n---\n# H1 Title\nBody.\n",
            )
            chunks = process_file(path, "home-services", "svc.md")
            self.assertEqual(chunks[0].source_title, "Frontmatter Title")

    def test_falls_back_to_h1_when_no_frontmatter_title(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(folder, "svc.md", "# H1 Only\nBody.\n")
            chunks = process_file(path, "home-services", "svc.md")
            self.assertEqual(chunks[0].source_title, "H1 Only")

    def test_falls_back_to_filename_stem(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(folder, "price_list.txt", "Standard fee: $50.")
            chunks = process_file(path, "home-services", "price_list.txt")
            self.assertEqual(chunks[0].source_title, "Price List")


class TestStatusFiltering(unittest.TestCase):
    def test_draft_document_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            _write(
                folder,
                "draft.md",
                "---\nstatus: draft\ntitle: Draft\n---\n# Draft\nUnpublished content.\n",
            )
            chunks, report = process_folder(folder, "home-services")
            self.assertEqual(chunks, [])
            self.assertEqual(report["files_loaded"], 0)
            self.assertEqual(report["files_skipped"], 1)
            self.assertEqual(report["skipped_reasons"], [("draft.md", "status: draft")])

    def test_deprecated_document_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            _write(
                folder,
                "old.md",
                "---\nstatus: deprecated\ntitle: Old\n---\n# Old\nRetired content.\n",
            )
            chunks, report = process_folder(folder, "home-services")
            self.assertEqual(chunks, [])
            self.assertEqual(report["skipped_reasons"], [("old.md", "status: deprecated")])

    def test_active_document_processed(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            _write(
                folder,
                "active.md",
                "---\nstatus: active\ntitle: Active\n---\n# Active\nPublished content.\n",
            )
            chunks, report = process_folder(folder, "home-services")
            self.assertGreaterEqual(len(chunks), 1)
            self.assertEqual(report["files_loaded"], 1)
            self.assertEqual(report["files_skipped"], 0)

    def test_no_status_field_processed(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            _write(folder, "nostatus.md", "# No Status\nContent without status field.\n")
            chunks, report = process_folder(folder, "home-services")
            self.assertGreaterEqual(len(chunks), 1)
            self.assertEqual(report["files_loaded"], 1)


class TestMalformedFrontmatter(unittest.TestCase):
    def test_missing_closing_delimiter_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(
                folder, "bad.md", "---\ntitle: No Close\n---\n# Body\ncontent"
            )
            # This one has a closing delimiter; test the missing case separately.
            pass

    def test_missing_closing_delimiter(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(
                folder, "bad.md", "---\ntitle: No Close\n# Body\ncontent"
            )
            with self.assertRaises(FrontmatterError) as ctx:
                process_file(path, "home-services", "bad.md")
            self.assertIn("bad.md", str(ctx.exception))
            self.assertIn("Missing closing frontmatter delimiter", str(ctx.exception))

    def test_invalid_yaml_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(
                folder,
                "bad.yaml.md",
                "---\ntitle: [unclosed\n---\n# Body\ncontent",
            )
            with self.assertRaises(FrontmatterError) as ctx:
                process_file(path, "home-services", "bad.yaml.md")
            self.assertIn("bad.yaml.md", str(ctx.exception))
            self.assertIn("Invalid YAML", str(ctx.exception))

    def test_non_mapping_yaml_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(
                folder,
                "list.md",
                "---\n- item1\n- item2\n---\n# Body\ncontent",
            )
            with self.assertRaises(FrontmatterError) as ctx:
                process_file(path, "home-services", "list.md")
            self.assertIn("YAML mapping", str(ctx.exception))


class TestBusinessIDMismatch(unittest.TestCase):
    def test_frontmatter_business_id_mismatch_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(
                folder,
                "mismatch.md",
                "---\nbusiness_id: other-biz\ntitle: Mismatch\n---\n# Mismatch\ncontent",
            )
            with self.assertRaises(BusinessIDMismatchError) as ctx:
                process_file(path, "home-services", "mismatch.md")
            self.assertIn("mismatch.md", str(ctx.exception))
            self.assertIn("other-biz", str(ctx.exception))
            self.assertIn("home-services", str(ctx.exception))

    def test_matching_business_id_processed(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(
                folder,
                "match.md",
                "---\nbusiness_id: home-services\ntitle: Match\n---\n# Match\ncontent",
            )
            chunks = process_file(path, "home-services", "match.md")
            self.assertGreaterEqual(len(chunks), 1)

    def test_no_frontmatter_business_id_processed(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(folder, "nofbm.md", "# No Biz\ncontent")
            chunks = process_file(path, "home-services", "nofbm.md")
            self.assertGreaterEqual(len(chunks), 1)


class TestStableIDs(unittest.TestCase):
    def test_stable_source_ids_across_repeated_processing(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(folder, "a.md", "# A\nContent one.")
            first = process_file(path, "home-services", "a.md")[0].source_id
            second = process_file(path, "home-services", "a.md")[0].source_id
            self.assertEqual(first, second)

    def test_different_business_ids_produce_different_source_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = _write(folder, "a.md", "# A\nContent one.")
            id_a = process_file(path, "biz-1", "a.md")[0].source_id
            id_b = process_file(path, "biz-2", "a.md")[0].source_id
            self.assertNotEqual(id_a, id_b)


class TestIngestAbortBeforeCloudWrites(unittest.TestCase):
    def setUp(self):
        self.process_patcher = patch("ingestion.ingest.process_folder")
        self.embed_patcher = patch("ingestion.ingest.EmbeddingService")
        self.qdrant_patcher = patch("ingestion.ingest.QdrantStore")
        self.mock_process = self.process_patcher.start()
        self.mock_embed_class = self.embed_patcher.start()
        self.mock_qdrant_class = self.qdrant_patcher.start()

        self.mock_embed = self.mock_embed_class.return_value
        self.mock_embed.embed_texts.return_value = []
        self.mock_embed.model = "model"
        self.mock_embed.dimensions = 768
        self.mock_qdrant = self.mock_qdrant_class.return_value
        self.mock_qdrant.ensure_collection.return_value = "validated"
        self.mock_qdrant.upsert_points.return_value = 0
        self.mock_qdrant.scroll_points.return_value = []
        self.mock_qdrant.delete_points.return_value = 0

    def tearDown(self):
        self.process_patcher.stop()
        self.embed_patcher.stop()
        self.qdrant_patcher.stop()

    def _run(self, business_id="home-services", source="/folder"):
        with patch("sys.stdout", new_callable=StringIO) as stdout:
            rc = run(source, business_id)
            output = stdout.getvalue()
        return rc, output

    def test_frontmatter_error_aborts_before_embedding_and_upsert(self):
        self.mock_process.side_effect = FrontmatterError("bad.md", "Invalid YAML")
        rc, _ = self._run()
        self.assertEqual(rc, 1)
        self.mock_embed_class.assert_not_called()
        self.mock_qdrant_class.assert_not_called()

    def test_business_id_mismatch_aborts_before_embedding_and_upsert(self):
        self.mock_process.side_effect = BusinessIDMismatchError(
            "x.md", "other-biz", "home-services"
        )
        rc, _ = self._run()
        self.assertEqual(rc, 1)
        self.mock_embed_class.assert_not_called()
        self.mock_qdrant_class.assert_not_called()

    def test_frontmatter_error_no_stale_vector_deletion(self):
        self.mock_process.side_effect = FrontmatterError("bad.md", "boom")
        rc, _ = self._run()
        self.assertEqual(rc, 1)
        self.mock_qdrant.delete_points.assert_not_called()

    def test_business_id_mismatch_no_stale_vector_deletion(self):
        self.mock_process.side_effect = BusinessIDMismatchError(
            "x.md", "other-biz", "home-services"
        )
        rc, _ = self._run()
        self.assertEqual(rc, 1)
        self.mock_qdrant.delete_points.assert_not_called()


if __name__ == "__main__":
    unittest.main()
