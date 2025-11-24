from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

# Global cache so we don't rebuild FAISS on every request
_cached_db = None
_cached_embeddings = None


class RagRetriever:
    def __init__(self, texts):
        global _cached_db, _cached_embeddings

        if not texts or len(texts) == 0:
            raise ValueError("❌ No texts found. Your knowledge_base collection is empty.")

        # Reuse embeddings + FAISS index if already built
        if _cached_db is not None and _cached_embeddings is not None:
            self.embeddings = _cached_embeddings
            self.db = _cached_db
            return

        # Faster, lighter embedding model
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        self.db = FAISS.from_texts(texts, self.embeddings)

        # Save to globals for reuse
        _cached_embeddings = self.embeddings
        _cached_db = self.db

    def search(self, query, k=5):
        if not isinstance(query, str) or not query.strip():
            return []

        results = self.db.similarity_search(query, k=k)

        if not results:
            return ["❌ No relevant chunk found. (FAISS index may not contain your data.)"]

        return [r.page_content for r in results]
