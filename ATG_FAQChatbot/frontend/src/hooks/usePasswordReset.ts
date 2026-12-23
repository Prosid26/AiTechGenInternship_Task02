/**
 * Hook for password reset flow.
 */
import { useState, useCallback } from 'react';
import { api } from '../services/api';

export const usePasswordReset = () => {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const [resetToken, setResetToken] = useState<string | null>(null);

  const requestReset = useCallback(async (email: string) => {
    setIsLoading(true);
    setError(null);
    setSuccess(false);
    try {
      const response = await api.requestPasswordReset(email);
      if (response.reset_token) {
        setResetToken(response.reset_token);
      }
      setSuccess(true);
      return response;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to request password reset';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const confirmReset = useCallback(async (token: string, newPassword: string) => {
    setIsLoading(true);
    setError(null);
    setSuccess(false);
    try {
      const response = await api.confirmPasswordReset(token, newPassword);
      setSuccess(true);
      setResetToken(null);
      return response;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to reset password';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const verifyToken = useCallback(async (token: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await api.verifyResetToken(token);
      return response;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Invalid or expired token';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const clearState = useCallback(() => {
    setError(null);
    setSuccess(false);
    setResetToken(null);
  }, []);

  return {
    isLoading,
    error,
    success,
    resetToken,
    requestReset,
    confirmReset,
    verifyToken,
    clearState,
  };
};