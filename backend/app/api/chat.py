from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.utils.security import get_current_user
from app.chat.rag_engine import answer_question

router = APIRouter(prefix="/api/chat", tags=["AI Assistant"])


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str


@router.post("/ask", response_model=ChatResponse)
def ask(payload: ChatRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    answer = answer_question(
        db, payload.question, user_id=current_user.id, is_admin=(current_user.role == "admin")
    )
    return ChatResponse(answer=answer)
