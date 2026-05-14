"""
Routes de quiz - Génération et évaluation de quiz adaptatifs.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.database import get_db
from app.schemas import QuizRequest, QuizResponse, QuizSubmission, QuizResult
from app.services.auth_service import get_current_user
from app.services.llm_service import llm_service
from app.services.adaptation_service import adaptation_service
from app.models.user import User
from app.models.student_profile import StudentProfile
from app.models.quiz import Quiz, Question, StudentAnswer
from sqlalchemy import select
from datetime import datetime

router = APIRouter(prefix="/api/quiz", tags=["Quiz"])


@router.post("/generate")
async def generate_quiz(data: QuizRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Génère un quiz adaptatif sur un thème donné."""
    # Déterminer la difficulté si non spécifiée
    difficulty = data.difficulty
    if not difficulty:
        r = await db.execute(select(StudentProfile).where(StudentProfile.user_id == user.id))
        profile = r.scalar_one_or_none()
        difficulty = profile.get_recommended_difficulty(data.topic) if profile else "intermédiaire"

    quiz_data = await llm_service.generate_quiz(data.topic, difficulty, data.num_questions)
    questions_data = quiz_data.get("questions", [])

    # Sauvegarder le quiz en DB
    quiz = Quiz(user_id=user.id, topic=data.topic, difficulty=difficulty, total_questions=len(questions_data))
    db.add(quiz)
    await db.flush()

    db_questions = []
    for i, q in enumerate(questions_data):
        question = Question(quiz_id=quiz.id, question_text=q["question_text"], question_type=q.get("question_type", "qcm"), options=q.get("options"), correct_answer=q["correct_answer"], explanation=q.get("explanation", ""), order_index=i)
        db.add(question)
        db_questions.append(question)
    await db.flush()

    return {"quiz_id": str(quiz.id), "topic": quiz.topic, "difficulty": difficulty, "total_questions": len(db_questions), "questions": [{"id": str(q.id), "question_text": q.question_text, "question_type": q.question_type, "options": q.options, "order_index": q.order_index} for q in db_questions]}


@router.post("/submit")
async def submit_quiz(data: QuizSubmission, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Soumet les réponses d'un quiz et reçoit feedback + score."""
    r = await db.execute(select(Quiz).where(Quiz.id == data.quiz_id, Quiz.user_id == user.id))
    quiz = r.scalar_one_or_none()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz non trouvé")

    correct = 0
    feedback_list = []

    for ans in data.answers:
        r = await db.execute(select(Question).where(Question.id == ans.question_id, Question.quiz_id == quiz.id))
        question = r.scalar_one_or_none()
        if not question:
            continue

        is_correct = ans.answer.strip().lower() == question.correct_answer.strip().lower()
        if is_correct:
            correct += 1

        fb = await llm_service.generate_feedback(question.question_text, ans.answer, question.correct_answer)
        student_answer = StudentAnswer(question_id=question.id, user_id=user.id, answer_text=ans.answer, is_correct=is_correct, feedback=fb)
        db.add(student_answer)
        feedback_list.append({"question": question.question_text, "your_answer": ans.answer, "correct_answer": question.correct_answer, "is_correct": is_correct, "feedback": fb})

    score = round((correct / quiz.total_questions) * 100, 1) if quiz.total_questions > 0 else 0
    quiz.score = score
    quiz.correct_answers = correct
    quiz.is_completed = True
    quiz.completed_at = datetime.utcnow()

    # Mettre à jour la maîtrise
    await adaptation_service.update_mastery(user.id, quiz.topic, score, db)
    await db.flush()

    recs = []
    if score < 50:
        recs.append(f"Révisez les bases de {quiz.topic}")
    elif score < 80:
        recs.append(f"Continuez à pratiquer {quiz.topic}")
    else:
        recs.append(f"Bravo ! Explorez des sujets avancés en {quiz.topic}")

    return {"quiz_id": str(quiz.id), "topic": quiz.topic, "score": score, "total_questions": quiz.total_questions, "correct_answers": correct, "feedback": feedback_list, "recommendations": recs}
