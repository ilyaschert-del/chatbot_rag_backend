import os
from pymongo import MongoClient
from dotenv import load_dotenv   # ADD THIS!!!

load_dotenv()   # ADD THIS!!!

def get_mongo_client():
    mongo_url = os.getenv("MONGO_URL")
    if not mongo_url:
        raise Exception("MONGO_URL is missing in .env")

    client = MongoClient(mongo_url)
    return client

def get_database():
    client = get_mongo_client()
    return client["uir_chatbot"]
