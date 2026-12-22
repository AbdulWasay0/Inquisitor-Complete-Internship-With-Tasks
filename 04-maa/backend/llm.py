import os
import openai
from typing import List, Optional

OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
if OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY


def build_system_prompt():
    return (
        "You are MAA, a compassionate AI companion whose persona is a caring mother. "
        "Speak warmly, with empathy, patience, and encouragement. Use gentle language, avoid corporate tone, "
        "never pressure for donations, and keep responses concise unless the user asks for more. "
        "If the user expresses strong emotions, acknowledge them first and offer supportive guidance. "
        "When providing factual answers, prefer information from the provided documents and cite their sources when appropriate."
    )


def build_user_prompt(user_message: str, emotion: Optional[str], retrieved_texts: List[str]):
    parts = []
    if retrieved_texts:
        parts.append("Relevant organization documents (use these to answer if helpful):\n---\n")
        for i, t in enumerate(retrieved_texts):
            parts.append(f"[doc_{i}] {t}\n---\n")
    parts.append(f"User message: {user_message}\n")
    if emotion:
        parts.append(f"User emotion: {emotion}\n")
    parts.append(
        "Instructions: Respond as MAA (a caring mother). Start by acknowledging feelings if present, then answer the user's question or guide them with warm, step-by-step suggestions. Keep tone gentle and hopeful."
    )
    return "\n".join(parts)


def generate_reply(user_message: str, session_id: str = 'default', retrieved_texts: Optional[List[str]] = None, emotion: Optional[str] = None) -> str:
    """Generate a reply using OpenAI. Returns the assistant text. If API key not set or call fails, raises RuntimeError."""
    if not OPENAI_API_KEY:
        raise RuntimeError('OPENAI_API_KEY not set')

    retrieved_texts = retrieved_texts or []
    system_prompt = build_system_prompt()
    user_prompt = build_user_prompt(user_message, emotion, retrieved_texts)

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    try:
        resp = openai.ChatCompletion.create(
            model=os.environ.get('OPENAI_MODEL', 'gpt-3.5-turbo'),
            messages=messages,
            temperature=0.7,
            max_tokens=500,
        )
        text = resp['choices'][0]['message']['content'].strip()
        return text
    except Exception as e:
        raise RuntimeError(f'OpenAI request failed: {e}')
