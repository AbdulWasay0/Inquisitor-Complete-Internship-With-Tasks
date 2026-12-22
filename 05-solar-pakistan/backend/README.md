# Solar Pakistan API

Start with the [environment and ingestion steps](../README.md) to connect Gemini and Chroma Cloud.

| Method | Route | Purpose |
| --- | --- | --- |
| GET | `/health` | Confirm that the server responds |
| GET | `/knowledge` | List the Markdown documents in [data](data/) |
| POST | `/chat` | Ask a question with optional history and receive an answer, topic and sources |
| POST | `/recommend` | Estimate a system from monthly usage, available roof space and backup preferences |

[Request and response schemas](app/schemas.py) · [Retrieval logic](app/rag.py) · [API smoke test](../delivery/smoke_test.py)
