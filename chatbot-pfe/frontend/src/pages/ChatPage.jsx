import { useState, useRef, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuthStore, useChatStore } from '../store';
import ReactMarkdown from 'react-markdown';

export default function ChatPage() {
  const [input, setInput] = useState('');
  const chatEndRef = useRef(null);
  const navigate = useNavigate();

  const { user, logout } = useAuthStore();
  const { messages, sessions, currentSessionId, isLoading, sendMessage, loadSessions, loadMessages, newSession } = useChatStore();

  useEffect(() => { loadSessions(); }, []);
  useEffect(() => { chatEndRef.current?.scrollIntoView({ behavior: 'smooth' }); }, [messages]);

  const handleSend = async (msg, type = 'chat') => {
    const text = msg || input.trim();
    if (!text) return;
    setInput('');
    try { await sendMessage(text, type); loadSessions(); } catch (err) { console.error(err); }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSend(); }
  };

  return (
    <div className="app-layout">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="sidebar-header">
          <div className="sidebar-logo">🤖</div>
          <div>
            <div className="sidebar-title">NovaLearn</div>
            <div className="sidebar-subtitle">Plateforme E-learning</div>
          </div>
        </div>

        <button className="new-chat-btn" onClick={newSession}>✨ Nouvelle conversation</button>

        <div className="sessions-list">
          {sessions.map((s) => (
            <div key={s.id} className={`session-item ${currentSessionId === s.id ? 'active' : ''}`} onClick={() => loadMessages(s.id)}>
              💬 {s.title || 'Conversation'}
            </div>
          ))}
        </div>

        <nav className="sidebar-nav">
          <Link to="/dashboard" className="nav-item">📊 Tableau de bord</Link>
          <Link to="/quiz" className="nav-item">📝 Quiz</Link>
          <button className="nav-item" onClick={() => { logout(); navigate('/login'); }}>🚪 Déconnexion</button>
        </nav>
      </aside>

      {/* Main */}
      <main className="main-content">
        <header className="main-header">
          <h2>💬 Chat Pédagogique</h2>
          <div className="user-badge">
            <div className="user-avatar">{user?.username?.[0]?.toUpperCase() || '?'}</div>
            <span style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>{user?.username}</span>
          </div>
        </header>

        <div className="chat-area">
          {messages.length === 0 ? (
            <div className="chat-welcome">
              <div className="welcome-icon">🎓</div>
              <h2 className="welcome-title">Bienvenue, {user?.full_name || user?.username} !</h2>
              <p className="welcome-subtitle">Je suis votre assistant pédagogique en informatique. Posez-moi vos questions !</p>
              <div className="quick-actions">
                <div className="quick-action" onClick={() => handleSend('Explique-moi les boucles en algorithmique', 'chat')}>
                  <div className="quick-action-icon">📖</div>
                  <div className="quick-action-title">Algorithmique</div>
                  <div className="quick-action-desc">Boucles, tri, recherche</div>
                </div>
                <div className="quick-action" onClick={() => handleSend('Génère un quiz sur SQL', 'quiz')}>
                  <div className="quick-action-icon">📝</div>
                  <div className="quick-action-title">Quiz SQL</div>
                  <div className="quick-action-desc">Testez vos connaissances</div>
                </div>
                <div className="quick-action" onClick={() => handleSend('Donne-moi un exercice sur les listes chaînées', 'exercise')}>
                  <div className="quick-action-icon">💻</div>
                  <div className="quick-action-title">Exercice</div>
                  <div className="quick-action-desc">Structures de données</div>
                </div>
                <div className="quick-action" onClick={() => handleSend("Qu'est-ce que l'héritage en Java ?", 'chat')}>
                  <div className="quick-action-icon">☕</div>
                  <div className="quick-action-title">Java</div>
                  <div className="quick-action-desc">POO et concepts</div>
                </div>
              </div>
            </div>
          ) : (
            messages.map((msg, i) => (
              <div key={i} className={`message ${msg.role}`}>
                <div className="message-avatar">{msg.role === 'user' ? '👤' : '🤖'}</div>
                <div className="message-bubble">
                  <ReactMarkdown>{msg.content}</ReactMarkdown>
                </div>
              </div>
            ))
          )}
          {isLoading && (
            <div className="message assistant">
              <div className="message-avatar">🤖</div>
              <div className="message-bubble">
                <div className="typing-indicator">
                  <div className="typing-dot"></div>
                  <div className="typing-dot"></div>
                  <div className="typing-dot"></div>
                </div>
              </div>
            </div>
          )}
          <div ref={chatEndRef} />
        </div>

        <div className="chat-input-area">
          <div className="chat-input-wrapper">
            <textarea
              className="chat-input"
              placeholder="Posez votre question en informatique..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              rows={1}
            />
            <button className="send-btn" onClick={() => handleSend()} disabled={!input.trim() || isLoading}>
              ➤
            </button>
          </div>
          <div className="input-actions">
            <button className="input-action-btn" onClick={() => handleSend(input || 'Quiz', 'quiz')}>📝 Quiz</button>
            <button className="input-action-btn" onClick={() => handleSend(input || 'Exercice', 'exercise')}>💻 Exercice</button>
          </div>
        </div>
      </main>
    </div>
  );
}

