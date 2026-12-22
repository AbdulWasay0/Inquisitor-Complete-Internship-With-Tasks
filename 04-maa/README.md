# MAA Companion

MAA is a conversational prototype with a browser interface, a Python API and a small collection of reference documents. It keeps conversations separate by session ID.

[Interface](index.html) · [Browser client](script.js) · [FastAPI routes](backend/app.py) · [Reference documents](knowledge_base/)

## Follow a message

The browser sends a message and session ID to `POST /api/chat`. The backend saves the message, attempts to retrieve context from the local `maa_kb` collection and returns a reply with its sources. The documents cover the mission, donations, sponsorship and volunteering.

| Request | Purpose |
| --- | --- |
| `POST /api/chat` | Send a message |
| `GET /api/memory/{session_id}` | Read one conversation |
| `DELETE /api/memory/{session_id}` | Clear one conversation |

## Local demo

Use a separate environment for this prototype. From `04-maa`, run the following in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\.venv\Scripts\python.exe rag/ingest.py
.\.venv\Scripts\python.exe -m uvicorn backend.app:app --port 8000
```

The ingestion step downloads a sentence-transformer model on first use and builds a local Chroma index. Open `index.html` in a browser. The client sends messages to `http://127.0.0.1:8000/api/chat`. The [language model helper](backend/llm.py) reads the optional `OPENAI_API_KEY` from the backend environment.

Use sample conversations for local testing. The [memory module](backend/memory.py) writes messages to `backend/memory_store.json`, and the memory endpoints identify a conversation by its session ID. Keep this demo on localhost.
