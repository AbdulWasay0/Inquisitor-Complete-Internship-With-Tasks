from pathlib import Path
from typing import List
import json
import os
import re
from difflib import SequenceMatcher

import requests
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


APP_DIR = Path(__file__).resolve().parent
load_dotenv(APP_DIR / ".env")
KNOWLEDGE_PATH = APP_DIR / "knowledge_base" / "hollowfall.txt"
INTENTS_PATH = APP_DIR / "knowledge_base" / "chatbot_intents.json"
OLLAMA_URL = os.getenv("OLLAMA_URL", "")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
DEFAULT_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://demo-repo-for-git.vercel.app",
]
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("FRONTEND_ORIGINS", ",".join(DEFAULT_ALLOWED_ORIGINS)).split(",")
    if origin.strip()
]

app = FastAPI(title="Hollow Fall Local Chatbot")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    answer: str
    source: str


def load_chunks() -> List[str]:
    text = KNOWLEDGE_PATH.read_text(encoding="utf-8")
    return [chunk.strip() for chunk in text.split("\n\n") if chunk.strip()]


def load_intents() -> dict:
    if not INTENTS_PATH.exists():
        return {}
    return json.loads(INTENTS_PATH.read_text(encoding="utf-8"))


CHUNKS = load_chunks()
INTENTS = load_intents()


def score_chunk(question: str, chunk: str) -> int:
    question_words = {
        word
        for word in re.findall(r"[a-z0-9]+", question.lower())
        if len(word) > 2
    }
    chunk_words = {
        word
        for word in re.findall(r"[a-z0-9]+", chunk.lower())
        if len(word) > 2
    }
    score = 0
    for question_word in question_words:
        if question_word in chunk_words:
            score += 2
            continue
        if any(words_are_close(question_word, chunk_word) for chunk_word in chunk_words):
            score += 1
    return score


def words_are_close(left: str, right: str) -> bool:
    if abs(len(left) - len(right)) > 2:
        return False
    if len(left) < 4 or len(right) < 4:
        return False
    return SequenceMatcher(None, left, right).ratio() >= 0.82


def retrieve_context(question: str, limit: int = 4) -> str:
    ranked = sorted(
        ((score_chunk(question, chunk), chunk) for chunk in CHUNKS),
        key=lambda item: item[0],
        reverse=True,
    )
    selected = [chunk for score, chunk in ranked if score > 0][:limit]
    if not selected:
        return ""
    return "\n\n".join(selected)


def normalize_message(message: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s']", " ", message.lower())).strip()


def match_intent(message: str) -> str:
    normalized = normalize_message(message)
    for intent in INTENTS.values():
        for pattern in intent.get("patterns", []):
            normalized_pattern = normalize_message(pattern)
            if normalized == normalized_pattern:
                return intent.get("response", "")
            if len(normalized) >= 4 and SequenceMatcher(None, normalized, normalized_pattern).ratio() >= 0.84:
                return intent.get("response", "")
    return ""


def ask_ollama(question: str, context: str) -> str:
    if not OLLAMA_URL:
        raise requests.RequestException("OLLAMA_URL is not configured.")

    prompt = f"""You are the official assistant for the HOLLOWFALL website.

Rules:
- Answer only using the context below.
- Do not invent details.
- If the answer is not in the context, say: "I couldn't find that information in the Hollow Fall knowledge base."
- Keep the answer short and helpful.

Context:
{context}

Question:
{question}
"""
    response = requests.post(
        OLLAMA_URL,
        json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
        timeout=45,
    )
    response.raise_for_status()
    return response.json().get("response", "").strip()


def fallback_answer(context: str) -> str:
    if not context:
        return "I couldn't find that information in the Hollow Fall knowledge base."
    first_block = context.split("\n\n", 1)[0]
    return first_block


@app.get("/health")
def health() -> dict:
    return {
        "ok": True,
        "local_chunks": len(CHUNKS),
        "intent_count": len(INTENTS),
        "ollama_configured": bool(OLLAMA_URL),
        "ollama_model": OLLAMA_MODEL,
    }


@app.get("/")
def home() -> dict:
    return {
        "message": "Hollow Fall backend is running successfully.",
        "docs": "/docs",
        "health": "/health",
    }


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    question = payload.message.strip()
    if not question:
        return ChatResponse(answer="Ask me something about Hollow Fall.", source="local")

    intent_answer = match_intent(question)
    if intent_answer:
        return ChatResponse(answer=intent_answer, source="intent")

    context = retrieve_context(question)
    if not context:
        return ChatResponse(
            answer="I couldn't find that information in the Hollow Fall knowledge base.",
            source="local",
        )

    try:
        answer = ask_ollama(question, context)
        return ChatResponse(answer=answer or fallback_answer(context), source="ollama")
    except requests.RequestException:
        return ChatResponse(answer=fallback_answer(context), source="local")
