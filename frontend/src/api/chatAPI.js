import axios from 'axios';

const API_BASE = 'http://192.168.0.155:1224';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const chatAPI = {
  // Chat endpoints
  chat: (message, chatId, options = {}) =>
    api.post('/ttt/chat', {
      message,
      chat_id: chatId,
      max_new_tokens: options.maxTokens || 512,
      temperature: options.temperature || 0.7,
      top_p: options.topP || 0.9,
    }),

  chatStream: (message, chatId, options = {}) =>
    api.post(
      '/ttt/chat/stream',
      {
        message,
        chat_id: chatId,
        max_new_tokens: options.maxTokens || 512,
        temperature: options.temperature || 0.7,
        top_p: options.topP || 0.9,
      },
      { responseType: 'stream' }
    ),

  // Session endpoints
  getSessions: () => api.get('/ttt/sessions'),
  getSession: (chatId) => api.get(`/ttt/sessions/${chatId}`),
  deleteSession: (chatId) => api.delete(`/ttt/sessions/${chatId}`),

  // Text extraction
  extractText: (text, chatId) =>
    api.post('/extract/text', {
      text,
      chat_id: chatId,
    }),

  // Health check
  health: () => api.get('/health'),
};

export default api;
