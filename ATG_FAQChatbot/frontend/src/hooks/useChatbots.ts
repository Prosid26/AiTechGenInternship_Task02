/**
 * Hook for chatbot management (organization-level).
 */
import { useState, useCallback } from 'react';
import { api } from '../services/api';
import type { Workspace, WorkspaceCreate, WorkspaceUpdate, WidgetKey, WidgetKeyCreate } from '../types';

export const useChatbots = (orgId: number | null) => {
  const [chatbots, setChatbots] = useState<Workspace[]>([]);
  const [currentChatbot, setCurrentChatbot] = useState<Workspace | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchChatbots = useCallback(async () => {
    if (!orgId) return;
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.listChatbots(orgId);
      setChatbots(data);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch chatbots';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, [orgId]);

  const createChatbot = useCallback(async (data: WorkspaceCreate) => {
    if (!orgId) throw new Error('No organization selected');
    setIsLoading(true);
    setError(null);
    try {
      const chatbot = await api.createChatbot(orgId, data);
      setChatbots(prev => [chatbot, ...prev]);
      return chatbot;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to create chatbot';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [orgId]);

  const fetchChatbot = useCallback(async (chatbotId: number) => {
    setIsLoading(true);
    setError(null);
    try {
      const chatbot = await api.getChatbot(chatbotId);
      setCurrentChatbot(chatbot);
      return chatbot;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch chatbot';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const updateChatbot = useCallback(async (chatbotId: number, data: WorkspaceUpdate) => {
    setIsLoading(true);
    setError(null);
    try {
      const chatbot = await api.updateChatbot(chatbotId, data);
      setChatbots(prev => prev.map(c => c.id === chatbotId ? chatbot : c));
      if (currentChatbot?.id === chatbotId) {
        setCurrentChatbot(chatbot);
      }
      return chatbot;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to update chatbot';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [currentChatbot]);

  const deleteChatbot = useCallback(async (chatbotId: number) => {
    setIsLoading(true);
    setError(null);
    try {
      await api.deleteChatbot(chatbotId);
      setChatbots(prev => prev.filter(c => c.id !== chatbotId));
      if (currentChatbot?.id === chatbotId) {
        setCurrentChatbot(null);
      }
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to delete chatbot';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [currentChatbot]);

  // Widget keys for a chatbot
  const [widgetKeys, setWidgetKeys] = useState<WidgetKey[]>([]);

  const fetchWidgetKeys = useCallback(async (chatbotId: number) => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.listWidgetKeysForChatbot(chatbotId);
      setWidgetKeys(data);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch widget keys';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const createWidgetKey = useCallback(async (chatbotId: number, name: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const key = await api.createWidgetKeyForChatbot(chatbotId, name);
      setWidgetKeys(prev => [key, ...prev]);
      return key;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to create widget key';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const deleteWidgetKey = useCallback(async (chatbotId: number, keyId: number) => {
    setIsLoading(true);
    setError(null);
    try {
      await api.deleteWidgetKeyForChatbot(chatbotId, keyId);
      setWidgetKeys(prev => prev.filter(k => k.id !== keyId));
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to delete widget key';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, []);

  return {
    chatbots,
    currentChatbot,
    widgetKeys,
    isLoading,
    error,
    fetchChatbots,
    createChatbot,
    fetchChatbot,
    updateChatbot,
    deleteChatbot,
    fetchWidgetKeys,
    createWidgetKey,
    deleteWidgetKey,
    setCurrentChatbot,
  };
};