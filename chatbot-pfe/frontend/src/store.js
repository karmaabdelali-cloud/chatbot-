import { create } from 'zustand';
import { authAPI, chatAPI, progressAPI } from './api';

// ===== AUTH STORE =====
export const useAuthStore = create((set, get) => ({
  user: JSON.parse(localStorage.getItem('user') || 'null'),
  token: localStorage.getItem('token') || null,
  profile: null,
  isLoading: false,
  error: null,

  login: async (username, password) => {
    set({ isLoading: true, error: null });
    try {
      const { data } = await authAPI.login({ username, password });
      localStorage.setItem('token', data.access_token);
      localStorage.setItem('user', JSON.stringify(data.user));
      set({ user: data.user, token: data.access_token, isLoading: false });
      return data;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Erreur de connexion', isLoading: false });
      throw err;
    }
  },

  register: async (userData) => {
    set({ isLoading: true, error: null });
    try {
      const { data } = await authAPI.register(userData);
      localStorage.setItem('token', data.access_token);
      localStorage.setItem('user', JSON.stringify(data.user));
      set({ user: data.user, token: data.access_token, isLoading: false });
      return data;
    } catch (err) {
      set({ error: err.response?.data?.detail || "Erreur d'inscription", isLoading: false });
      throw err;
    }
  },

  fetchProfile: async () => {
    try {
      const { data } = await authAPI.getProfile();
      set({ profile: data });
    } catch (err) { console.error(err); }
  },

  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    set({ user: null, token: null, profile: null });
  },

  isAuthenticated: () => !!get().token,
}));

// ===== CHAT STORE =====
export const useChatStore = create((set, get) => ({
  sessions: [],
  currentSessionId: null,
  messages: [],
  isLoading: false,

  sendMessage: async (message, requestType = 'chat') => {
    const userMsg = { role: 'user', content: message, message_type: requestType, created_at: new Date().toISOString() };
    set((s) => ({ messages: [...s.messages, userMsg], isLoading: true }));

    try {
      const { data } = await chatAPI.sendMessage({
        message,
        session_id: get().currentSessionId,
        request_type: requestType,
      });

      const assistantMsg = { role: 'assistant', content: data.message, message_type: data.message_type, created_at: new Date().toISOString() };
      set((s) => ({
        messages: [...s.messages, assistantMsg],
        currentSessionId: data.session_id,
        isLoading: false,
      }));
      return data;
    } catch (err) {
      set({ isLoading: false });
      throw err;
    }
  },

  loadSessions: async () => {
    try {
      const { data } = await chatAPI.getSessions();
      set({ sessions: data });
    } catch (err) { console.error(err); }
  },

  loadMessages: async (sessionId) => {
    try {
      const { data } = await chatAPI.getMessages(sessionId);
      set({ messages: data, currentSessionId: sessionId });
    } catch (err) { console.error(err); }
  },

  newSession: () => set({ currentSessionId: null, messages: [] }),
}));

// ===== PROGRESS STORE =====
export const useProgressStore = create((set) => ({
  progress: null,
  isLoading: false,

  fetchProgress: async () => {
    set({ isLoading: true });
    try {
      const { data } = await progressAPI.getSummary();
      set({ progress: data, isLoading: false });
    } catch (err) {
      set({ isLoading: false });
    }
  },
}));
