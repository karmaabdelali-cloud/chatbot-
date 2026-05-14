import { useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuthStore, useProgressStore } from '../store';

export default function DashboardPage() {
  const { user, logout, fetchProfile, profile } = useAuthStore();
  const { progress, fetchProgress, isLoading } = useProgressStore();

  useEffect(() => { fetchProgress(); fetchProfile(); }, []);

  const mastery = progress?.mastery_by_topic || {};
  const topics = Object.entries(mastery);

  const getBarClass = (val) => val >= 70 ? 'high' : val >= 40 ? 'mid' : 'low';

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="sidebar-header">
          <div className="sidebar-logo">🤖</div>
          <div><div className="sidebar-title">NovaLearn</div><div className="sidebar-subtitle">Plateforme E-learning</div></div>
        </div>
        <nav className="sidebar-nav" style={{ flex: 1, borderTop: 'none' }}>
          <Link to="/" className="nav-item">💬 Chat</Link>
          <Link to="/dashboard" className="nav-item active">📊 Tableau de bord</Link>
          <Link to="/quiz" className="nav-item">📝 Quiz</Link>
          <button className="nav-item" onClick={logout}>🚪 Déconnexion</button>
        </nav>
      </aside>

      <main className="main-content">
        <header className="main-header">
          <h2>📊 Ma Progression</h2>
          <div className="user-badge">
            <div className="user-avatar">{user?.username?.[0]?.toUpperCase()}</div>
            <span style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>{user?.full_name || user?.username}</span>
          </div>
        </header>

        <div className="dashboard">
          {isLoading ? (
            <p style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '40px' }}>⏳ Chargement...</p>
          ) : (
            <>
              <div className="dashboard-grid">
                <div className="stat-card">
                  <div className="stat-icon primary">🎯</div>
                  <div className="stat-value">{progress?.global_mastery || 0}%</div>
                  <div className="stat-label">Maîtrise globale</div>
                </div>
                <div className="stat-card">
                  <div className="stat-icon success">📝</div>
                  <div className="stat-value">{progress?.total_quizzes || 0}</div>
                  <div className="stat-label">Quiz complétés</div>
                </div>
                <div className="stat-card">
                  <div className="stat-icon warning">📈</div>
                  <div className="stat-value">{progress?.average_score || 0}%</div>
                  <div className="stat-label">Score moyen</div>
                </div>
                <div className="stat-card">
                  <div className="stat-icon info">🏆</div>
                  <div className="stat-value" style={{ fontSize: '20px', textTransform: 'capitalize' }}>{progress?.estimated_level || 'débutant'}</div>
                  <div className="stat-label">Niveau estimé</div>
                </div>
              </div>

              {topics.length > 0 && (
                <div className="progress-section">
                  <h3 className="progress-title">📚 Maîtrise par thème</h3>
                  {topics.map(([topic, score]) => (
                    <div className="progress-item" key={topic}>
                      <div className="progress-item-header">
                        <span className="progress-item-label">{topic.replace(/_/g, ' ')}</span>
                        <span className="progress-item-value">{score}%</span>
                      </div>
                      <div className="progress-bar-track">
                        <div className={`progress-bar-fill ${getBarClass(score)}`} style={{ width: `${score}%` }}></div>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {progress?.strengths?.length > 0 && (
                <div className="progress-section" style={{ borderLeft: '3px solid var(--success)' }}>
                  <h3 className="progress-title">💪 Points forts</h3>
                  {progress.strengths.map((s, i) => <div key={i} className="rec-item" style={{ borderLeftColor: 'var(--success)' }}>✅ {s.replace(/_/g, ' ')}</div>)}
                </div>
              )}

              {progress?.weaknesses?.length > 0 && (
                <div className="progress-section" style={{ borderLeft: '3px solid var(--warning)' }}>
                  <h3 className="progress-title">📌 Points à améliorer</h3>
                  {progress.weaknesses.map((w, i) => <div key={i} className="rec-item" style={{ borderLeftColor: 'var(--warning)' }}>⚠️ {w.replace(/_/g, ' ')}</div>)}
                </div>
              )}

              {progress?.recommendations?.length > 0 && (
                <div className="recommendations">
                  <h3 className="progress-title">💡 Recommandations</h3>
                  {progress.recommendations.map((r, i) => <div key={i} className="rec-item">{r}</div>)}
                </div>
              )}
            </>
          )}
        </div>
      </main>
    </div>
  );
}

