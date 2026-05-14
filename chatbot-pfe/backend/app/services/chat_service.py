"""
Service de Chat - Gère les conversations et l'orchestration.
"""
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models.session import ChatSession
from app.models.message import Message, MessageRole
from app.models.student_profile import StudentProfile
from app.models.user import User
from app.services.llm_service import llm_service


class ChatService:
    async def process_message(self, user: User, message_content: str, session_id: Optional[UUID], request_type: str, db: AsyncSession) -> dict:
        session = await self._get_or_create_session(user, session_id, db)
        user_msg = Message(session_id=session.id, role=MessageRole.USER, content=message_content, message_type=request_type)
        db.add(user_msg)
        await db.flush()
        profile = await self._get_profile(user.id, db)
        level = profile.get_recommended_difficulty() if profile else "intermédiaire"
        history = await self._get_history(session.id, db)

        if request_type == "quiz":
            topic = self._detect_topic(message_content) or "algorithmique"
            quiz_data = await llm_service.generate_quiz(topic, level)
            questions = quiz_data.get("questions", [])
            resp = f"📝 **Quiz - {topic}** (Niveau: {level})\n\n"
            for i, q in enumerate(questions, 1):
                resp += f"**Q{i}**: {q['question_text']}\n"
                for j, o in enumerate(q.get("options", [])):
                    resp += f"  {chr(65+j)}) {o}\n"
                resp += "\n"
        elif request_type == "exercise":
            topic = self._detect_topic(message_content) or "algorithmique"
            ex = await llm_service.generate_exercise(topic, level)
            resp = f"💻 **{ex.get('title', 'Exercice')}**\n\n{ex.get('statement', '')}\n"
        else:
            resp = await llm_service.generate_response(message_content, student_level=level, history=history)

        assistant_msg = Message(session_id=session.id, role=MessageRole.ASSISTANT, content=resp, message_type=request_type)
        db.add(assistant_msg)
        if len(history) == 0:
            session.title = message_content[:100]
            t = self._detect_topic(message_content)
            if t: session.topic = t
        if profile:
            profile.last_active = datetime.utcnow()
        await db.flush()
        return {"message": resp, "session_id": str(session.id), "message_type": request_type}

    async def _get_or_create_session(self, user, session_id, db):
        if session_id:
            r = await db.execute(select(ChatSession).where(ChatSession.id == session_id, ChatSession.user_id == user.id))
            s = r.scalar_one_or_none()
            if s: s.updated_at = datetime.utcnow(); return s
        s = ChatSession(user_id=user.id); db.add(s); await db.flush(); return s

    async def _get_profile(self, user_id, db):
        r = await db.execute(select(StudentProfile).where(StudentProfile.user_id == user_id))
        return r.scalar_one_or_none()

    async def _get_history(self, session_id, db):
        r = await db.execute(select(Message).where(Message.session_id == session_id).order_by(Message.created_at).limit(20))
        return [{"role": m.role.value, "content": m.content} for m in r.scalars().all()]

    async def get_user_sessions(self, user_id, db):
        r = await db.execute(select(ChatSession).where(ChatSession.user_id == user_id).order_by(desc(ChatSession.updated_at)))
        return r.scalars().all()

    async def get_session_messages(self, session_id, user_id, db):
        r = await db.execute(select(ChatSession).where(ChatSession.id == session_id, ChatSession.user_id == user_id))
        if not r.scalar_one_or_none(): return []
        r = await db.execute(select(Message).where(Message.session_id == session_id).order_by(Message.created_at))
        return r.scalars().all()

    def _detect_topic(self, msg: str):
        m = msg.lower()
        for topic, kws in {"algorithmique": ["algorithme","algo","tri","boucle","récursivité"], "sql": ["sql","select","jointure","base de données"], "java": ["java","classe","héritage"], "python": ["python","liste","dictionnaire"], "structures_donnees": ["pile","file","arbre","graphe","liste chaînée"]}.items():
            if any(k in m for k in kws): return topic
        return None

chat_service = ChatService()
