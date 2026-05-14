"""
Point d'entrée principal - FastAPI Application.
Chatbot Pédagogique Intelligent pour la personnalisation de l'apprentissage.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import settings
from app.database import init_db

# Import des modèles pour que SQLAlchemy les enregistre
from app.models import *  # noqa


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Cycle de vie de l'application : initialise la DB au démarrage."""
    print("Demarrage du Chatbot Pedagogique PFE...")
    await init_db()
    print("Base de donnees initialisee")
    yield
    print("Arret du serveur")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="API du chatbot pédagogique intelligent pour la personnalisation de l'apprentissage en informatique",
    lifespan=lifespan
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Enregistrement des routes
from app.routes.auth_routes import router as auth_router
from app.routes.chat_routes import router as chat_router
from app.routes.quiz_routes import router as quiz_router
from app.routes.progress_routes import router as progress_router

app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(quiz_router)
app.include_router(progress_router)


@app.get("/", tags=["Santé"])
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "En ligne",
        "docs": "/docs"
    }


@app.get("/health", tags=["Santé"])
async def health_check():
    return {"status": "ok", "llm_provider": settings.LLM_PROVIDER, "llm_model": settings.LLM_MODEL}
