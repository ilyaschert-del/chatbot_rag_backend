from database.mongo import get_database

def load_documents():
    db = get_database()
    collection = db["knowledge_base"]

    docs = []

    for doc in collection.find():
        # Extract keywords (list -> string)
        keywords = ", ".join(doc.get("keywords", []))

        # Extract French responses
        fr = doc.get("responses", {}).get("fr", {})
        fr_answer = fr.get("answer", "")
        fr_redirect = fr.get("redirect", "")

        # Extract English responses (optional for now)
        en = doc.get("responses", {}).get("en", {})
        en_answer = en.get("answer", "")
        en_redirect = en.get("redirect", "")

        # Build one combined text block for FAISS
        combined_text = f"""
        Keywords: {keywords}
        French Answer: {fr_answer}
        French Redirect: {fr_redirect}
        English Answer: {en_answer}
        English Redirect: {en_redirect}
        """

        docs.append(combined_text.strip())

    return docs
