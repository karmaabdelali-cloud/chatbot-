"""
Modèle RessourcePédagogique - Contenu de la base de connaissances.
Utilisé par le RAG pour fournir des réponses contextualisées.
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime
from sqlalchemy import Uuid as UUID
from app.database import Base


class PedagogicalResource(Base):
    __tablename__ = "pedagogical_resources"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(300), nullable=False)
    content = Column(Text, nullable=False)
    topic = Column(String(100), nullable=False, index=True)  # algorithmique, sql, java, etc.
    subtopic = Column(String(200), nullable=True)  # sous-thème: boucles, tableaux, etc.
    difficulty = Column(String(50), default="intermédiaire")
    resource_type = Column(String(50), default="cours")  # cours, exercice, corrigé, exemple
    source = Column(String(300), nullable=True)  # d'où vient le contenu
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Resource {self.title} ({self.topic})>"
