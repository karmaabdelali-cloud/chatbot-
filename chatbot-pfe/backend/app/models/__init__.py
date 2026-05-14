"""
Modèles SQLAlchemy - Entités du système.
Basé sur le diagramme de classes du rapport PFE.
"""
from app.models.user import User
from app.models.student_profile import StudentProfile
from app.models.session import ChatSession
from app.models.message import Message
from app.models.quiz import Quiz, Question, StudentAnswer
from app.models.resource import PedagogicalResource
from app.models.recommendation import Recommendation

__all__ = [
    "User", "StudentProfile", "ChatSession", "Message",
    "Quiz", "Question", "StudentAnswer",
    "PedagogicalResource", "Recommendation"
]
