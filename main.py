from fastapi import FastAPI, Query
from rag.rag_pipeline import ask_question

app = FastAPI()

# Simple health endpoint to confirm backend is running
@app.get("/")
def health():
    return {"status": "Backend OK"}

# Current RAG endpoint – POST only (use /docs or a REST client)
@app.post("/ask")
def ask(question: str = Query(..., description="User question for the RAG bot")):
    try:
        result = ask_question(question)
        return result
    except Exception as e:
        # surfaces real backend errors in Swagger UI
        return {"error": str(e)}
