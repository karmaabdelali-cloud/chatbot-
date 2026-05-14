"""
Modèle ProfilÉtudiant - Suivi de la progression et personnalisation.
Contient le score de maîtrise par thème et les préférences.
Formule : M = 0.5 × moyenne_quiz + 0.3 × réussite_exercices + 0.2 × régularité
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy import Uuid as UUID
from app.database import Base


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)

    # Niveau global estimé (débutant, intermédiaire, avancé)
    estimated_level = Column(String(50), default="débutant")

    # Score de maîtrise par thème : {"algorithmique": 65.0, "sql": 40.0, ...}
    mastery_scores = Column(JSON, default=dict)

    # Préférences d'interaction
    response_preference = Column(String(50), default="détaillée")  # "brève", "détaillée", "exemple_code"

    # Statistiques globales
    total_quizzes_taken = Column(Float, default=0)
    average_quiz_score = Column(Float, default=0.0)
    total_exercises_done = Column(Float, default=0)
    exercise_success_rate = Column(Float, default=0.0)
    regularity_score = Column(Float, default=0.0)  # basée sur la fréquence d'utilisation

    # Thèmes travaillés récemment
    recent_topics = Column(JSON, default=list)

    # Dates
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_active = Column(DateTime, default=datetime.utcnow)

    # Relations
    user = relationship("User", back_populates="profile")

    @property
    def global_mastery(self) -> float:
        """Calcule le score de maîtrise global : M = 0.5*quiz + 0.3*exercices + 0.2*régularité"""
        return (
            0.5 * self.average_quiz_score +
            0.3 * self.exercise_success_rate +
            0.2 * self.regularity_score
        )

    def get_recommended_difficulty(self, topic: str = None) -> str:
        """Détermine la difficulté recommandée selon le score de maîtrise."""
        score = self.mastery_scores.get(topic, self.global_mastery) if topic else self.global_mastery
        if score >= 80:
            return "avancé"
        elif score >= 50:
            return "intermédiaire"
        else:
            return "débutant"

    def __repr__(self):
        return f"<StudentProfile user_id={self.user_id} level={self.estimated_level}>"
