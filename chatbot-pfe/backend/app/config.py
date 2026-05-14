"""
Configuration de l'application Chatbot PFE.
Charge les variables d'environnement depuis le fichier .env
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Configuration centralisée de l'application."""

    # Base de données
    DATABASE_URL: str = "postgresql+asyncpg://chatbot_user:chatbot_pass_2026@localhost:5432/chatbot_pfe"
    DATABASE_URL_SYNC: str = "postgresql://chatbot_user:chatbot_pass_2026@localhost:5432/chatbot_pfe"

    # JWT
    JWT_SECRET_KEY: str = "pfe-chatbot-secret-key-change-in-production-2026"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 1440  # 24 heures

    # LLM
    LLM_PROVIDER: str = "ollama"  # "openai" ou "ollama"
    LLM_MODEL: str = "llama3"
    OPENAI_API_KEY: Optional[str] = None
    OLLAMA_BASE_URL: str = "http://localhost:11434"

    # Application
    APP_NAME: str = "NovaLearn - Plateforme E-learning IA"
    APP_VERSION: str = "1.0.0"
    CORS_ORIGINS: str = "http://localhost:5173"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
