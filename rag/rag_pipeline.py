from models.data_loader import load_documents
from rag.retriever import RagRetriever

def ask_question(question: str):
    # 1. Charger les textes depuis MongoDB
    texts = load_documents()

    # 2. Créer le moteur FAISS
    retriever = RagRetriever(texts)

    # 3. Rechercher le contexte utile
    context = retriever.search(question)

    # 4. Retourner les passages pertinents
    return context
