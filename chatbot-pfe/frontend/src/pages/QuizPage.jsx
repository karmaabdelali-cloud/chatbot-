import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuthStore } from '../store';
import { quizAPI } from '../api';

const TOPICS = [
  { id: 'algorithmique', name: 'Algorithmique', icon: '🧮', desc: 'Tri, recherche, complexité' },
  { id: 'sql', name: 'SQL', icon: '🗄️', desc: 'SELECT, JOIN, requêtes' },
  { id: 'java', name: 'Java', icon: '☕', desc: 'POO, héritage, classes' },
  { id: 'python', name: 'Python', icon: '🐍', desc: 'Listes, fonctions, modules' },
  { id: 'structures_donnees', name: 'Structures de données', icon: '🌳', desc: 'Piles, files, arbres' },
  { id: 'programmation_c', name: 'Langage C', icon: '⚙️', desc: 'Pointeurs, mémoire, I/O' },
];

export default function QuizPage() {
  const { user, logout } = useAuthStore();
  const [quiz, setQuiz] = useState(null);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const startQuiz = async (topicId) => {
    setLoading(true);
    setResult(null);
    setAnswers({});
    try {
      const { data } = await quizAPI.generate({ topic: topicId, num_questions: 5 });
      setQuiz(data);
    } catch (err) {
      alert('Erreur lors de la génération du quiz');
    }
    setLoading(false);
  };

  const submitQuiz = async () => {
    if (!quiz) return;
    setLoading(true);
    const answersList = Object.entries(answers).map(([qid, ans]) => ({ question_id: qid, answer: ans }));
    try {
      const { data } = await quizAPI.submit({ quiz_id: quiz.quiz_id, answers: answersList });
      setResult(data);
    } catch (err) {
      alert('Erreur lors de la soumission');
    }
    setLoading(false);
  };

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="sidebar-header">
          <div className="sidebar-logo">🤖</div>
          <div><div className="sidebar-title">NovaLearn</div><div className="sidebar-subtitle">Plateforme E-learning</div></div>
        </div>
        <nav className="sidebar-nav" style={{ flex: 1, borderTop: 'none' }}>
          <Link to="/" className="nav-item">💬 Chat</Link>
          <Link to="/dashboard" className="nav-item">📊 Tableau de bord</Link>
          <Link to="/quiz" className="nav-item active">📝 Quiz</Link>
          <button className="nav-item" onClick={logout}>🚪 Déconnexion</button>
        </nav>
      </aside>

      <main className="main-content">
        <header className="main-header">
          <h2>📝 Quiz Adaptatif</h2>
          <div className="user-badge">
            <div className="user-avatar">{user?.username?.[0]?.toUpperCase()}</div>
          </div>
        </header>

        <div className="quiz-page">
          {loading && <p style={{ textAlign: 'center', color: 'var(--primary-light)', padding: '40px', fontSize: '18px' }}>⏳ Génération en cours...</p>}

          {!quiz && !loading && !result && (
            <>
              <div className="quiz-header">
                <h2 style={{ fontSize: '24px', fontWeight: 700, color: 'var(--text-bright)', marginBottom: '8px' }}>Choisissez un thème</h2>
                <p style={{ color: 'var(--text-muted)' }}>Le quiz s'adapte automatiquement à votre niveau</p>
              </div>
              <div className="quiz-topic-grid">
                {TOPICS.map((t) => (
                  <div key={t.id} className="topic-card" onClick={() => startQuiz(t.id)}>
                    <div className="topic-icon">{t.icon}</div>
                    <div className="topic-name">{t.name}</div>
                    <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '4px' }}>{t.desc}</div>
                  </div>
                ))}
              </div>
            </>
          )}

          {quiz && !result && !loading && (
            <>
              <div className="quiz-header">
                <h2 style={{ fontSize: '20px', fontWeight: 700, color: 'var(--text-bright)' }}>
                  Quiz - {quiz.topic} <span style={{ fontSize: '14px', color: 'var(--primary-light)' }}>({quiz.difficulty})</span>
                </h2>
              </div>
              {quiz.questions.map((q, i) => (
                <div key={q.id} className="question-card">
                  <div className="question-number">Question {i + 1} / {quiz.total_questions}</div>
                  <div className="question-text">{q.question_text}</div>
                  {q.options && (
                    <div className="options-list">
                      {q.options.map((opt, j) => (
                        <div key={j} className={`option-item ${answers[q.id] === opt ? 'selected' : ''}`} onClick={() => setAnswers({ ...answers, [q.id]: opt })}>
                          {chr(65 + j)}) {opt}
                        </div>
                      ))}
                    </div>
                  )}
                  {!q.options && (
                    <input className="form-input" placeholder="Votre réponse..." value={answers[q.id] || ''} onChange={(e) => setAnswers({ ...answers, [q.id]: e.target.value })} style={{ marginTop: '8px' }} />
                  )}
                </div>
              ))}
              <button className="form-btn" onClick={submitQuiz} disabled={Object.keys(answers).length < quiz.questions.length} style={{ maxWidth: '300px', margin: '0 auto', display: 'block' }}>
                ✅ Soumettre mes réponses
              </button>
            </>
          )}

          {result && (
            <div className="animate-slide-up">
              <div className="stat-card" style={{ textAlign: 'center', marginBottom: '24px', borderColor: result.score >= 70 ? 'var(--success)' : result.score >= 40 ? 'var(--warning)' : 'var(--danger)' }}>
                <div style={{ fontSize: '48px', marginBottom: '8px' }}>{result.score >= 70 ? '🎉' : result.score >= 40 ? '💪' : '📚'}</div>
                <div className="stat-value" style={{ fontSize: '36px' }}>{result.score}%</div>
                <div className="stat-label">{result.correct_answers} / {result.total_questions} réponses correctes</div>
              </div>

              {result.feedback?.map((fb, i) => (
                <div key={i} className="question-card" style={{ borderLeftColor: fb.is_correct ? 'var(--success)' : 'var(--danger)', borderLeftWidth: '3px', borderLeftStyle: 'solid' }}>
                  <div className="question-text">{fb.is_correct ? '✅' : '❌'} {fb.question}</div>
                  <div style={{ fontSize: '13px', color: 'var(--text-secondary)', marginBottom: '8px' }}>
                    Votre réponse : <strong>{fb.your_answer}</strong> | Réponse correcte : <strong style={{ color: 'var(--success)' }}>{fb.correct_answer}</strong>
                  </div>
                  <div style={{ fontSize: '13px', color: 'var(--text-muted)', padding: '12px', background: 'var(--bg-tertiary)', borderRadius: '8px' }}>{fb.feedback}</div>
                </div>
              ))}

              {result.recommendations?.map((r, i) => (
                <div key={i} className="rec-item">{r}</div>
              ))}

              <button className="form-btn" onClick={() => { setQuiz(null); setResult(null); setAnswers({}); }} style={{ maxWidth: '300px', margin: '20px auto', display: 'block' }}>
                🔄 Nouveau quiz
              </button>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

function chr(code) { return String.fromCharCode(code); }

