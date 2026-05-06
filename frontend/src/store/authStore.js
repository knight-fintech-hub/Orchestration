import { create } from 'zustand';
import axios from 'axios';

export const useAuthStore = create((set) => ({
  user: null,
  token: localStorage.getItem('auth_token') || null,
  isLoading: false,
  error: null,

  login: async (email, password) => {
    set({ isLoading: true, error: null });
    try {
      const response = await axios.post('http://192.168.0.155:1224/auth/login', {
        email,
        password
      });

      const { token, user } = response.data;
      localStorage.setItem('auth_token', token);

      set({
        user,
        token,
        isLoading: false,
      });
      return { success: true };
    } catch (error) {
      set({ error: error.message, isLoading: false });
      return { success: false, error: error.message };
    }
  },

  logout: () => {
    localStorage.removeItem('auth_token');
    set({ user: null, token: null });
  },

  signup: async (email, password, confirmPassword) => {
    set({ isLoading: true, error: null });
    try {
      if (password !== confirmPassword) {
        throw new Error('Passwords do not match');
      }
      if (password.length < 6) {
        throw new Error('Password must be at least 6 characters');
      }

      // Call backend API to create user in DB
      const response = await axios.post('http://192.168.0.155:1224/auth/signup', {
        username: email.split('@')[0],
        email,
        password
      });

      const { token, user: newUser } = response.data;
      localStorage.setItem('auth_token', token);

      set({
        user: newUser,
        token,
        isLoading: false,
      });

      return { success: true };
    } catch (error) {
      set({ error: error.message, isLoading: false });
      return { success: false, error: error.message };
    }
  },
}));
