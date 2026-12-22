import os

from dotenv import load_dotenv
from openai import OpenAI

from .chroma_client import get_collection

load_dotenv()

NO_INFO = "I do not have enough information in the knowledge base."


def retrieve(question: str, n: int = 5):
    result = get_collection().query(query_texts=[question], n_results=n)
    docs = result.get("documents", [[]])[0]
    metas = result.get("metadatas", [[]])[0]
    pairs = [(doc, meta) for doc, meta in zip(docs, metas) if doc]
    sources = sorted({meta.get("filename", "knowledge") for _, meta in pairs})
    return pairs, sources


def answer_question(question: str):
    pairs, sources = retrieve(question)
    if not pairs:
        return {"answer": NO_INFO, "sources": [], "topic": "rag"}

    context = "\n\n".join(
        f"Source: {meta.get('filename')} | Section: {meta.get('section')}\n{doc}"
        for doc, meta in pairs
    )
    prompt = f"""You are a solar industry chatbot for Pakistan.
Answer only from the knowledge base context.
If the answer is missing, reply exactly: {NO_INFO}

Knowledge base:
{context}

Question: {question}
"""

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return {"answer": "LLM is not configured. Add OPENAI_API_KEY to .env.", "sources": sources, "topic": "rag"}

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    return {"answer": response.choices[0].message.content or NO_INFO, "sources": sources, "topic": "rag"}
