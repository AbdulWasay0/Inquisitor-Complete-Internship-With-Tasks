"""
Push knowledge_base documents to Chroma Cloud using the OpenAPI endpoints.
Requires env vars:
  CHROMA_HOST (e.g. https://api.trychroma.com)
  CHROMA_API_KEY (x-chroma-token header)
  CHROMA_TENANT (tenant UUID)
  CHROMA_DATABASE (database name)

This script:
 - creates the database (if not exists)
 - creates a collection (get_or_create)
 - chunks documents and computes embeddings locally using sentence-transformers
 - upserts records into the collection with metadata (source, chunk_index)

Usage:
  set CHROMA_HOST=https://api.trychroma.com
  set CHROMA_API_KEY=...
  set CHROMA_TENANT=...
  set CHROMA_DATABASE=...
  .\.venv\Scripts\python.exe rag\chroma_cloud_push.py

"""
import os
import requests
from pathlib import Path
from sentence_transformers import SentenceTransformer
import math
import time

CHROMA_HOST = os.environ.get('CHROMA_HOST', 'https://api.trychroma.com').rstrip('/')
CHROMA_API_KEY = os.environ.get('CHROMA_API_KEY')
CHROMA_TENANT = os.environ.get('CHROMA_TENANT')
CHROMA_DATABASE = os.environ.get('CHROMA_DATABASE')

if not CHROMA_API_KEY or not CHROMA_TENANT or not CHROMA_DATABASE:
    raise SystemExit('Please set CHROMA_API_KEY, CHROMA_TENANT, and CHROMA_DATABASE in environment')

HEADERS = {
    'Content-Type': 'application/json',
    'x-chroma-token': CHROMA_API_KEY
}

KB_DIR = Path(__file__).resolve().parents[1] / 'knowledge_base'
COLLECTION_NAME = 'maa_kb'

MODEL_NAME = 'all-MiniLM-L6-v2'  # local embedding model for dense embeddings

# splitter

def split_text(text: str, chunk_size: int = 400, overlap: int = 50):
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = words[i:i+chunk_size]
        chunks.append(' '.join(chunk))
        i += chunk_size - overlap
    return chunks


def ensure_database():
    url = f"{CHROMA_HOST}/api/v2/tenants/{CHROMA_TENANT}/databases"
    payload = {"name": CHROMA_DATABASE}
    r = requests.post(url, json=payload, headers=HEADERS)
    if r.status_code in (200,201):
        print('Database ensured or created')
    elif r.status_code == 409:
        print('Database already exists')
    else:
        print('Create database response:', r.status_code, r.text)


def ensure_collection():
    url = f"{CHROMA_HOST}/api/v2/tenants/{CHROMA_TENANT}/databases/{CHROMA_DATABASE}/collections"
    payload = {"name": COLLECTION_NAME, "get_or_create": True}
    r = requests.post(url, json=payload, headers=HEADERS)
    if r.status_code in (200,201):
        print('Collection created or retrieved')
        return r.json().get('id') or COLLECTION_NAME
    else:
        raise SystemExit(f'Failed to create/get collection: {r.status_code} {r.text}')


def load_docs():
    docs = []
    for p in KB_DIR.glob('*.md'):
        text = p.read_text(encoding='utf-8')
        docs.append({'id': p.name, 'text': text})
    return docs


def compute_embeddings(texts):
    model = SentenceTransformer(MODEL_NAME)
    embeddings = model.encode(texts, show_progress_bar=True)
    return embeddings.tolist()


def upsert_collection(collection_id, ids, embeddings, documents, metadatas):
    url = f"{CHROMA_HOST}/api/v2/tenants/{CHROMA_TENANT}/databases/{CHROMA_DATABASE}/collections/{collection_id}/upsert"
    payload = {
        'ids': ids,
        'embeddings': embeddings,
        'documents': documents,
        'metadatas': metadatas
    }
    r = requests.post(url, json=payload, headers=HEADERS)
    if r.status_code == 200:
        print(f'Upserted {len(ids)} records')
    else:
        print('Upsert failed:', r.status_code, r.text)
        raise SystemExit('Upsert failed')


def main():
    print('Ensuring database...')
    ensure_database()
    print('Ensuring collection...')
    collection_id = ensure_collection()

    docs = load_docs()
    all_texts = []
    all_ids = []
    all_metadatas = []
    all_docs = []

    for doc in docs:
        chunks = split_text(doc['text'])
        for i, c in enumerate(chunks):
            rec_id = f"{doc['id']}_chunk_{i}"
            all_ids.append(rec_id)
            all_docs.append(c)
            all_metadatas.append({'source': doc['id'], 'chunk': i})

    print(f'Computing embeddings for {len(all_docs)} chunks using {MODEL_NAME}...')
    embeddings = compute_embeddings(all_docs)

    # Batch upserts to avoid too large requests
    batch_size = 64
    for i in range(0, len(all_ids), batch_size):
        j = min(i + batch_size, len(all_ids))
        print(f'Upserting batch {i}..{j}')
        upsert_collection(collection_id, all_ids[i:j], embeddings[i:j], all_docs[i:j], all_metadatas[i:j])
        time.sleep(0.2)

    print('All done.')


if __name__ == '__main__':
    main()
