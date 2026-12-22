from fastapi import APIRouter

from .rag import answer_question
from .schemas import ChatRequest, ChatResponse

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(data: ChatRequest):
    return answer_question(data.message)
