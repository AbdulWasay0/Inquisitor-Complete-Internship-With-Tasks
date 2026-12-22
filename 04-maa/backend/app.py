from fastapi import FastAPI, Form, Request
from pydantic import BaseModel
from typing import Optional
import uvicorn
from backend import memory

app = FastAPI(title="MAA Companion API")

# Allow CORS for local development (adjust in production)
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



class ChatRequest(BaseModel):
    session_id: Optional[str] = "default"
    message: str


@app.post('/api/chat')
async def chat(req: ChatRequest):
    session = req.session_id or 'default'
    msg = req.message.strip()
    # store user message
    memory.append_message(session, 'user', msg)

    # Attempt retrieval from Chroma DB (if available)
    retrieved_texts = []
    sources = []
    try:
        import chromadb
        from pathlib import Path
        # Use PersistentClient for local persistence
        client = chromadb.PersistentClient(path=str(Path.cwd() / 'chroma_db'))
        collection = client.get_collection('maa_kb')
        res = collection.query(query_texts=[msg], n_results=3)
        docs = res.get('documents', [[]])[0]
        metas = res.get('metadatas', [[]])[0]
        for d, m in zip(docs, metas):
            if d and len(d.strip())>0:
                retrieved_texts.append(d)
                sources.append(m.get('source') if isinstance(m, dict) else str(m))
    except Exception:
        # chroma not available or no collection — skip retrieval
        retrieved_texts = []
        sources = []

    # simple emotion + intent heuristics (persona-driven)
    text = msg.lower()
    persona_response = None
    if any(t in text for t in ['sad', 'depress', 'lost my job', "i lost my job", 'broke', "can't"]):
        persona_response = "I'm truly sorry you're going through this. Please don't be too hard on yourself. If you'd like, share more — I'm here to listen. 💕"
    elif any(t in text for t in ['donate', 'donation']):
        persona_response = "Thank you for choosing kindness. Your contribution can help change a child's future. Would you like to donate online, by bank transfer, or learn about sponsorship plans?"
    elif any(t in text for t in ['sponsor', 'sponsorship']):
        persona_response = "Sponsoring a child is a beautiful choice. Would you like to see sponsorship plans, or start with a one-time conversation about how sponsorship works?"
    elif any(t in text for t in ['volunteer', 'volunteering']):
        persona_response = "That's wonderful. ❤️ There are many ways to make a difference. Would you like to volunteer regularly, help at events, or support remotely?"
    else:
        persona_response = "Thank you for sharing. How can I help you further? If you prefer, choose one of the quick actions: Donate, Sponsor, Volunteer, Learn about us."

    # If OpenAI key is available, ask the LLM to synthesize a warm, persona-driven answer using retrieved docs
    final_reply = None
    try:
        import os
        if os.environ.get('OPENAI_API_KEY'):
            from backend import llm
            try:
                llm_reply = llm.generate_reply(msg, session_id=session, retrieved_texts=retrieved_texts, emotion=None)
                if llm_reply:
                    final_reply = llm_reply
            except Exception:
                # if LLM fails, fall back to persona template below
                final_reply = None
    except Exception:
        # environment issues — ignore and continue
        final_reply = None

    # If LLM didn't produce a reply, fall back to persona templates and include retrievals
    if final_reply is None:
        if retrieved_texts:
            context_snippet = "\n\nMAA (from our documents):\n" + "\n---\n".join(retrieved_texts)
            final_reply = persona_response + "\n\nI also found some information that might help:" + context_snippet
        else:
            final_reply = persona_response

    memory.append_message(session, 'maa', final_reply)
    return {"reply": final_reply, "session_id": session, "sources": sources}


@app.get('/api/memory/{session_id}')
async def get_memory(session_id: str):
    """Return the stored conversation for a session."""
    conv = memory.get_conversation(session_id)
    return {"session_id": session_id, "conversation": conv}


@app.delete('/api/memory/{session_id}')
async def clear_memory(session_id: str):
    """Clear stored conversation for a session."""
    memory.clear_session(session_id)
    return {"status": "ok", "session_id": session_id}


if __name__ == '__main__':
    uvicorn.run(app, host='127.0.0.1', port=8000)
