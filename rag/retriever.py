from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import OpenAIEmbeddings



class RagRetriever:
    def __init__(self, texts):
        # 1. créer les embeddings
        embeddings = OpenAIEmbeddings()

        # 2. créer l’index FAISS
        self.db = FAISS.from_texts(texts, embeddings)

    def search(self, query):
        # 3. chercher les passages les plus pertinents
        results = self.db.similarity_search(query, k=3)
        return [r.page_content for r in results]
