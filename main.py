from fastapi import FastAPI, Query
from rag.rag_pipeline import ask_question

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "Backend OK"}

@app.post("/ask")
def ask(question: str = Query(...)):
    try:
        result = ask_question(question)
        return {"retrieved_passages": result}
    except Exception as e:
        # This will reveal the REAL backend error in Swagger
        return {"error": str(e)}
