/**
 * Hook for feedback management.
 */
import { useState, useCallback } from 'react';
import { api } from '../services/api';
import type { Feedback, FeedbackSummary, FeedbackType } from '../types';

export const useFeedback = (chatbotId: number | null) => {
  const [feedback, setFeedback] = useState<Feedback[]>([]);
  const [summary, setSummary] = useState<FeedbackSummary | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchFeedback = useCallback(async (params?: { feedback_type?: FeedbackType; skip?: number; limit?: number }) => {
    if (!chatbotId) return;
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.listFeedback(chatbotId, params);
      setFeedback(data);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch feedback';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId]);

  const fetchSummary = useCallback(async (days?: number) => {
    if (!chatbotId) return;
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.getFeedbackSummary(chatbotId, days);
      setSummary(data);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch feedback summary';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId]);

  const submitFeedback = useCallback(async (data: {
    feedback_type: FeedbackType;
    comment?: string;
    message_id?: number;
    question?: string;
    answer?: string;
    citations?: Record<string, unknown>[];
  }) => {
    if (!chatbotId) throw new Error('No chatbot selected');
    setIsLoading(true);
    setError(null);
    try {
      const result = await api.submitFeedback(chatbotId, data);
      setFeedback(prev => [result, ...prev]);
      // Refresh summary
      await fetchSummary();
      return result;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to submit feedback';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId, fetchSummary]);

  return {
    feedback,
    summary,
    isLoading,
    error,
    fetchFeedback,
    fetchSummary,
    submitFeedback,
  };
};