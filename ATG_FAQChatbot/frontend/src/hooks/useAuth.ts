/**
 * Hook for authentication state and actions.
 */
import { useAuthStore } from '../services/auth';

export const useAuth = () => {
  const { user, token, isLoading, error, login, register, logout, fetchMe, clearError } = useAuthStore();

  return {
    user,
    token,
    isLoading,
    error,
    isAuthenticated: !!token,
    login,
    register,
    logout,
    fetchMe,
    clearError,
  };
};

export const useUser = () => {
  const user = useAuthStore((state) => state.user);
  return user;
};

export const useIsAuthenticated = () => {
  const token = useAuthStore((state) => state.token);
  return !!token;
};