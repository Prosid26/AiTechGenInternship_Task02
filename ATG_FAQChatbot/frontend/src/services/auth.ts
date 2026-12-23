/**
 * Authentication service for managing user auth state.
 */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { api } from './api';
import type { User, LoginRequest, RegisterRequest, Token } from '../types';

interface AuthState {
  user: User | null;
  token: string | null;
  isLoading: boolean;
  error: string | null;

  // Actions
  login: (credentials: LoginRequest) => Promise<void>;
  register: (data: RegisterRequest) => Promise<void>;
  logout: () => void;
  fetchMe: () => Promise<void>;
  setUser: (user: User) => void;
  clearError: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      token: null,
      isLoading: false,
      error: null,

      login: async (credentials: LoginRequest) => {
        set({ isLoading: true, error: null });
        try {
          const response = await api.login(credentials);
          const { access_token } = response as Token;

          api.setToken(access_token);
          set({ token: access_token });

          // Fetch user info
          await get().fetchMe();
        } catch (error: unknown) {
          const message = error instanceof Error ? error.message : 'Login failed';
          set({ error: message, isLoading: false });
          throw error;
        }
      },

      register: async (data: RegisterRequest) => {
        set({ isLoading: true, error: null });
        try {
          const response = await api.register(data);
          const { access_token } = response as Token;

          api.setToken(access_token);
          set({ token: access_token });

          await get().fetchMe();
        } catch (error: unknown) {
          const message = error instanceof Error ? error.message : 'Registration failed';
          set({ error: message, isLoading: false });
          throw error;
        }
      },

      logout: () => {
        api.clearToken();
        set({ user: null, token: null });
      },

      fetchMe: async () => {
        try {
          const user = await api.getMe();
          set({ user, isLoading: false });
        } catch {
          // Token might be invalid
          api.clearToken();
          set({ user: null, token: null, isLoading: false });
        }
      },

      setUser: (user: User) => set({ user }),

      clearError: () => set({ error: null }),
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({ token: state.token }),
      onRehydrateStorage: () => (state) => {
        if (state?.token) {
          api.setToken(state.token);
          state.fetchMe();
        }
      },
    }
  )
);

// Initialize auth on app load
if (typeof window !== 'undefined') {
  const token = localStorage.getItem('auth_token');
  if (token) {
    api.setToken(token);
    useAuthStore.getState().fetchMe();
  }
}