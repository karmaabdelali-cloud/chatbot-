"""
Routes de progression - Suivi des progrès de l'étudiant.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.services.auth_service import get_current_user
from app.services.adaptation_service import adaptation_service
from app.models.user import User

router = APIRouter(prefix="/api/progress", tags=["Progression"])


@router.get("/summary")
async def get_progress_summary(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Récupère le résumé de progression de l'étudiant (tableau de bord)."""
    return await adaptation_service.get_progress(user.id, db)
