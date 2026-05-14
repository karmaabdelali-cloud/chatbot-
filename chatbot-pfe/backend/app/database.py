"""
Configuration de la base de données PostgreSQL avec SQLAlchemy async.
Gère la connexion, les sessions et la création des tables.
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.config import settings

# Moteur async pour SQLite (fallback sans Docker)
engine = create_async_engine(
    "sqlite+aiosqlite:///./chatbot.db",
    echo=False,
    connect_args={"check_same_thread": False}
)

# Fabrique de sessions async
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)


class Base(DeclarativeBase):
    """Classe de base pour tous les modèles SQLAlchemy."""
    pass


async def get_db() -> AsyncSession:
    """Dépendance FastAPI pour obtenir une session de base de données."""
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """Crée toutes les tables au démarrage."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
