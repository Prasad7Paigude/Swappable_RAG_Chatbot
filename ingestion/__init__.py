"""Ingestion package for the swappable RAG chatbot engine.

Provides business-agnostic document processing that the standalone ingestion
command reuses. Embeddings, Qdrant storage, retrieval, and answer generation
are handled in later pipeline stages.
"""
