from database.mongo import get_database

def load_documents():
    db = get_database()
    collection = db["knowledge_base"]

    docs = []

    for doc in collection.find():
        category = doc.get("category_name", "")
        topic = doc.get("topic_id", "")
        lang = doc.get("language", "")
        keywords = ", ".join(doc.get("keywords", []))
        text = doc.get("text", "")

        # Final combined text for FAISS
        combined = (
            f"Category: {category}\n"
            f"Topic: {topic}\n"
            f"Language: {lang}\n"
            f"Keywords: {keywords}\n"
            f"Content: {text}"
        ).strip()

        if text:  # only keep real content
            docs.append(combined)

    return docs
