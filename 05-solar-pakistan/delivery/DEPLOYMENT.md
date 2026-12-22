# Deployment guide

The frontend and backend are separate services. The paths below start at the repository root.

| Service | Root directory | Build | Start |
| --- | --- | --- | --- |
| Render API | `05-solar-pakistan/backend` | `pip install -r requirements.txt` | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| Vercel frontend | `05-solar-pakistan/frontend` | `npm run build` | Use the project's TanStack Start configuration |

## Connect the services

1. On the backend, configure the variables in [the environment template](../backend/.env.example). Keep the Gemini and Chroma values in the backend environment.
2. Run `python -m app.ingest` from the backend directory against the intended collection. Repeat when the reference documents change.
3. Check `GET /health` and `GET /knowledge` on the API host.
4. Set the frontend's `VITE_API_URL` to the API origin without a trailing slash. Set the API's `FRONTEND_URL` to the website origin. Rebuild the frontend after changing its environment.
5. From the website, send a solar question, inspect the returned sources and try the calculator. Check `POST /recommend` separately using the [sample payload](smoke_test.py).

If the API responds directly but the browser fails, compare the browser origin with `FRONTEND_URL`. If health works but chat fails, verify the Gemini model settings, the Chroma collection and the ingestion result.
