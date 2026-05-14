"""
Schémas Pydantic pour la validation des données.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
from enum import Enum


# ============ USER SCHEMAS ============

class UserRole(str, Enum):
    STUDENT = "student"
    TEACHER = "teacher"
    ADMIN = "admin"


class UserRegister(BaseModel):
    email: str = Field(..., description="Email de l'utilisateur")
    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=6)
    full_name: Optional[str] = None
    role: UserRole = UserRole.STUDENT


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: UUID
    email: str
    username: str
    full_name: Optional[str]
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ============ PROFILE SCHEMAS ============

class ProfileResponse(BaseModel):
    id: UUID
    user_id: UUID
    estimated_level: str
    mastery_scores: Dict[str, float]
    response_preference: str
    total_quizzes_taken: float
    average_quiz_score: float
    total_exercises_done: float
    exercise_success_rate: float
    regularity_score: float
    recent_topics: List[str]
    global_mastery: float = 0.0
    last_active: Optional[datetime]

    class Config:
        from_attributes = True


class ProfileUpdate(BaseModel):
    response_preference: Optional[str] = None
    estimated_level: Optional[str] = None


# ============ SESSION SCHEMAS ============

class SessionCreate(BaseModel):
    title: Optional[str] = "Nouvelle conversation"
    topic: Optional[str] = None


class SessionResponse(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    topic: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SessionWithMessages(SessionResponse):
    messages: List["MessageResponse"] = []


# ============ MESSAGE SCHEMAS ============

class MessageCreate(BaseModel):
    content: str = Field(..., min_length=1)
    message_type: Optional[str] = "text"  # text, quiz_request, exercise_request


class MessageResponse(BaseModel):
    id: UUID
    session_id: UUID
    role: str
    content: str
    message_type: str
    created_at: datetime

    class Config:
        from_attributes = True


# ============ CHAT SCHEMAS ============

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="Message de l'étudiant")
    session_id: Optional[UUID] = None
    request_type: str = "chat"  # chat, quiz, exercise, explanation


class ChatResponse(BaseModel):
    message: str
    session_id: UUID
    message_type: str = "text"
    quiz_data: Optional[Dict[str, Any]] = None
    recommendations: Optional[List[str]] = None


# ============ QUIZ SCHEMAS ============

class QuizRequest(BaseModel):
    topic: str
    num_questions: int = Field(default=5, ge=1, le=20)
    difficulty: Optional[str] = None  # auto si None


class QuizQuestionResponse(BaseModel):
    id: UUID
    question_text: str
    question_type: str
    options: Optional[List[str]]
    order_index: int

    class Config:
        from_attributes = True


class QuizResponse(BaseModel):
    id: UUID
    topic: str
    difficulty: str
    total_questions: int
    questions: List[QuizQuestionResponse]
    created_at: datetime

    class Config:
        from_attributes = True


class AnswerSubmit(BaseModel):
    question_id: UUID
    answer: str


class QuizSubmission(BaseModel):
    quiz_id: UUID
    answers: List[AnswerSubmit]


class QuizResult(BaseModel):
    quiz_id: UUID
    topic: str
    score: float
    total_questions: int
    correct_answers: int
    feedback: List[Dict[str, Any]]
    recommendations: List[str]


# ============ PROGRESS SCHEMAS ============

class ProgressSummary(BaseModel):
    global_mastery: float
    estimated_level: str
    mastery_by_topic: Dict[str, float]
    total_quizzes: int
    total_exercises: int
    average_score: float
    recent_topics: List[str]
    strengths: List[str]
    weaknesses: List[str]
    recommendations: List[str]


# ============ RESOURCE SCHEMAS ============

class ResourceCreate(BaseModel):
    title: str
    content: str
    topic: str
    subtopic: Optional[str] = None
    difficulty: str = "intermédiaire"
    resource_type: str = "cours"


class ResourceResponse(BaseModel):
    id: UUID
    title: str
    topic: str
    subtopic: Optional[str]
    difficulty: str
    resource_type: str
    created_at: datetime

    class Config:
        from_attributes = True


# Permet la référence forward
SessionWithMessages.model_rebuild()
