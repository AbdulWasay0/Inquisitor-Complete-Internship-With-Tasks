# Solar Pakistan

**AI-05 · Inquisitors Society**
A solar information website, retrieval-augmented chatbot and household system estimator for Pakistan.

[Web application](frontend/) · [API](backend/) · [Knowledge base](backend/data/) · [QA and deployment](delivery/) · [Project walkthrough](planning/project-walkthrough.txt)

## Two paths through the application

| User request | How the application responds |
| --- | --- |
| “What is a hybrid solar system?” | The [chat handler](backend/app/chat.py) checks the topic, retrieves relevant passages and asks Gemini for an answer. The response includes source filenames when available. |
| “I use 600 units a month in Lahore and need four hours of backup.” | The [recommendation function](backend/app/recommend.py) uses structured inputs such as consumption, backup loads and roof area to estimate system size, panel count, inverter capacity and battery needs. |

These estimates illustrate the project formulas. The [reference files](backend/data/sources.md) record the sources used during the internship.

## Architecture

```mermaid
flowchart LR
    UI["React and TanStack Start"] --> API["FastAPI"]
    API --> Chat["POST /chat"]
    API --> Rec["POST /recommend"]
    Rec --> Estimate["Python sizing formulas"]
    Docs["Markdown documents"] --> Ingest["Index passages"]
    Ingest --> Embed["Gemini embeddings"]
    Embed --> DB[("Chroma Cloud")]
    Chat --> Search["Retrieve and filter passages"]
    Search <--> DB
    Search --> Answer["Gemini answer with sources"]
```

The [indexer](backend/app/ingest.py) stores document names and section titles with the embeddings. The [retriever](backend/app/rag.py) queries Chroma Cloud, excludes the source index, checks for overlapping terms and keeps up to three passages. The API can use recent conversation history to interpret follow-up questions.

## Run the submitted version

Start both terminals in `05-solar-pakistan`. Use Python, Node.js and npm. For retrieval, use your own Gemini API key and Chroma Cloud database.

### 1. Prepare the API

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

For a new checkout, fill in `GEMINI_API_KEY`, `CHROMA_API_KEY`, `CHROMA_TENANT` and `CHROMA_DATABASE` in the local `.env`. Choose a dedicated `CHROMA_COLLECTION` for your test data. The indexer sends the project documents to the embedding API and writes them to that collection.

```powershell
.\.venv\Scripts\python.exe -m app.ingest
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

Open [API documentation](http://127.0.0.1:8000/docs) or check [service health](http://127.0.0.1:8000/health). The health check returns `{"ok":true}` when the API is running. Use a chat request to verify retrieval and generation separately.

### 2. Start the website

```powershell
cd frontend
npm install
npm run dev
```

Open the address printed by Vite. The frontend defaults to `http://localhost:8000` for the API. Use `VITE_API_URL` to override it. If the website runs on a different origin, set `FRONTEND_URL` in the backend environment.

### 3. Exercise the API

From the project directory, run `python delivery/smoke_test.py` while the server is running. The script prints responses from `/health`, `/recommend` and `/chat`. Review the returned values against the [test cases](delivery/TEST_CASES.md). The [internship test report](delivery/TEST_REPORT.md) records the earlier local database setup.

## Team responsibilities

| Team member | Responsibility |
| --- | --- |
| Abdul Wasay · Group Lead | Integration testing, technical documentation and deployment |
| Sami Ullah | Knowledge base and reference documents |
| M Harris | ChromaDB, embeddings and retrieval infrastructure |
| Taha Ahmad | Chat API and frontend chatbot integration |
| Amna Asif | Recommendation engine |

[Assignment notes](planning/) · [Internship report](../06-submission/Abdul-Wasay-Inquisitors-Submission.pdf) · [Earlier implementations](../archive/)
