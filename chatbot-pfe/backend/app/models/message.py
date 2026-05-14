"""
Modèle Message - Un message dans une conversation.
Rôle : utilisateur (étudiant) ou assistant (chatbot).
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy import Uuid as UUID
from app.database import Base
import enum


class MessageRole(str, enum.Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class Message(Base):
    __tablename__ = "messages"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String(36), ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False)
    role = Column(SQLEnum(MessageRole), nullable=False)
    content = Column(Text, nullable=False)
    message_type = Column(String(50), default="text")  # text, quiz, exercise, feedback
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relations
    session = relationship("ChatSession", back_populates="messages")

    def __repr__(self):
        return f"<Message {self.role} - {self.content[:50]}>"
