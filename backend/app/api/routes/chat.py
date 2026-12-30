
from fastapi import APIRouter, HTTPException

from app.schemas.chat import ChatRequest
from app.services.ai.chat_service import chat_with_auditflow

router = APIRouter(
    prefix="/api/chat",
    tags=["AI Assistant"]
)


@router.post("/")
def chat(request: ChatRequest):

    try:
        answer = chat_with_auditflow(
            message=request.message,
            conversation_id=request.conversation_id
        )

        return {
            "conversation_id": request.conversation_id,
            "question": request.message,
            "answer": answer
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="AI assistant request failed."
        )
