"""
Simple ingest script for Chroma + sentence-transformers embeddings.
Usage (after installing deps):
  pip install -r backend/requirements.txt  # requirements will include chromadb, sentence-transformers
  python rag/ingest.py

This script loads all .md files from knowledge_base/, splits them into chunks, computes embeddings, and stores them in a local Chroma collection.
"""
import os
from pathlib import Path
from typing import List

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

KB_DIR = Path(__file__).resolve().parents[1] / 'knowledge_base'
COLLECTION_NAME = 'maa_kb'

# Simple splitter
def split_text(text: str, chunk_size: int = 400, overlap: int = 50) -> List[str]:
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = words[i:i+chunk_size]
        chunks.append(' '.join(chunk))
        i += chunk_size - overlap
    return chunks


def load_docs():
    docs = []
    for p in KB_DIR.glob('*.md'):
        text = p.read_text(encoding='utf-8')
        docs.append({'id': p.name, 'text': text})
    return docs


def main():
    model = SentenceTransformer('all-MiniLM-L6-v2')

    # Start a local Chroma -- default directory persistence
    # Use duckdb+parquet implementation for local persistence
    # Use PersistentClient for local on-disk Chroma (recommended for this demo)
    client = chromadb.PersistentClient(path=str(Path.cwd() / 'chroma_db'))

    # create or get collection
    try:
        col = client.get_collection(name=COLLECTION_NAME)
    except Exception:
        col = client.create_collection(name=COLLECTION_NAME)

    docs = load_docs()
    ids = []
    metadatas = []
    texts = []
    embeddings = []

    for d in docs:
        chunks = split_text(d['text'])
        for i, c in enumerate(chunks):
            doc_id = f"{d['id']}_chunk_{i}"
            ids.append(doc_id)
            metadatas.append({'source': d['id']})
            texts.append(c)

    print(f"Computing embeddings for {len(texts)} chunks using sentence-transformers...")
    embeddings = model.encode(texts, show_progress_bar=True)

    print('Upserting into Chroma...')
    col.upsert(ids=ids, metadatas=metadatas, documents=texts, embeddings=embeddings.tolist())

    # PersistentClient stores data immediately; no explicit persist() method
    print('Ingest complete. Chroma DB persisted to ./chroma_db (via PersistentClient)')


if __name__ == '__main__':
    main()
