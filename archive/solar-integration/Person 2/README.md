# Person 2 - Chroma Cloud + Embeddings

This module uploads the solar knowledge documents into Chroma Cloud for RAG search.

## Setup

```powershell
cd "Person 2"
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Put the real `CHROMA_API_KEY` in `.env`.

## Ingest

```powershell
python -m app.ingest
```

Expected output:

```txt
Uploaded X chunks from 6 files to Chroma Cloud.
```

## Test Search

```powershell
python -m app.search
```

## What This Completes

- Reads all markdown files from `data/`
- Splits documents under Chroma's 16 KiB document limit
- Stores `filename`, `section`, `chunk_id`, and `doc_id` metadata
- Uses `get_or_create_collection`
- Uploads/searches through Chroma Cloud using `chromadb.CloudClient`

## Notes For Person 3

Use `app/search.py` inside the backend RAG API. Return `answer` and `sources` from the retrieved metadata.
