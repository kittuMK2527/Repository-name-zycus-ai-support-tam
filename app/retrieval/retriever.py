"""Knowledge base retriever - lexical search with TF-IDF scoring."""
import logging
import math
import re
from collections import Counter
from typing import Optional

logger = logging.getLogger(__name__)

_STOP_WORDS = frozenset(
    "a an the is are was were be been being have has had do does did will would "
    "shall should may might can could of in to for on with at by from as into "
    "through during before after above below between out off over under again "
    "further then once here there when where why how all both each few more most "
    "other some such no nor not only own same so than too very s t just don now d "
    "ll m o re ve y ain aren couldn didn doesn hadn hasn haven isn ma mightn mustn "
    "needn shan shouldn wasn weren won wouldn i me my myself we our ours ourselves "
    "you your yourself yourselves he him himself she her hers herself it its "
    "itself they them their theirs themselves what which who whom this that these "
    "those am"
    .split()
)


def tokenize(text: str) -> list[str]:
    """Simple tokenization with lowercasing and stop word removal."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if w not in _STOP_WORDS and len(w) > 1]


def compute_idf(documents: list[dict]) -> dict[str, float]:
    """Compute IDF scores across all document chunks."""
    n_docs = len(documents)
    df: Counter[str] = Counter()

    for doc in documents:
        tokens = set(tokenize(doc["content"]))
        for token in tokens:
            df[token] += 1

    idf = {}
    for token, freq in df.items():
        idf[token] = math.log((n_docs + 1) / (freq + 1)) + 1

    return idf


def compute_tfidf_vector(tokens: list[str], idf: dict[str, float]) -> dict[str, float]:
    """Compute TF-IDF vector for a list of tokens."""
    tf = Counter(tokens)
    total = len(tokens) if tokens else 1
    return {t: (count / total) * idf.get(t, 0) for t, count in tf.items()}


def cosine_similarity(vec1: dict[str, float], vec2: dict[str, float]) -> float:
    """Compute cosine similarity between two sparse vectors."""
    common_keys = set(vec1.keys()) & set(vec2.keys())
    if not common_keys:
        return 0.0

    dot_product = sum(vec1[k] * vec2[k] for k in common_keys)
    mag1 = math.sqrt(sum(v * v for v in vec1.values()))
    mag2 = math.sqrt(sum(v * v for v in vec2.values()))

    if mag1 == 0 or mag2 == 0:
        return 0.0

    return dot_product / (mag1 * mag2)


class KBRetriever:
    """Lexical retriever using TF-IDF scoring."""

    def __init__(self, chunks: list[dict]):
        self.chunks = chunks
        self.idf = compute_idf(chunks)
        self._chunk_tokens = [tokenize(c["content"]) for c in chunks]
        self._chunk_vectors = [
            compute_tfidf_vector(tokens, self.idf) for tokens in self._chunk_tokens
        ]
        logger.info("Initialized retriever with %d chunks", len(chunks))

    def retrieve(self, query: str, top_k: int = 5) -> list[dict]:
        """Retrieve top-k relevant chunks for a query."""
        query_tokens = tokenize(query)
        query_vec = compute_tfidf_vector(query_tokens, self.idf)

        scored = []
        for i, chunk_vec in enumerate(self._chunk_vectors):
            score = cosine_similarity(query_vec, chunk_vec)
            if score > 0:
                scored.append((score, i))

        scored.sort(key=lambda x: x[0], reverse=True)

        results = []
        for score, idx in scored[:top_k]:
            chunk = self.chunks[idx]
            results.append({
                "document": chunk["document"],
                "path": chunk["path"],
                "category": chunk["category"],
                "title": chunk["title"],
                "content": chunk["content"][:500],
                "relevance_score": round(score, 4),
            })

        return results

    def retrieve_for_ticket(self, ticket: dict, top_k: int = 5) -> list[dict]:
        """Retrieve relevant KB chunks for a support ticket."""
        query = f"{ticket.get('subject', '')} {ticket.get('body', '')} {ticket.get('product', '')} {ticket.get('product_area', '')}"
        return self.retrieve(query, top_k)

    def retrieve_for_account(self, account: dict, tickets: list[dict], top_k: int = 5) -> list[dict]:
        """Retrieve relevant KB chunks for account health analysis."""
        topics = []
        for t in tickets[:10]:
            topics.append(f"{t.get('product', '')} {t.get('category', '')}")
        query = f"{account.get('company', '')} {' '.join(topics)}"
        return self.retrieve(query, top_k)
