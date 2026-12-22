# Hollowfall

A horror game website built with React, TypeScript and TanStack Start. Visitors can explore the story, characters and gallery, then ask a FastAPI chatbot about the game.

![Hollowfall website artwork](frontend/src/assets/hero.jpg)

[Page source](frontend/src/routes/index.tsx) · [Chat widget](frontend/src/components/ChatbotWidget.tsx) · [API](backend/main.py) · [Deployment notes](deploy/)

## How the assistant answers

1. The backend checks the question against [known intents](backend/knowledge_base/chatbot_intents.json).
2. If there is no match, it looks for relevant passages in the [game guide](backend/knowledge_base/hollowfall.txt).
3. When Ollama is available, the backend asks the model to answer using that context. If the request fails, it can return a local answer.

## Run locally

Use Python and Node.js with npm. Start both terminals in `03-hollowfall`.

**Terminal 1 · API**

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

**Terminal 2 · Website**

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite. The chat widget expects the API at `http://localhost:8000`. To use a different backend, set `VITE_CHATBOT_API_URL` before starting Vite.

The optional model defaults to `llama3.2:3b`. Set `OLLAMA_MODEL` to match your installed model. For a local server, use `http://localhost:11434/api/generate` as `OLLAMA_URL`.

[Original project notes](PROJECT-NOTES.md) · [Earlier frontend](../archive/hollowfall-frontend/)
