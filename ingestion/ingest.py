"""Standalone ingestion command for the swappable RAG chatbot engine.

Processes a business knowledge-base folder: loads and cleans documents,
splits them into chunks, embeds them via Cloudflare Workers AI, upserts
vectors into Qdrant, reconciles stale points, and prints a report.

Usage:
    python -m ingestion.ingest --source ./knowledge_bases/home_services --business-id home-services
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import List

from .config import BUSINESS_COLLECTIONS, resolve_collection
from .document_processor import (
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_CHUNK_SIZE,
    BusinessIDMismatchError,
    FrontmatterError,
    process_folder,
)
from .embedding_service import DEFAULT_BATCH_SIZE, EmbeddingError, EmbeddingService
from .qdrant_store import QdrantError, QdrantStore, make_point_id


def _build_points(chunks, business_id: str) -> list[dict]:
    """Convert DocumentChunk objects into Qdrant point dicts with deterministic IDs."""
    points: list[dict] = []
    for chunk in chunks:
        point_id = make_point_id(business_id, chunk.source_id, chunk.chunk_index)
        payload = {
            "business_id": chunk.business_id,
            "source_filename": chunk.source_filename,
            "source_title": chunk.source_title,
            "chunk_index": chunk.chunk_index,
            "source_id": chunk.source_id,
            "content": chunk.content,
        }
        # Include optional frontmatter metadata when present.
        if chunk.document_id is not None:
            payload["document_id"] = chunk.document_id
        if chunk.document_type is not None:
            payload["document_type"] = chunk.document_type
        if chunk.category is not None:
            payload["category"] = chunk.category
        if chunk.status is not None:
            payload["status"] = chunk.status
        if chunk.last_updated is not None:
            payload["last_updated"] = chunk.last_updated
        if chunk.source_documents is not None:
            payload["source_documents"] = chunk.source_documents
        points.append(
            {
                "id": point_id,
                "vector": [],  # filled after embedding
                "payload": payload,
            }
        )
    return points


def run(source: str, business_id: str, batch_size: int = DEFAULT_BATCH_SIZE) -> int:
    """Run the full ingestion pipeline. Returns process exit code."""
    # Validate business ID before any cloud calls.
    try:
        collection_name = resolve_collection(business_id, BUSINESS_COLLECTIONS)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    # Stage 1: document processing (P1).
    try:
        chunks, report = process_folder(source, business_id)
    except (FileNotFoundError, NotADirectoryError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except (FrontmatterError, BusinessIDMismatchError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if not chunks:
        print(
            json.dumps(
                {
                    **report,
                    "embedding_model": None,
                    "embedding_dimensions": 0,
                    "target_collection": collection_name,
                    "collection_status": None,
                    "points_upserted": 0,
                    "points_deleted": 0,
                    "validation": "no_chunks",
                },
                indent=2,
            )
        )
        return 0

    # Stage 2: embeddings (bounded batches).
    embed_service = EmbeddingService(batch_size=batch_size)
    try:
        vectors = embed_service.embed_texts([chunk.content for chunk in chunks])
    except EmbeddingError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    # Attach vectors to points.
    points = _build_points(chunks, business_id)
    for point, vector in zip(points, vectors):
        point["vector"] = vector

    # Stage 3: Qdrant storage.
    store = QdrantStore()
    try:
        create_status = store.ensure_collection(collection_name)
    except QdrantError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    # Upsert only after embedding validated and collection ensured.
    try:
        upserted = store.upsert_points(collection_name, points)
    except QdrantError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    # Stage 4: stale-point reconciliation (ONLY after upsert succeeds).
    deleted = 0
    try:
        existing_ids = store.scroll_points(collection_name, business_id)
        expected_ids = {point["id"] for point in points}
        stale_ids = [pid for pid in existing_ids if pid not in expected_ids]
        if stale_ids:
            deleted = store.delete_points(collection_name, stale_ids)
    except QdrantError as exc:
        print(f"ERROR: reconciliation failed: {exc}", file=sys.stderr)
        return 1

    # Stage 5: report (no secrets).
    final_report = {
        **report,
        "embedding_model": embed_service.model,
        "embedding_dimensions": embed_service.dimensions,
        "target_collection": collection_name,
        "collection_status": create_status,
        "points_upserted": upserted,
        "points_deleted": deleted,
        "validation": "ok",
    }
    print(json.dumps(final_report, indent=2))
    return 0


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Ingest a business knowledge-base folder into Qdrant via Workers AI embeddings.",
    )
    parser.add_argument("--source", required=True, help="Folder path containing business documents")
    parser.add_argument("--business-id", required=True, help="Business identifier (routing slug)")
    parser.add_argument(
        "--batch-size",
        type=int,
        default=DEFAULT_BATCH_SIZE,
        help="Maximum texts per embedding request",
    )
    args = parser.parse_args(argv)
    return run(args.source, args.business_id, batch_size=args.batch_size)


if __name__ == "__main__":
    raise SystemExit(main())
