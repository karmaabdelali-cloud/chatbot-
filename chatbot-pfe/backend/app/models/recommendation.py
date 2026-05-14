"""
Modèle Recommandation - Suggestions personnalisées pour l'étudiant.
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy import Uuid as UUID
from app.database import Base


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    topic = Column(String(100), nullable=False)
    recommendation_text = Column(Text, nullable=False)
    recommendation_type = Column(String(50), default="revision")  # revision, exercice, quiz, approfondissement
    priority = Column(String(20), default="moyenne")  # haute, moyenne, basse
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Recommendation {self.topic} - {self.recommendation_type}>"
