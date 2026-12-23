/**
 * Hook for chat functionality.
 */
import { useState, useCallback, useRef } from 'react';
import { api } from '../services/api';
import type { ChatSession, ChatMessage, ChatRequest, ChatResponse, Citation } from '../types';

export const useChat = (workspaceId: number | null) => {
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [currentSession, setCurrentSession] = useState<ChatSession | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  const fetchHistory = useCallback(async () => {
    if (!workspaceId) return;
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.getChatHistory(workspaceId);
      setSessions(data);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch chat history';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, [workspaceId]);

  const fetchSession = useCallback(async (sessionId: number) => {
    if (!workspaceId) return;
    setIsLoading(true);
    setError(null);
    try {
      const session = await api.getChatSession(workspaceId, sessionId);
      setCurrentSession(session);
      setMessages(session.messages || []);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch chat session';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, [workspaceId]);

  const sendMessage = useCallback(async (message: string, sessionId?: number) => {
    if (!workspaceId) throw new Error('No workspace selected');
    if (!message.trim()) return;

    setIsSending(true);
    setError(null);

    // Optimistically add user message
    const tempUserMessage: ChatMessage = {
      id: Date.now(),
      role: 'user',
      content: message,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUserMessage]);

    try {
      const response = await api.sendChatMessage(workspaceId, { message, session_id: sessionId });

      // Replace temp message with actual response
      setMessages((prev) =>
        prev.map((m) => (m.id === tempUserMessage.id ? response.message : m))
      );

      // Add assistant message
      setMessages((prev) => [...prev, response.message]);

      // Update session
      if (!sessionId) {
        const newSession: ChatSession = {
          id: response.session_id,
          title: message.slice(0, 50),
          user_id: null,
          workspace_id: workspaceId,
          widget_key_id: null,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
          message_count: 2,
        };
        setSessions((prev) => [newSession, ...prev]);
        setCurrentSession(newSession);
      } else if (currentSession?.id === sessionId) {
        setCurrentSession((prev) => prev ? { ...prev, message_count: (prev.message_count || 0) + 2 } : null);
      }

      return response;
    } catch (err: unknown) {
      // Remove temp message on error
      setMessages((prev) => prev.filter((m) => m.id !== tempUserMessage.id));

      const message = err instanceof Error ? err.message : 'Failed to send message';
      setError(message);
      throw err;
    } finally {
      setIsSending(false);
    }
  }, [workspaceId, currentSession]);

  const deleteSession = useCallback(async (sessionId: number) => {
    if (!workspaceId) throw new Error('No workspace selected');
    setIsLoading(true);
    setError(null);
    try {
      await api.deleteChatSession(workspaceId, sessionId);
      setSessions((prev) => prev.filter((s) => s.id !== sessionId));
      if (currentSession?.id === sessionId) {
        setCurrentSession(null);
        setMessages([]);
      }
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to delete session';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [workspaceId, currentSession]);

  const clearCurrentSession = useCallback(() => {
    setCurrentSession(null);
    setMessages([]);
  }, []);

  return {
    sessions,
    currentSession,
    messages,
    isLoading,
    isSending,
    error,
    fetchHistory,
    fetchSession,
    sendMessage,
    deleteSession,
    clearCurrentSession,
    setCurrentSession,
  };
};