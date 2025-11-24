from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

class RagRetriever:
    def __init__(self, texts):
        if not texts or len(texts) == 0:
            raise ValueError("❌ No texts found. Your JSONL is empty or not parsed correctly.")

        # Strong, reliable embedding model
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-mpnet-base-v2"
        )

        self.db = FAISS.from_texts(texts, self.embeddings)

    def search(self, query, k=5):
        if not isinstance(query, str) or not query.strip():
            return []

        results = self.db.similarity_search(query, k=k)

        # Prevent index errors + give useful feedback
        if not results or len(results) == 0:
            return ["❌ No relevant chunk found. (Your FAISS index may not contain your JSON data.)"]

        return [r.page_content for r in results]
