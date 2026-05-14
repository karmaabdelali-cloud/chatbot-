import { Link } from 'react-router-dom';
import { useAuthStore } from '../store';

const COURSES = [
  { id: 1, title: "Fondamentaux de l'Algorithmique", modules: 5, duration: "10h", level: "Débutant", icon: "🧮", progress: 100 },
  { id: 2, title: "Programmation Orientée Objet en Java", modules: 8, duration: "15h", level: "Intermédiaire", icon: "☕", progress: 45 },
  { id: 3, title: "Bases de Données Relationnelles (SQL)", modules: 6, duration: "12h", level: "Intermédiaire", icon: "🗄️", progress: 0 },
  { id: 4, title: "Structures de Données Avancées", modules: 7, duration: "14h", level: "Avancé", icon: "🌳", progress: 0 },
];

export default function CoursesPage() {
  const { user, logout } = useAuthStore();

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="sidebar-header">
          <div className="sidebar-logo">🌟</div>
          <div><div className="sidebar-title">NovaLearn</div><div className="sidebar-subtitle">Plateforme E-learning</div></div>
        </div>
        <nav className="sidebar-nav" style={{ flex: 1, borderTop: 'none' }}>
          <Link to="/" className="nav-item">💬 Assistant IA</Link>
          <Link to="/courses" className="nav-item active">📚 Mes Cours</Link>
          <Link to="/dashboard" className="nav-item">📊 Progression</Link>
          <Link to="/quiz" className="nav-item">📝 Quiz & Exos</Link>
          <button className="nav-item" onClick={logout}>🚪 Déconnexion</button>
        </nav>
      </aside>

      <main className="main-content">
        <header className="main-header">
          <h2>📚 Bibliothèque de Cours</h2>
          <div className="user-badge">
            <div className="user-avatar">{user?.username?.[0]?.toUpperCase()}</div>
          </div>
        </header>

        <div className="dashboard" style={{ padding: '32px', maxWidth: '1200px', margin: '0 auto', width: '100%' }}>
          <div className="quiz-header" style={{ textAlign: 'left', marginBottom: '32px' }}>
            <h1 style={{ fontSize: '28px', color: 'var(--text-bright)', marginBottom: '8px' }}>Reprenez votre apprentissage</h1>
            <p style={{ color: 'var(--text-muted)' }}>Explorez vos modules et interagissez avec l'IA pour chaque concept.</p>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '24px' }}>
            {COURSES.map(course => (
              <div key={course.id} className="stat-card" style={{ padding: '20px', display: 'flex', flexDirection: 'column' }}>
                <div style={{ display: 'flex', gap: '16px', marginBottom: '16px' }}>
                  <div className="stat-icon" style={{ margin: 0 }}>{course.icon}</div>
                  <div>
                    <h3 style={{ fontSize: '16px', color: 'var(--text-bright)', fontWeight: 600 }}>{course.title}</h3>
                    <span style={{ fontSize: '12px', color: 'var(--primary-light)', background: 'var(--bg-tertiary)', padding: '2px 8px', borderRadius: '12px' }}>{course.level}</span>
                  </div>
                </div>
                
                <div style={{ fontSize: '13px', color: 'var(--text-secondary)', display: 'flex', justifyContent: 'space-between', marginBottom: '16px' }}>
                  <span>{course.modules} Modules</span>
                  <span>⏱️ {course.duration}</span>
                </div>

                <div style={{ marginTop: 'auto' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '6px' }}>
                    <span style={{ color: 'var(--text-muted)' }}>Progression</span>
                    <span style={{ color: 'var(--text-bright)', fontWeight: 600 }}>{course.progress}%</span>
                  </div>
                  <div className="progress-bar-track">
                    <div className={`progress-bar-fill ${course.progress === 100 ? 'high' : 'mid'}`} style={{ width: `${course.progress}%` }}></div>
                  </div>
                </div>

                <button className="form-btn" style={{ marginTop: '20px', padding: '10px', fontSize: '13px' }}>
                  {course.progress === 0 ? 'Commencer' : course.progress === 100 ? 'Réviser' : 'Continuer'}
                </button>
              </div>
            ))}
          </div>
        </div>
      </main>
    </div>
  );
}
