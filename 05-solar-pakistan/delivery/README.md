# Testing and delivery

**Abdul Wasay · AI-05 Group Lead**

My role was to check the integrated system, document how to run it and prepare the handoff. The internship test report reflects an earlier local ChromaDB setup. The [submitted application](../) uses Chroma Cloud and Gemini.

## Reproduce the checks

1. Follow the [setup guide](../README.md) and start the FastAPI server on port 8000.
2. From `05-solar-pakistan`, run `python delivery/smoke_test.py`. The [script](smoke_test.py) prints responses for inspection.
3. Confirm that the health response contains `ok`, the estimate includes a system size and the hybrid-system answer cites relevant documents.
4. Try the [32 chatbot questions](TEST_CASES.md) through the API and browser. Compare the returned answer, topic and sources. Record unexpected results separately from the original [test report](TEST_REPORT.md).
5. Follow the [deployment guide](DEPLOYMENT.md) to repeat the checks with the hosted frontend and backend.

The script uses the local API URL. The chat check calls the configured cloud services.
