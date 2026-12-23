/**
 * Hook for workspace management.
 */
import { useState, useCallback } from 'react';
import { api } from '../services/api';
import type { Workspace, WorkspaceCreate, WorkspaceUpdate, WorkspaceDetail } from '../types';

export const useWorkspaces = () => {
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [currentWorkspace, setCurrentWorkspace] = useState<WorkspaceDetail | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchWorkspaces = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.listWorkspaces();
      setWorkspaces(data);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch workspaces';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const createWorkspace = useCallback(async (data: WorkspaceCreate) => {
    setIsLoading(true);
    setError(null);
    try {
      const workspace = await api.createWorkspace(data);
      setWorkspaces((prev) => [workspace, ...prev]);
      return workspace;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to create workspace';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const fetchWorkspace = useCallback(async (id: number) => {
    setIsLoading(true);
    setError(null);
    try {
      const workspace = await api.getWorkspace(id);
      setCurrentWorkspace(workspace);
      return workspace;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch workspace';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const updateWorkspace = useCallback(async (id: number, data: WorkspaceUpdate) => {
    setIsLoading(true);
    setError(null);
    try {
      const workspace = await api.updateWorkspace(id, data);
      setWorkspaces((prev) => prev.map((w) => (w.id === id ? workspace : w)));
      if (currentWorkspace?.id === id) {
        setCurrentWorkspace({ ...currentWorkspace, ...workspace });
      }
      return workspace;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to update workspace';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [currentWorkspace]);

  const deleteWorkspace = useCallback(async (id: number) => {
    setIsLoading(true);
    setError(null);
    try {
      await api.deleteWorkspace(id);
      setWorkspaces((prev) => prev.filter((w) => w.id !== id));
      if (currentWorkspace?.id === id) {
        setCurrentWorkspace(null);
      }
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to delete workspace';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [currentWorkspace]);

  return {
    workspaces,
    currentWorkspace,
    isLoading,
    error,
    fetchWorkspaces,
    createWorkspace,
    fetchWorkspace,
    updateWorkspace,
    deleteWorkspace,
    setCurrentWorkspace,
  };
};