import os

import chromadb
from dotenv import load_dotenv

load_dotenv()


def get_collection():
    client = chromadb.CloudClient(
        cloud_host=os.getenv("CHROMA_HOST", "api.trychroma.com"),
        tenant=os.getenv("CHROMA_TENANT"),
        database=os.getenv("CHROMA_DATABASE"),
        api_key=os.getenv("CHROMA_API_KEY"),
    )
    return client.get_or_create_collection(os.getenv("CHROMA_COLLECTION", "solar_knowledge"))
