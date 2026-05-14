"""
Modèles Quiz, Question et RéponseÉtudiant.
Gère la génération et l'évaluation des quiz adaptatifs.
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Float, Integer, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy import Uuid as UUID
from app.database import Base


class Quiz(Base):
    __tablename__ = "quizzes"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    session_id = Column(String(36), ForeignKey("chat_sessions.id", ondelete="SET NULL"), nullable=True)
    topic = Column(String(100), nullable=False)  # ex: "algorithmique", "sql", "java"
    difficulty = Column(String(50), default="intermédiaire")  # débutant, intermédiaire, avancé
    score = Column(Float, nullable=True)  # score final (0-100)
    total_questions = Column(Integer, default=0)
    correct_answers = Column(Integer, default=0)
    is_completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    # Relations
    questions = relationship("Question", back_populates="quiz", cascade="all, delete-orphan")


class Question(Base):
    __tablename__ = "questions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    quiz_id = Column(String(36), ForeignKey("quizzes.id", ondelete="CASCADE"), nullable=False)
    question_text = Column(Text, nullable=False)
    question_type = Column(String(30), default="qcm")  # qcm, vrai_faux, code, ouvert
    options = Column(JSON, nullable=True)  # pour QCM: ["option1", "option2", ...]
    correct_answer = Column(Text, nullable=False)
    explanation = Column(Text, nullable=True)  # explication pédagogique de la réponse
    order_index = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relations
    quiz = relationship("Quiz", back_populates="questions")
    answers = relationship("StudentAnswer", back_populates="question", cascade="all, delete-orphan")


class StudentAnswer(Base):
    __tablename__ = "student_answers"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    question_id = Column(String(36), ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    answer_text = Column(Text, nullable=False)
    is_correct = Column(Boolean, nullable=True)
    feedback = Column(Text, nullable=True)  # feedback personnalisé
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relations
    question = relationship("Question", back_populates="answers")
