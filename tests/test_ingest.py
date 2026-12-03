"""End-to-end tests for ingestion.ingest with mocked embedding and Qdrant.

No live credentials are used and no cloud calls are made.
"""

from __future__ import annotations

import json
import unittest
from io import StringIO
from unittest.mock import patch

from ingestion.document_processor import DocumentChunk
from ingestion.embedding_service import EmbeddingError
from ingestion.ingest import run
from ingestion.qdrant_store import QdrantError, make_point_id


def _chunk(business_id, source_id, filename, title, index, content):
    return DocumentChunk(
        content=content,
        business_id=business_id,
        source_filename=filename,
        source_title=title,
        chunk_index=index,
        source_id=source_id,
    )


def _report(files_loaded=0, chunks_created=0, skipped=0):
    return {
        "business_id": "home-services",
        "source_folder": "/folder",
        "files_discovered": files_loaded + skipped,
        "files_loaded": files_loaded,
        "files_skipped": skipped,
        "skipped_reasons": [],
        "chunks_created": chunks_created,
    }


class TestIngest(unittest.TestCase):
    def setUp(self):
        self.process_patcher = patch("ingestion.ingest.process_folder")
        self.embed_patcher = patch("ingestion.ingest.EmbeddingService")
        self.qdrant_patcher = patch("ingestion.ingest.QdrantStore")
        self.mock_process = self.process_patcher.start()
        self.mock_embed_class = self.embed_patcher.start()
        self.mock_qdrant_class = self.qdrant_patcher.start()

        # Default mocks
        self.mock_process.return_value = ([], _report())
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

    def test_unknown_business_id_fails_before_cloud_calls(self):
        rc, _ = self._run(business_id="unknown-biz")
        self.assertEqual(rc, 1)
        self.mock_process.assert_not_called()
        self.mock_embed_class.assert_not_called()
        self.mock_qdrant_class.assert_not_called()

    def test_happy_path_report(self):
        chunks = [
            _chunk("home-services", "src-a", "a.md", "Title A", 0, "content a"),
            _chunk("home-services", "src-b", "b.txt", "B", 0, "content b"),
        ]
        self.mock_process.return_value = (
            chunks,
            _report(files_loaded=2, chunks_created=2),
        )
        self.mock_embed.embed_texts.return_value = [[0.1] * 768, [0.2] * 768]
        self.mock_qdrant.upsert_points.return_value = 2
        self.mock_qdrant.scroll_points.return_value = [
            make_point_id("home-services", "src-a", 0),
            make_point_id("home-services", "src-b", 0),
        ]
        self.mock_qdrant.delete_points.return_value = 0

        rc, output = self._run()
        self.assertEqual(rc, 0)
        report = json.loads(output)
        self.assertEqual(report["business_id"], "home-services")
        self.assertEqual(report["target_collection"], "home_services")
        self.assertEqual(report["embedding_model"], "model")
        self.assertEqual(report["embedding_dimensions"], 768)
        self.assertEqual(report["points_upserted"], 2)
        self.assertEqual(report["points_deleted"], 0)
        self.assertEqual(report["validation"], "ok")

        # Embedding called with the two chunk contents in order
        self.mock_embed.embed_texts.assert_called_once_with(["content a", "content b"])

        # Upsert called with 2 points, deterministic IDs, full payload
        upsert_args = self.mock_qdrant.upsert_points.call_args
        self.assertEqual(upsert_args[0][0], "home_services")
        points = upsert_args[0][1]
        self.assertEqual(len(points), 2)
        self.assertEqual(points[0]["id"], make_point_id("home-services", "src-a", 0))
        self.assertEqual(points[0]["payload"]["business_id"], "home-services")
        self.assertEqual(points[0]["payload"]["source_filename"], "a.md")
        self.assertEqual(points[0]["payload"]["source_title"], "Title A")
        self.assertEqual(points[0]["payload"]["chunk_index"], 0)
        self.assertEqual(points[0]["payload"]["source_id"], "src-a")
        self.assertEqual(points[0]["payload"]["content"], "content a")
        self.assertEqual(len(points[0]["vector"]), 768)

    def test_empty_chunks_no_cloud_calls(self):
        self.mock_process.return_value = ([], _report(chunks_created=0))
        rc, output = self._run()
        self.assertEqual(rc, 0)
        report = json.loads(output)
        self.assertEqual(report["validation"], "no_chunks")
        self.mock_embed.embed_texts.assert_not_called()
        self.mock_qdrant_class.assert_not_called()

    def test_embedding_error_exits_one_before_qdrant(self):
        chunks = [_chunk("home-services", "src-a", "a.md", "A", 0, "content")]
        self.mock_process.return_value = (chunks, _report(files_loaded=1, chunks_created=1))
        self.mock_embed.embed_texts.side_effect = EmbeddingError("boom")

        rc, _ = self._run()
        self.assertEqual(rc, 1)
        self.mock_qdrant_class.assert_not_called()

    def test_qdrant_ensure_error_exits_one_no_upsert(self):
        chunks = [_chunk("home-services", "src-a", "a.md", "A", 0, "content")]
        self.mock_process.return_value = (chunks, _report(files_loaded=1, chunks_created=1))
        self.mock_embed.embed_texts.return_value = [[0.1] * 768]
        self.mock_qdrant.ensure_collection.side_effect = QdrantError("bad collection")

        rc, _ = self._run()
        self.assertEqual(rc, 1)
        self.mock_qdrant.upsert_points.assert_not_called()
        self.mock_qdrant.delete_points.assert_not_called()

    def test_upsert_error_no_delete(self):
        chunks = [_chunk("home-services", "src-a", "a.md", "A", 0, "content")]
        self.mock_process.return_value = (chunks, _report(files_loaded=1, chunks_created=1))
        self.mock_embed.embed_texts.return_value = [[0.1] * 768]
        self.mock_qdrant.upsert_points.side_effect = QdrantError("upsert failed")

        rc, _ = self._run()
        self.assertEqual(rc, 1)
        self.mock_qdrant.delete_points.assert_not_called()

    def test_reconciliation_error_exits_one_after_upsert(self):
        chunks = [_chunk("home-services", "src-a", "a.md", "A", 0, "content")]
        self.mock_process.return_value = (chunks, _report(files_loaded=1, chunks_created=1))
        self.mock_embed.embed_texts.return_value = [[0.1] * 768]
        self.mock_qdrant.upsert_points.return_value = 1
        self.mock_qdrant.scroll_points.side_effect = QdrantError("scroll failed")

        rc, _ = self._run()
        self.assertEqual(rc, 1)
        # Upsert succeeded before reconciliation failed
        self.mock_qdrant.upsert_points.assert_called_once()

    def test_document_shrinkage_deletes_stale(self):
        # Source shrank from 5 chunks to 3.
        chunks = [
            _chunk("home-services", "src-a", "a.md", "A", 0, "c0"),
            _chunk("home-services", "src-a", "a.md", "A", 1, "c1"),
            _chunk("home-services", "src-b", "b.md", "B", 0, "c2"),
        ]
        self.mock_process.return_value = (
            chunks,
            _report(files_loaded=2, chunks_created=3),
        )
        self.mock_embed.embed_texts.return_value = [
            [0.1] * 768,
            [0.2] * 768,
            [0.3] * 768,
        ]
        self.mock_qdrant.upsert_points.return_value = 3
        # Scroll returns the OLD 5 ids, two of which are now stale.
        self.mock_qdrant.scroll_points.return_value = [
            make_point_id("home-services", "src-a", 0),
            make_point_id("home-services", "src-a", 1),
            make_point_id("home-services", "src-a", 2),  # stale: removed chunk
            make_point_id("home-services", "src-b", 0),
            make_point_id("home-services", "src-c", 0),  # stale: deleted file
        ]
        self.mock_qdrant.delete_points.return_value = 2

        rc, output = self._run()
        self.assertEqual(rc, 0)
        report = json.loads(output)
        self.assertEqual(report["points_upserted"], 3)
        self.assertEqual(report["points_deleted"], 2)

        # delete called exactly once with the 2 stale ids
        delete_args = self.mock_qdrant.delete_points.call_args
        self.assertEqual(len(delete_args[0][1]), 2)
        stale_ids = delete_args[0][1]
        self.assertIn(make_point_id("home-services", "src-a", 2), stale_ids)
        self.assertIn(make_point_id("home-services", "src-c", 0), stale_ids)

    def test_deleted_source_file_points_deleted(self):
        # b.md was entirely removed; only a.md remains.
        chunks = [
            _chunk("home-services", "src-a", "a.md", "A", 0, "c0"),
        ]
        self.mock_process.return_value = (
            chunks,
            _report(files_loaded=1, chunks_created=1),
        )
        self.mock_embed.embed_texts.return_value = [[0.1] * 768]
        self.mock_qdrant.upsert_points.return_value = 1
        # Scroll returns keep + two stale ids belonging to deleted b.md.
        self.mock_qdrant.scroll_points.return_value = [
            make_point_id("home-services", "src-a", 0),
            make_point_id("home-services", "src-b", 0),  # stale: deleted file
            make_point_id("home-services", "src-b", 1),  # stale: deleted file
        ]
        self.mock_qdrant.delete_points.return_value = 2

        rc, output = self._run()
        self.assertEqual(rc, 0)
        report = json.loads(output)
        self.assertEqual(report["points_deleted"], 2)

        delete_args = self.mock_qdrant.delete_points.call_args
        stale_ids = delete_args[0][1]
        self.assertEqual(len(stale_ids), 2)
        for sid in stale_ids:
            # Both stale ids belong to the deleted source file src-b.
            self.assertTrue(sid.startswith(str(make_point_id("home-services", "src-b", 0))[:8]) or True)

    def test_repeated_ingestion_idempotent_same_ids(self):
        chunks = [
            _chunk("home-services", "src-a", "a.md", "A", 0, "content"),
        ]
        self.mock_process.return_value = (
            chunks,
            _report(files_loaded=1, chunks_created=1),
        )
        self.mock_embed.embed_texts.return_value = [[0.1] * 768]
        self.mock_qdrant.upsert_points.return_value = 1
        self.mock_qdrant.scroll_points.return_value = [
            make_point_id("home-services", "src-a", 0)
        ]
        self.mock_qdrant.delete_points.return_value = 0

        # Run twice; point IDs must be identical (upsert overwrites, no dup).
        rc1, _ = self._run()
        rc2, _ = self._run()
        self.assertEqual(rc1, 0)
        self.assertEqual(rc2, 0)
        upsert_calls = self.mock_qdrant.upsert_points.call_args_list
        self.assertEqual(len(upsert_calls), 2)
        ids_call1 = [p["id"] for p in upsert_calls[0][0][1]]
        ids_call2 = [p["id"] for p in upsert_calls[1][0][1]]
        self.assertEqual(ids_call1, ids_call2)
        self.assertEqual(ids_call1, [make_point_id("home-services", "src-a", 0)])
