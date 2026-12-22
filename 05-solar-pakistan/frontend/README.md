# Solar Pakistan website

The React and TanStack Start website combines solar guides, a product catalog, an installation walkthrough and a calculator. The [chat widget](src/components/site/SolarChat.tsx) sends questions to the FastAPI backend.

Run `npm install` and `npm run dev` in this directory. Use `npm run build` for a production build. Set `VITE_API_URL` before building if the API is hosted elsewhere.

The [calculator](src/routes/calculator.tsx) performs its own browser-side estimates. Test the [backend recommendation service](../backend/app/recommend.py) separately.

[Website routes](src/routes/) · [Local setup](../) · [Deployment](../delivery/DEPLOYMENT.md)
