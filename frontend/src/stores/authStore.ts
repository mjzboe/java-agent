import { create } from 'zustand';
import { login as apiLogin, register as apiRegister } from '../api/auth';

interface AuthState {
  token: string | null;
  userId: string | null;
  username: string | null;
  isAuthenticated: boolean;
  login: (username: string, password: string) => Promise<void>;
  register: (username: string, password: string) => Promise<void>;
  logout: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  token: localStorage.getItem('token'),
  userId: localStorage.getItem('userId'),
  username: localStorage.getItem('username'),
  isAuthenticated: !!localStorage.getItem('token'),

  login: async (username, password) => {
    const { data } = await apiLogin(username, password);
    localStorage.setItem('token', data.access_token);
    localStorage.setItem('userId', data.user_id);
    localStorage.setItem('username', data.username);
    set({ token: data.access_token, userId: data.user_id, username: data.username, isAuthenticated: true });
  },

  register: async (username, password) => {
    const { data } = await apiRegister(username, password);
    localStorage.setItem('token', data.access_token);
    localStorage.setItem('userId', data.user_id);
    localStorage.setItem('username', data.username);
    set({ token: data.access_token, userId: data.user_id, username: data.username, isAuthenticated: true });
  },

  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('userId');
    localStorage.removeItem('username');
    set({ token: null, userId: null, username: null, isAuthenticated: false });
  },
}));
