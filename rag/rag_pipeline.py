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
    Call Llama 3.3 70B Instruct on OpenRouter with optional retrieved context.
    """
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    # Softer, more natural instruction
    user_message = (
        f"Question: {question}\n\n"
        f"Here is some information from the university knowledge base "
        f"(you may or may not need all of it):\n{context}\n\n"
        "Answer the student's question clearly and concisely. "
        "Do not talk about 'context' or 'knowledge base' in your answer. "
        "If some details are missing, you can complete them with your "
        "general knowledge, as long as the answer stays realistic for a "
        "Moroccan university like UIR."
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

    # 3. Retrieve passages (but don't block if it fails)
    try:
        retrieved_passages = retriever.search(question)
        retrieval_error = None
    except Exception as e:
        retrieved_passages = []
        retrieval_error = str(e)

    # 4. Build context (can be empty)
    if isinstance(retrieved_passages, list):
        context_str = "\n\n".join(map(str, retrieved_passages))
    else:
        context_str = str(retrieved_passages)

    # 5. System prompt – no “only use context”
    system_prompt = (
        "You are a helpful assistant for students at the Université "
        "Internationale de Rabat (UIR). Use the supplied information when "
        "it is useful, but speak naturally and avoid mentioning how you got "
        "the information. Be concise and student‑friendly."
    )

    # 6. Llama response (always called)
    answer = call_llama(
        system_prompt=system_prompt,
        question=question,
        context=context_str,
    )

    result = {
        "answer": answer,
        "context": retrieved_passages,
    }
    if retrieval_error:
        result["retrieval_error"] = retrieval_error

    return result
