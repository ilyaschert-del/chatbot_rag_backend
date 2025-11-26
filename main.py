from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from rag.rag_pipeline import ask_question

app = FastAPI()

# CORS so frontend (other port) can call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # during dev; restrict later if needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple health endpoint to confirm backend is running
@app.get("/")
def health():
    return {"status": "Backend OK"}

# RAG endpoint
@app.post("/ask")
def ask(question: str = Query(..., description="User question for the RAG bot")):
    try:
        result = ask_question(question)
        return result
    except Exception as e:
        # surfaces real backend errors in Swagger/UI/frontend
        return {"error": str(e)}
