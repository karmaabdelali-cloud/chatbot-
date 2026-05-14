"""
Routes de chat - Conversation avec le chatbot pédagogique.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.database import get_db
from app.schemas import ChatRequest, ChatResponse, SessionResponse, MessageResponse
from app.services.auth_service import get_current_user
from app.services.chat_service import chat_service
from app.models.user import User
from typing import List

router = APIRouter(prefix="/api/chat", tags=["Chat"])


@router.post("/message", response_model=ChatResponse)
async def send_message(data: ChatRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Envoie un message au chatbot et reçoit une réponse personnalisée."""
    result = await chat_service.process_message(user=user, message_content=data.message, session_id=data.session_id, request_type=data.request_type, db=db)
    return ChatResponse(**result)


@router.get("/sessions", response_model=List[SessionResponse])
async def get_sessions(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Liste toutes les sessions de chat de l'utilisateur."""
    sessions = await chat_service.get_user_sessions(user.id, db)
    return [SessionResponse.model_validate(s) for s in sessions]


@router.get("/sessions/{session_id}/messages", response_model=List[MessageResponse])
async def get_messages(session_id: UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Récupère les messages d'une session."""
    messages = await chat_service.get_session_messages(session_id, user.id, db)
    return [MessageResponse.model_validate(m) for m in messages]
