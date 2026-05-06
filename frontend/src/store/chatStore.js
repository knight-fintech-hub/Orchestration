import { create } from 'zustand';
import axios from 'axios';
import { useAuthStore } from './authStore';

const API_BASE = 'http://192.168.0.155:1224';

const getUsername = () => useAuthStore.getState().user?.username || useAuthStore.getState().user?.email || 'anonymous';
const getUserId = () => useAuthStore.getState().user?.id || null;

export const useChatStore = create((set, get) => ({
  sessions: [],
  currentChatId: null,
  messages: [],
  isLoading: false,
  isStreaming: false,
  error: null,

  // Fetch sessions for current user only
  fetchSessions: async () => {
    try {
      const username = getUsername();
      const response = await axios.get(`${API_BASE}/ttt/sessions`, {
        params: { username },
      });
      set({ sessions: response.data || [] });
      return response.data;
    } catch (error) {
      set({ error: error.message });
      return [];
    }
  },

  // Load session history
  loadSession: async (chatId) => {
    set({ isLoading: true, currentChatId: chatId });
    try {
      const response = await axios.get(`${API_BASE}/ttt/sessions/${chatId}`);
      set({
        messages: Array.isArray(response.data) ? response.data : (response.data.messages || []),
        isLoading: false,
      });
    } catch (error) {
      set({ error: error.message, isLoading: false });
    }
  },

  // Start new chat session
  startNewChat: () => {
    set({ currentChatId: null, messages: [] });
  },

  // Send message (non-streaming)
  sendMessage: async (message) => {
    const state = get();
    const newMessage = {
      role: 'user',
      content: message,
      timestamp: new Date().toISOString(),
    };

    set({
      messages: [...state.messages, newMessage],
      isLoading: true,
      error: null,
    });

    try {
      const response = await axios.post(`${API_BASE}/ttt/chat`, {
        message,
        chat_id: state.currentChatId,
        username: getUsername(),
        user_id: getUserId(),
        max_new_tokens: 512,
        temperature: 0.7,
        top_p: 0.9,
      });

      const assistantMessage = {
        role: 'assistant',
        content: response.data.response || response.data.message || '',
        timestamp: new Date().toISOString(),
        chatId: response.data.chat_id,
      };

      set((prevState) => ({
        messages: [...prevState.messages, assistantMessage],
        currentChatId: response.data.chat_id,
        isLoading: false,
      }));
    } catch (error) {
      set({ error: error.message, isLoading: false });
      throw error;
    }
  },

  // Send message with streaming
  sendMessageStream: async (message) => {
    const state = get();
    const newMessage = {
      role: 'user',
      content: message,
      timestamp: new Date().toISOString(),
    };

    set({
      messages: [...state.messages, newMessage],
      isStreaming: true,
      error: null,
    });

    try {
      const response = await fetch(`${API_BASE}/ttt/chat/stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message,
          chat_id: state.currentChatId,
          username: getUsername(),
          user_id: getUserId(),
          max_new_tokens: 512,
          temperature: 0.7,
          top_p: 0.9,
        }),
      });

      if (!response.ok) throw new Error(`HTTP ${response.status}`);

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let assistantContent = '';
      let buffer = '';

      // Add empty assistant message placeholder
      set((prev) => ({
        messages: [
          ...prev.messages,
          { role: 'assistant', content: '', timestamp: new Date().toISOString() },
        ],
      }));

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop(); // keep incomplete line in buffer

        for (const line of lines) {
          if (!line.startsWith('data: ')) continue;
          const data = line.slice(6);
          if (data === '[DONE]') break;
          if (data.startsWith('[ERROR]')) throw new Error(data);
          assistantContent += data;

          set((prev) => {
            const msgs = [...prev.messages];
            msgs[msgs.length - 1] = {
              ...msgs[msgs.length - 1],
              content: assistantContent,
            };
            return { messages: msgs };
          });
        }
      }

      // Persist chat_id from response headers if available
      const chatId = response.headers.get('X-Chat-ID') || state.currentChatId;
      set({ isStreaming: false, currentChatId: chatId });

    } catch (error) {
      set({ error: error.message, isStreaming: false });
      throw error;
    }
  },

  // Delete session
  deleteSession: async (chatId) => {
    try {
      await axios.delete(`${API_BASE}/ttt/sessions/${chatId}`);
      set((prevState) => ({
        sessions: prevState.sessions.filter((s) => s.chat_id !== chatId),
        currentChatId: null,
        messages: [],
      }));
    } catch (error) {
      set({ error: error.message });
    }
  },

  // Clear messages
  clearMessages: () => {
    set({ messages: [], currentChatId: null });
  },
}));
