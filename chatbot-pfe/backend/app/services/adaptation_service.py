"""
Service d'adaptation - Moteur de personnalisation du niveau.
Implémente la formule : M = 0.5 × quiz + 0.3 × exercices + 0.2 × régularité
"""
from uuid import UUID
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.student_profile import StudentProfile
from app.models.quiz import Quiz
from app.models.recommendation import Recommendation


class AdaptationService:
    async def update_mastery(self, user_id: UUID, topic: str, quiz_score: float, db: AsyncSession):
        """Met à jour le score de maîtrise après un quiz."""
        r = await db.execute(select(StudentProfile).where(StudentProfile.user_id == user_id))
        profile = r.scalar_one_or_none()
        if not profile:
            return

        scores = dict(profile.mastery_scores or {})
        old = scores.get(topic, 50.0)
        # Moyenne pondérée avec le nouveau score
        scores[topic] = round(0.7 * old + 0.3 * quiz_score, 1)
        profile.mastery_scores = scores

        # Mettre à jour les stats
        profile.total_quizzes_taken += 1
        total = profile.total_quizzes_taken
        profile.average_quiz_score = round(((profile.average_quiz_score * (total - 1)) + quiz_score) / total, 1)

        # Mettre à jour le niveau estimé
        g = profile.global_mastery
        if g >= 80:
            profile.estimated_level = "avancé"
        elif g >= 50:
            profile.estimated_level = "intermédiaire"
        else:
            profile.estimated_level = "débutant"

        profile.updated_at = datetime.utcnow()
        await db.flush()

        # Générer des recommandations
        await self._generate_recommendations(user_id, topic, scores[topic], db)

    async def _generate_recommendations(self, user_id: UUID, topic: str, score: float, db: AsyncSession):
        """Génère des recommandations personnalisées basées sur le score."""
        if score < 50:
            text = f"📚 Votre score en {topic} est de {score}%. Nous vous recommandons de revoir les bases et de refaire un quiz de diagnostic."
            rtype = "revision"
            priority = "haute"
        elif score < 80:
            text = f"📈 Bon progrès en {topic} ({score}%) ! Continuez avec des exercices de consolidation pour renforcer vos acquis."
            rtype = "exercice"
            priority = "moyenne"
        else:
            text = f"🌟 Excellent en {topic} ({score}%) ! Vous pouvez passer à des exercices avancés ou explorer un nouveau thème."
            rtype = "approfondissement"
            priority = "basse"

        rec = Recommendation(user_id=user_id, topic=topic, recommendation_text=text, recommendation_type=rtype, priority=priority)
        db.add(rec)
        await db.flush()

    async def get_progress(self, user_id: UUID, db: AsyncSession) -> dict:
        """Récupère le résumé de progression d'un étudiant."""
        r = await db.execute(select(StudentProfile).where(StudentProfile.user_id == user_id))
        profile = r.scalar_one_or_none()
        if not profile:
            return {"global_mastery": 0, "estimated_level": "débutant", "mastery_by_topic": {}, "total_quizzes": 0, "total_exercises": 0, "average_score": 0, "recent_topics": [], "strengths": [], "weaknesses": [], "recommendations": []}

        scores = profile.mastery_scores or {}
        strengths = [t for t, s in scores.items() if s >= 70]
        weaknesses = [t for t, s in scores.items() if s < 50]

        # Récupérer les recommandations récentes
        r = await db.execute(select(Recommendation).where(Recommendation.user_id == user_id, Recommendation.is_read == False).limit(5))
        recs = [rec.recommendation_text for rec in r.scalars().all()]

        return {
            "global_mastery": round(profile.global_mastery, 1),
            "estimated_level": profile.estimated_level,
            "mastery_by_topic": scores,
            "total_quizzes": int(profile.total_quizzes_taken),
            "total_exercises": int(profile.total_exercises_done),
            "average_score": round(profile.average_quiz_score, 1),
            "recent_topics": profile.recent_topics or [],
            "strengths": strengths,
            "weaknesses": weaknesses,
            "recommendations": recs
        }

adaptation_service = AdaptationService()
