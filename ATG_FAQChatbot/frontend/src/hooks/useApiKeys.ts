/**
 * Hook for API key management (organization-level).
 */
import { useState, useCallback } from 'react';
import { api } from '../services/api';
import type { APIKey, APIKeyCreate, APIKeyCreateResponse, APIKeyScope } from '../types';

export const useApiKeys = (orgId: number | null) => {
  const [keys, setKeys] = useState<APIKey[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastCreatedKey, setLastCreatedKey] = useState<string | null>(null);

  const fetchKeys = useCallback(async (activeOnly = true) => {
    if (!orgId) return;
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.listApiKeys(orgId, activeOnly);
      setKeys(data);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch API keys';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, [orgId]);

  const createKey = useCallback(async (data: APIKeyCreate) => {
    if (!orgId) throw new Error('No organization selected');
    setIsLoading(true);
    setError(null);
    try {
      const result = await api.createApiKey(orgId, data);
      setKeys(prev => [result.key_info, ...prev]);
      setLastCreatedKey(result.api_key);
      return result;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to create API key';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [orgId]);

  const revokeKey = useCallback(async (keyId: number) => {
    if (!orgId) throw new Error('No organization selected');
    setIsLoading(true);
    setError(null);
    try {
      const result = await api.revokeApiKey(orgId, keyId);
      setKeys(prev => prev.map(k => k.id === keyId ? result : k));
      return result;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to revoke API key';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [orgId]);

  const deleteKey = useCallback(async (keyId: number) => {
    if (!orgId) throw new Error('No organization selected');
    setIsLoading(true);
    setError(null);
    try {
      await api.deleteApiKey(orgId, keyId);
      setKeys(prev => prev.filter(k => k.id !== keyId));
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to delete API key';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [orgId]);

  const updateKey = useCallback(async (keyId: number, data: Partial<APIKeyCreate>) => {
    if (!orgId) throw new Error('No organization selected');
    setIsLoading(true);
    setError(null);
    try {
      const result = await api.updateApiKey(orgId, keyId, data);
      setKeys(prev => prev.map(k => k.id === keyId ? result : k));
      return result;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to update API key';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [orgId]);

  const clearLastCreatedKey = useCallback(() => {
    setLastCreatedKey(null);
  }, []);

  // Scope options for UI
  const scopeOptions: { value: APIKeyScope; label: string; description: string }[] = [
    { value: 'read', label: 'Read', description: 'Read access to resources' },
    { value: 'write', label: 'Write', description: 'Create and update resources' },
    { value: 'admin', label: 'Admin', description: 'Full administrative access' },
    { value: 'ingestion', label: 'Ingestion', description: 'Manage content ingestion' },
    { value: 'chat', label: 'Chat', description: 'Access chat functionality' },
    { value: 'analytics', label: 'Analytics', description: 'View analytics and reports' },
  ];

  return {
    keys,
    isLoading,
    error,
    lastCreatedKey,
    fetchKeys,
    createKey,
    revokeKey,
    deleteKey,
    updateKey,
    clearLastCreatedKey,
    scopeOptions,
  };
};