from models.data_loader import load_documents
from rag.retriever import RagRetriever

from dotenv import load_dotenv
import os
import requests

# --- Load environment variables ---
load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
if not OPENROUTER_API_KEY:
    raise RuntimeError("OPENROUTER_API_KEY not set. Check your .env file.")

# --- OpenRouter configuration ---
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
LLAMA_MODEL = "meta-llama/llama-3.3-70b-instruct:free"


def call_llama(system_prompt: str, question: str, context: str) -> str:
    """
    Call Llama 3.3 70B Instruct on OpenRouter with retrieved context.
    """
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    user_message = (
        f"Question: {question}\n\n"
        f"Relevant context from the university knowledge base:\n{context}\n\n"
        "Use only this context to answer. If the answer is not in the context, "
        "say you don't know politely."
    )

    data = {
        "model": LLAMA_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
    }

    response = requests.post(OPENROUTER_URL, headers=headers, json=data)
    response.raise_for_status()
    data_json = response.json()

    # SAFE PARSING
    if "choices" not in data_json or not data_json["choices"]:
        raise RuntimeError(f"OpenRouter error response: {data_json}")

    return data_json["choices"][0]["message"]["content"]


def ask_question(question: str):
    # 1. Load documents from MongoDB (list of texts)
    texts = load_documents()

    # 2. Build retriever
    retriever = RagRetriever(texts)

    # --- SAFE RETRIEVAL ---
    try:
        retrieved_passages = retriever.search(question)
    except Exception as e:
        return {
            "answer": (
                "Sorry, something went wrong while searching the knowledge base."
            ),
            "error": str(e),
            "context": [],
        }

    # 3. If nothing is found → avoid LLM call
    if not retrieved_passages:
        return {
            "answer": (
                "Sorry, I could not find any relevant information in the knowledge "
                "base for this question."
            ),
            "context": [],
        }

    # 4. Build context
    if isinstance(retrieved_passages, list):
        context_str = "\n\n".join(map(str, retrieved_passages))
    else:
        context_str = str(retrieved_passages)

    # 5. System prompt for Llama 3.3
    system_prompt = (
        "You are a helpful assistant that answers questions about UIR "
        "using only the provided context."
    )

    # 6. Llama response
    answer = call_llama(
        system_prompt=system_prompt,
        question=question,
        context=context_str,
    )

    return {
        "answer": answer,
        "context": retrieved_passages,
    }
