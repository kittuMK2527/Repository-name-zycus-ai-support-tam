"""Tests for knowledge base retrieval."""
import pytest
from pathlib import Path

from app.retrieval.loader import load_kb_documents, chunk_documents
from app.retrieval.retriever import KBRetriever, tokenize

KB_DIR = Path(__file__).resolve().parent.parent / "knowledge-base"


class TestKBLoader:
    """Tests for knowledge base document loading."""

    def test_load_documents(self):
        docs = load_kb_documents(KB_DIR)
        assert len(docs) > 0

    def test_documents_have_content(self):
        docs = load_kb_documents(KB_DIR)
        for doc in docs:
            assert doc["content"], f"Empty content in {doc['filename']}"
            assert doc["filename"], "Missing filename"
            assert doc["title"], f"Missing title in {doc['filename']}"

    def test_documents_from_all_categories(self):
        docs = load_kb_documents(KB_DIR)
        categories = set(doc["category"] for doc in docs)
        assert "products" in categories
        assert "troubleshooting" in categories

    def test_chunk_documents(self):
        docs = load_kb_documents(KB_DIR)
        chunks = chunk_documents(docs)
        assert len(chunks) > 0
        assert len(chunks) >= len(docs)


class TestRetriever:
    """Tests for the TF-IDF retriever."""

    def test_retriever_initialization(self):
        docs = load_kb_documents(KB_DIR)
        chunks = chunk_documents(docs)
        retriever = KBRetriever(chunks)
        assert retriever is not None

    def test_retrieve_returns_results(self):
        docs = load_kb_documents(KB_DIR)
        chunks = chunk_documents(docs)
        retriever = KBRetriever(chunks)
        results = retriever.retrieve("DataBridge Pro connectors timeout", top_k=3)
        assert len(results) > 0
        assert len(results) <= 3

    def test_retrieve_results_have_required_fields(self):
        docs = load_kb_documents(KB_DIR)
        chunks = chunk_documents(docs)
        retriever = KBRetriever(chunks)
        results = retriever.retrieve("SSO authentication error", top_k=2)
        for result in results:
            assert "document" in result
            assert "content" in result
            assert "relevance_score" in result

    def test_retrieve_for_ticket(self):
        docs = load_kb_documents(KB_DIR)
        chunks = chunk_documents(docs)
        retriever = KBRetriever(chunks)
        ticket = {
            "subject": "Pipeline stopped processing",
            "body": "DataBridge Pro pipeline has stalled. No heartbeat for 15 minutes.",
            "product": "DataBridge Pro",
            "product_area": "Pipeline Monitoring",
        }
        results = retriever.retrieve_for_ticket(ticket, top_k=3)
        assert len(results) > 0

    def test_retrieve_relevance_scores_are_ordered(self):
        docs = load_kb_documents(KB_DIR)
        chunks = chunk_documents(docs)
        retriever = KBRetriever(chunks)
        results = retriever.retrieve("CloudSync file sync stopped", top_k=5)
        if len(results) > 1:
            scores = [r["relevance_score"] for r in results]
            assert scores == sorted(scores, reverse=True)


class TestTokenize:
    """Tests for tokenization."""

    def test_tokenize_basic(self):
        tokens = tokenize("Hello World")
        assert "hello" in tokens
        assert "world" in tokens

    def test_tokenize_removes_stop_words(self):
        tokens = tokenize("The quick brown fox")
        assert "the" not in tokens
        assert "quick" in tokens
        assert "brown" in tokens

    def test_tokenize_lowercase(self):
        tokens = tokenize("UPPERCASE")
        assert "uppercase" in tokens
