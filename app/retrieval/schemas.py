"""Pydantic schemas for retrieval results."""
from pydantic import BaseModel


class KBMatch(BaseModel):
    """A single knowledge base match."""
    document: str
    relevance: str
    evidence: str


class RetrievalResult(BaseModel):
    """Result from KB retrieval."""
    document: str
    path: str
    category: str
    title: str
    content: str
    relevance_score: float
