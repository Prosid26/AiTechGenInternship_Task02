/**
 * Hook for admin login with legacy admin key.
 */
import { useState, useCallback } from 'react';
import { api } from '../services/api';
import { useAuthStore } from '../services/auth';

export const useAdminLogin = () => {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { fetchMe } = useAuthStore();

  const adminLogin = useCallback(async (adminKey: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await api.adminLogin(adminKey);
      // The api.adminLogin sets the token via the interceptor
      // Fetch user info
      await fetchMe();
      return response;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Invalid admin key';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [fetchMe]);

  const clearError = useCallback(() => {
    setError(null);
  }, []);

  return {
    isLoading,
    error,
    adminLogin,
    clearError,
  };
};