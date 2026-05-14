"""
Routes d'authentification - Inscription, connexion, profil.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas import UserRegister, UserLogin, UserResponse, TokenResponse, ProfileResponse, ProfileUpdate
from app.services.auth_service import register_user, authenticate_user, create_access_token, get_current_user
from app.models.user import User
from app.models.student_profile import StudentProfile
from sqlalchemy import select

router = APIRouter(prefix="/api/auth", tags=["Authentification"])


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(data: UserRegister, db: AsyncSession = Depends(get_db)):
    """Inscription d'un nouvel utilisateur."""
    user = await register_user(email=data.email, username=data.username, password=data.password, full_name=data.full_name, role=data.role.value, db=db)
    token = create_access_token(data={"sub": str(user.id), "role": user.role.value})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.post("/login", response_model=TokenResponse)
async def login(data: UserLogin, db: AsyncSession = Depends(get_db)):
    """Connexion d'un utilisateur."""
    user = await authenticate_user(data.username, data.password, db)
    if not user:
        raise HTTPException(status_code=401, detail="Nom d'utilisateur ou mot de passe incorrect")
    token = create_access_token(data={"sub": str(user.id), "role": user.role.value})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.get("/me", response_model=UserResponse)
async def get_me(user: User = Depends(get_current_user)):
    """Récupère le profil de l'utilisateur connecté."""
    return UserResponse.model_validate(user)


@router.get("/profile", response_model=ProfileResponse)
async def get_profile(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Récupère le profil étudiant avec les scores de maîtrise."""
    r = await db.execute(select(StudentProfile).where(StudentProfile.user_id == user.id))
    profile = r.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Profil non trouvé")
    resp = ProfileResponse.model_validate(profile)
    resp.global_mastery = round(profile.global_mastery, 1)
    return resp


@router.put("/profile")
async def update_profile(data: ProfileUpdate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Met à jour les préférences du profil."""
    r = await db.execute(select(StudentProfile).where(StudentProfile.user_id == user.id))
    profile = r.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Profil non trouvé")
    if data.response_preference:
        profile.response_preference = data.response_preference
    if data.estimated_level:
        profile.estimated_level = data.estimated_level
    await db.flush()
    return {"message": "Profil mis à jour"}
