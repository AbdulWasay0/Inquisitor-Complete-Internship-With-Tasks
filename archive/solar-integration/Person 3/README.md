# Person 3 - RAG Chat API

This folder replaces the keyword chatbot with a real RAG API:

1. `/chat` receives the user question.
2. `rag.py` searches Chroma Cloud for the top knowledge chunks.
3. The retrieved chunks become the LLM context.
4. The API returns an answer with source filenames.

## Setup

```powershell
cd "Person 3"
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and add:

- `CHROMA_API_KEY`
- `OPENAI_API_KEY`

The Chroma database values are already filled for the project.

## Run

```powershell
python -m uvicorn app.main:app --reload --port 8001
```

## Test

In another PowerShell window:

```powershell
Invoke-RestMethod -Method Post `
  -Uri "http://127.0.0.1:8001/chat" `
  -ContentType "application/json" `
  -Body '{"message":"What size solar system do I need for 600 monthly units?"}'
```

Expected response:

```json
{
  "answer": "...",
  "sources": ["solar_basics.md", "pricing.md"],
  "topic": "rag"
}
```

## Backend Integration

To connect it to the real backend, copy these files into `backend/app`:

- `rag.py`
- `chroma_client.py`
- `chat.py`

Then add these packages to `backend/requirements.txt`:

```txt
chromadb
python-dotenv
openai
```

The frontend already calls the backend `/chat`, so once backend `/chat` uses this RAG code, the website chatbot becomes RAG-connected.
