/**
 * Hook for handoff ticket management.
 */
import { useState, useCallback } from 'react';
import { api } from '../services/api';
import type { HandoffTicket, HandoffCreate, HandoffUpdate, HandoffStatus, HandoffPriority } from '../types';

export const useHandoffs = (chatbotId: number | null) => {
  const [tickets, setTickets] = useState<HandoffTicket[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchTickets = useCallback(async (params?: {
    status?: HandoffStatus;
    priority?: HandoffPriority;
    assigned_to?: number;
    skip?: number;
    limit?: number;
  }) => {
    if (!chatbotId) return;
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.listHandoffs(chatbotId, params);
      setTickets(data);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch handoff tickets';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId]);

  const createTicket = useCallback(async (data: HandoffCreate) => {
    if (!chatbotId) throw new Error('No chatbot selected');
    setIsLoading(true);
    setError(null);
    try {
      const ticket = await api.createHandoff(chatbotId, data);
      setTickets(prev => [ticket, ...prev]);
      return ticket;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to create handoff ticket';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId]);

  const updateTicket = useCallback(async (ticketId: number, data: HandoffUpdate) => {
    if (!chatbotId) throw new Error('No chatbot selected');
    setIsLoading(true);
    setError(null);
    try {
      const ticket = await api.updateHandoff(ticketId, chatbotId, data);
      setTickets(prev => prev.map(t => t.id === ticketId ? ticket : t));
      return ticket;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to update handoff ticket';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId]);

  const assignTicket = useCallback(async (ticketId: number, userId: number) => {
    if (!chatbotId) throw new Error('No chatbot selected');
    setIsLoading(true);
    setError(null);
    try {
      const ticket = await api.assignHandoff(ticketId, chatbotId, userId);
      setTickets(prev => prev.map(t => t.id === ticketId ? ticket : t));
      return ticket;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to assign handoff ticket';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId]);

  const resolveTicket = useCallback(async (ticketId: number, resolution: string, resolutionSummary?: string) => {
    if (!chatbotId) throw new Error('No chatbot selected');
    setIsLoading(true);
    setError(null);
    try {
      const ticket = await api.resolveHandoff(ticketId, chatbotId, resolution, resolutionSummary);
      setTickets(prev => prev.map(t => t.id === ticketId ? ticket : t));
      return ticket;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to resolve handoff ticket';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId]);

  const getTicket = useCallback(async (ticketId: number) => {
    if (!chatbotId) throw new Error('No chatbot selected');
    setIsLoading(true);
    setError(null);
    try {
      return await api.getHandoff(ticketId, chatbotId);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch handoff ticket';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId]);

  // Filtered views
  const openTickets = tickets.filter(t => t.status === 'open' || t.status === 'in_progress');
  const resolvedTickets = tickets.filter(t => t.status === 'resolved' || t.status === 'closed');

  return {
    tickets,
    openTickets,
    resolvedTickets,
    isLoading,
    error,
    fetchTickets,
    createTicket,
    updateTicket,
    assignTicket,
    resolveTicket,
    getTicket,
  };
};