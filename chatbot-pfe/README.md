# 🤖 NovaLearn - Chatbot Pédagogique Intelligent

**Conception et développement d'un chatbot intelligent pour la personnalisation de l'apprentissage en informatique**

> Projet de Fin d'Études - Licence Développement Informatique  
> Faculté des Sciences Ben M'Sick - Université Hassan II de Casablanca  
> 2025-2026

---

## 🎯 Objectif

Développer un assistant pédagogique intelligent capable de :
- 📖 Expliquer des concepts informatiques (algorithmique, SQL, Java, Python, structures de données)
- 📝 Générer des quiz et exercices adaptés au niveau de l'étudiant
- 📊 Suivre la progression et adapter la difficulté automatiquement
- 💡 Fournir des recommandations personnalisées

## 🏗️ Architecture

```
┌─────────────┐    ┌───────────────┐    ┌──────────────┐
│  Frontend   │◄──►│   Backend     │◄──►│  PostgreSQL   │
│  React.js   │    │   FastAPI     │    │  + pgvector   │
│  Vite       │    │   LangChain   │    │              │
└─────────────┘    └───────┬───────┘    └──────────────┘
                           │
                    ┌──────▼──────┐
                    │  LLM API    │
                    │ OpenAI /    │
                    │ Ollama      │
                    └─────────────┘
```

## 🛠️ Stack Technologique

| Couche | Technologie | Rôle |
|--------|-------------|------|
| Frontend | React.js + Vite | Interface utilisateur dynamique |
| Backend | FastAPI (Python) | API REST et orchestration |
| Base de données | PostgreSQL + pgvector | Stockage relationnel + vectoriel |
| IA | LangChain + OpenAI/Ollama | Génération de réponses et quiz |
| Auth | JWT + bcrypt | Authentification sécurisée |
| État | Zustand | Gestion d'état frontend |

## 🚀 Démarrage rapide

### Prérequis
- **Python** 3.10+
- **Node.js** 18+
- **Docker** (pour PostgreSQL)

### 1. Base de données
```bash
docker-compose up -d
```

### 2. Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate       # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend
```bash
cd frontend
npm install
npm run dev
```

### 4. Accès
- **Frontend** : http://localhost:5173
- **API Docs** : http://localhost:8000/docs
- **API Health** : http://localhost:8000/health

## 📁 Structure du projet

```
chatbot-pfe/
├── backend/
│   ├── app/
│   │   ├── main.py              # Point d'entrée FastAPI
│   │   ├── config.py            # Configuration
│   │   ├── database.py          # Connexion PostgreSQL
│   │   ├── schemas.py           # Schémas Pydantic
│   │   ├── models/              # Modèles SQLAlchemy
│   │   │   ├── user.py          # Utilisateur
│   │   │   ├── student_profile.py # Profil étudiant
│   │   │   ├── session.py       # Session de chat
│   │   │   ├── message.py       # Messages
│   │   │   ├── quiz.py          # Quiz & Questions
│   │   │   ├── resource.py      # Ressources pédagogiques
│   │   │   └── recommendation.py # Recommandations
│   │   ├── services/            # Logique métier
│   │   │   ├── auth_service.py  # Authentification JWT
│   │   │   ├── chat_service.py  # Orchestration du chat
│   │   │   ├── llm_service.py   # Appels LLM
│   │   │   └── adaptation_service.py # Moteur d'adaptation
│   │   └── routes/              # Endpoints API
│   │       ├── auth_routes.py   # /api/auth/*
│   │       ├── chat_routes.py   # /api/chat/*
│   │       ├── quiz_routes.py   # /api/quiz/*
│   │       └── progress_routes.py # /api/progress/*
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Router principal
│   │   ├── api.js               # Client API (Axios)
│   │   ├── store.js             # État global (Zustand)
│   │   ├── index.css            # Design system
│   │   └── pages/
│   │       ├── LoginPage.jsx    # Connexion
│   │       ├── RegisterPage.jsx # Inscription
│   │       ├── ChatPage.jsx     # Chat principal
│   │       ├── DashboardPage.jsx # Tableau de bord
│   │       └── QuizPage.jsx     # Quiz adaptatif
│   └── package.json
├── docker-compose.yml           # PostgreSQL + pgvector
├── .env                         # Configuration
└── README.md
```

## 🧠 Personnalisation de l'apprentissage

### Formule de maîtrise
```
M = 0.5 × moyenne_quiz + 0.3 × réussite_exercices + 0.2 × régularité
```

### Adaptation du niveau
| Score | Action |
|-------|--------|
| < 50% | Simplifier, revenir aux bases, quiz de diagnostic |
| 50-79% | Maintenir, proposer des exercices de consolidation |
| ≥ 80% | Augmenter la difficulté, explorer de nouveaux thèmes |

## 📝 Licence
Projet académique - Tous droits réservés © 2026
