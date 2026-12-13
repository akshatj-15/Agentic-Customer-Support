"""
rag_pipeline.py
---------------
RAG (Retrieval-Augmented Generation) pipeline using company knowledge base documents.
Uses TF-IDF based retrieval (no external API dependency) for robust local operation,
with FAISS vector store as an optional enhancement when embeddings are available.
"""

import re
from knowledge_base import COMPANY_DOCUMENTS


class SimpleRAGRetriever:
    """
    Lightweight keyword + TF-IDF style retriever over the company knowledge base.
    Works entirely locally without requiring an embedding API.
    """

    def __init__(self):
        # Build a chunk index from all documents
        self.chunks = []
        self._build_index()

    def _build_index(self):
        """Split each document into paragraphs/chunks and index them."""
        for doc_name, content in COMPANY_DOCUMENTS.items():
            # Split on double newlines to get paragraph-level chunks
            paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
            for para in paragraphs:
                self.chunks.append({
                    "source": doc_name,
                    "text": para
                })

    def _score(self, chunk_text: str, query: str) -> float:
        """Simple keyword overlap scoring."""
        query_words = set(re.findall(r'\w+', query.lower()))
        chunk_words = set(re.findall(r'\w+', chunk_text.lower()))
        if not query_words:
            return 0.0
        overlap = query_words & chunk_words
        return len(overlap) / len(query_words)

    def retrieve(self, query: str, top_k: int = 3) -> str:
        """
        Retrieve the top_k most relevant chunks for the given query.
        Returns a formatted string of retrieved context.
        """
        scored = []
        for chunk in self.chunks:
            score = self._score(chunk["text"], query)
            if score > 0:
                scored.append((score, chunk))

        # Sort by score descending
        scored.sort(key=lambda x: x[0], reverse=True)
        top_chunks = scored[:top_k]

        if not top_chunks:
            return "No relevant information found in the knowledge base."

        lines = []
        for score, chunk in top_chunks:
            lines.append(f"[Source: {chunk['source'].replace('_', ' ').title()} | Relevance: {score:.2f}]")
            lines.append(chunk["text"])
            lines.append("")

        return "\n".join(lines).strip()


# Singleton retriever instance
_retriever = None

def get_retriever() -> SimpleRAGRetriever:
    global _retriever
    if _retriever is None:
        _retriever = SimpleRAGRetriever()
    return _retriever


def retrieve_context(query: str, intent: str = None) -> str:
    """
    Public interface to retrieve relevant context for a query.
    Uses intent to optionally bias retrieval toward certain documents.
    """
    retriever = get_retriever()

    # Augment query with intent keywords for better retrieval
    intent_keywords = {
        "sales": "pricing plans subscription cost",
        "technical": "error installation troubleshoot technical manual",
        "billing": "refund invoice payment billing policy",
        "account": "password reset account login profile",
    }

    augmented_query = query
    if intent and intent in intent_keywords:
        augmented_query = f"{query} {intent_keywords[intent]}"

    context = retriever.retrieve(augmented_query, top_k=3)
    return context
