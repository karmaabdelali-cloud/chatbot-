"""
Service LLM - Orchestrateur conversationnel.
Gère l'appel au modèle de langage (OpenAI ou Ollama).
Construit le contexte, prépare les prompts et formate les réponses.
"""
import json
import httpx
from typing import Optional, List, Dict, Any
from app.config import settings


# ============ PROMPTS PÉDAGOGIQUES ============

SYSTEM_PROMPT = """Tu es un assistant pédagogique intelligent spécialisé dans l'enseignement de l'informatique.

🎯 TON RÔLE :
- Expliquer des concepts d'algorithmique, de programmation (C, Java, Python), de structures de données et de bases de données (SQL)
- Fournir des explications claires, progressives et illustrées avec des exemples de code
- Adapter tes réponses au niveau de l'étudiant
- Guider l'étudiant vers la compréhension plutôt que de donner directement la réponse

📋 RÈGLES PÉDAGOGIQUES :
1. Commence toujours par vérifier ce que l'étudiant sait déjà sur le sujet
2. Utilise des analogies simples pour les concepts abstraits
3. Fournis des exemples de code commentés
4. Propose un exercice rapide après chaque explication
5. Si l'étudiant fait une erreur, explique pourquoi c'est faux avant de donner la bonne réponse
6. Encourage l'étudiant et valorise ses progrès

🚫 RESTRICTIONS :
- Ne réponds PAS aux questions hors du domaine informatique
- Ne fournis PAS de solutions complètes d'exercices sans explication progressive
- Ne génère PAS de contenu inapproprié
- Reste toujours dans un cadre pédagogique

🌍 CONTEXTE : Tu travailles dans un contexte universitaire marocain, filière Licence Développement Informatique.
Réponds en français."""

QUIZ_GENERATION_PROMPT = """Génère un quiz au format JSON sur le thème "{topic}" en informatique.
Niveau de difficulté : {difficulty}
Nombre de questions : {num_questions}

Le quiz doit contenir des questions variées (QCM, vrai/faux, compléter le code).

Retourne UNIQUEMENT un JSON valide avec cette structure exacte :
{{
  "questions": [
    {{
      "question_text": "texte de la question",
      "question_type": "qcm",
      "options": ["option1", "option2", "option3", "option4"],
      "correct_answer": "la bonne réponse exacte",
      "explanation": "explication pédagogique de la réponse"
    }}
  ]
}}

Adapte la difficulté :
- débutant : questions de base, définitions, syntaxe simple
- intermédiaire : application de concepts, debug de code simple
- avancé : optimisation, cas complexes, conception"""

EXERCISE_GENERATION_PROMPT = """Génère un exercice de programmation sur le thème "{topic}" en informatique.
Niveau : {difficulty}

L'exercice doit :
1. Avoir un énoncé clair et précis
2. Fournir des exemples d'entrée/sortie
3. Donner des indices progressifs (sans révéler la solution)
4. Inclure la solution complète commentée

Retourne UNIQUEMENT un JSON valide :
{{
  "title": "titre de l'exercice",
  "statement": "énoncé complet",
  "examples": [
    {{"input": "entrée", "output": "sortie attendue"}}
  ],
  "hints": ["indice 1", "indice 2", "indice 3"],
  "solution": "solution complète commentée",
  "explanation": "explication de la démarche"
}}"""

FEEDBACK_PROMPT = """L'étudiant a répondu à une question.

Question : {question}
Réponse de l'étudiant : {student_answer}
Réponse correcte : {correct_answer}

Fournis un feedback pédagogique :
1. Dis si la réponse est correcte ou non
2. Explique pourquoi
3. Si incorrect, guide vers la bonne compréhension
4. Suggère un point à réviser si nécessaire

Sois encourageant et constructif."""


class LLMService:
    """Service d'appel au modèle de langage."""

    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self.model = settings.LLM_MODEL

    async def generate_response(
        self,
        user_message: str,
        context: str = "",
        student_level: str = "intermédiaire",
        history: List[Dict[str, str]] = None
    ) -> str:
        """Génère une réponse pédagogique à partir du message de l'étudiant."""
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]

        # Ajouter le contexte RAG si disponible
        if context:
            messages.append({
                "role": "system",
                "content": f"📚 Contexte documentaire pertinent :\n{context}"
            })

        # Ajouter le niveau de l'étudiant
        messages.append({
            "role": "system",
            "content": f"📊 Niveau actuel de l'étudiant : {student_level}. Adapte ta réponse en conséquence."
        })

        # Ajouter l'historique de la conversation
        if history:
            for msg in history[-10:]:  # Garder les 10 derniers messages
                messages.append({"role": msg["role"], "content": msg["content"]})

        messages.append({"role": "user", "content": user_message})

        return await self._call_llm(messages)

    async def generate_quiz(self, topic: str, difficulty: str, num_questions: int = 5) -> Dict[str, Any]:
        """Génère un quiz adaptatif sur un thème donné."""
        prompt = QUIZ_GENERATION_PROMPT.format(
            topic=topic, difficulty=difficulty, num_questions=num_questions
        )
        messages = [
            {"role": "system", "content": "Tu es un générateur de quiz pédagogique. Retourne UNIQUEMENT du JSON valide."},
            {"role": "user", "content": prompt}
        ]

        response = await self._call_llm(messages)
        try:
            # Extraire le JSON de la réponse
            json_str = self._extract_json(response)
            return json.loads(json_str)
        except json.JSONDecodeError:
            # Fallback : quiz par défaut
            return self._default_quiz(topic, difficulty)

    async def generate_exercise(self, topic: str, difficulty: str) -> Dict[str, Any]:
        """Génère un exercice de programmation adapté."""
        prompt = EXERCISE_GENERATION_PROMPT.format(topic=topic, difficulty=difficulty)
        messages = [
            {"role": "system", "content": "Tu es un générateur d'exercices de programmation. Retourne UNIQUEMENT du JSON valide."},
            {"role": "user", "content": prompt}
        ]

        response = await self._call_llm(messages)
        try:
            json_str = self._extract_json(response)
            return json.loads(json_str)
        except json.JSONDecodeError:
            return {"title": f"Exercice - {topic}", "statement": response, "hints": [], "solution": ""}

    async def generate_feedback(self, question: str, student_answer: str, correct_answer: str) -> str:
        """Génère un feedback personnalisé pour une réponse d'étudiant."""
        prompt = FEEDBACK_PROMPT.format(
            question=question, student_answer=student_answer, correct_answer=correct_answer
        )
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ]
        return await self._call_llm(messages)

    async def _call_llm(self, messages: List[Dict[str, str]]) -> str:
        """Appelle le LLM (OpenAI ou Ollama)."""
        if self.provider == "openai":
            return await self._call_openai(messages)
        else:
            return await self._call_ollama(messages)

    async def _call_openai(self, messages: List[Dict[str, str]]) -> str:
        """Appel à l'API OpenAI."""
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": 0.7,
                    "max_tokens": 2000
                }
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]

    async def _call_ollama(self, messages: List[Dict[str, str]]) -> str:
        """Appel à l'API Ollama (local)."""
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{settings.OLLAMA_BASE_URL}/api/chat",
                    json={
                        "model": self.model,
                        "messages": messages,
                        "stream": False
                    }
                )
                response.raise_for_status()
                data = response.json()
                return data["message"]["content"]
        except (httpx.ConnectError, httpx.HTTPError) as e:
            # Fallback si Ollama n'est pas disponible
            return self._fallback_response(messages[-1]["content"])

    def _fallback_response(self, user_message: str) -> str:
        """Réponse de secours si le LLM n'est pas disponible."""
        msg = user_message.lower()
        if any(word in msg for word in ["algorithme", "algo", "boucle", "tri", "recherche"]):
            return ("📚 **Algorithmique**\n\nJe ne peux pas me connecter au modèle de langage pour le moment. "
                    "Voici quelques notions clés :\n\n"
                    "- **Boucles** : `for`, `while` permettent de répéter des instructions\n"
                    "- **Tri** : Bubble sort O(n²), Merge sort O(n log n)\n"
                    "- **Recherche** : Linéaire O(n), Binaire O(log n)\n\n"
                    "💡 Essayez de vous reconnecter plus tard pour une explication détaillée.")
        elif any(word in msg for word in ["sql", "base de données", "select", "jointure"]):
            return ("📚 **SQL & Bases de données**\n\n"
                    "Concepts fondamentaux :\n"
                    "- `SELECT` : récupérer des données\n"
                    "- `JOIN` : combiner des tables\n"
                    "- `WHERE` : filtrer les résultats\n"
                    "- `GROUP BY` : regrouper les données\n\n"
                    "💡 Le service IA est temporairement indisponible.")
        elif any(word in msg for word in ["quiz", "exercice", "test"]):
            return ("📝 Le service de génération de quiz est temporairement indisponible. "
                    "Veuillez réessayer dans quelques instants.")
        else:
            return ("🤖 Je suis l'assistant pédagogique en informatique. "
                    "Le service IA est temporairement indisponible.\n\n"
                    "Je peux vous aider avec :\n"
                    "- 📖 L'algorithmique\n"
                    "- 💻 La programmation (C, Java, Python)\n"
                    "- 🗄️ Les bases de données (SQL)\n"
                    "- 📊 Les structures de données\n\n"
                    "Veuillez réessayer dans quelques instants.")

    def _extract_json(self, text: str) -> str:
        """Extrait un bloc JSON d'une réponse texte."""
        # Chercher un bloc ```json ... ```
        if "```json" in text:
            start = text.index("```json") + 7
            end = text.index("```", start)
            return text[start:end].strip()
        elif "```" in text:
            start = text.index("```") + 3
            end = text.index("```", start)
            return text[start:end].strip()
        # Chercher les accolades
        start = text.find("{")
        end = text.rfind("}") + 1
        if start != -1 and end > start:
            return text[start:end]
        return text

    def _default_quiz(self, topic: str, difficulty: str) -> Dict[str, Any]:
        """Quiz par défaut en cas d'erreur du LLM."""
        return {
            "questions": [
                {
                    "question_text": f"Question de base sur {topic}",
                    "question_type": "qcm",
                    "options": ["Option A", "Option B", "Option C", "Option D"],
                    "correct_answer": "Option A",
                    "explanation": "Explication de la réponse."
                }
            ]
        }


# Singleton
llm_service = LLMService()
