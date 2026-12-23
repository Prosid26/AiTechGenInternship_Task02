/**
 * Hook for analytics and reporting.
 */
import { useState, useCallback } from 'react';
import { api } from '../services/api';
import type { AnalyticsSummary, TimeSeriesPoint, AnalyticsEventType, TopUnansweredQuestion } from '../types';

export const useAnalytics = (orgId: number | null, chatbotId: number | null) => {
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null);
  const [timeseries, setTimeseries] = useState<TimeSeriesPoint[]>([]);
  const [topUnanswered, setTopUnanswered] = useState<TopUnansweredQuestion[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchSummary = useCallback(async (params?: { days?: number }) => {
    if (!orgId) return;
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.getAnalyticsSummary(orgId, { ...params, chatbot_id: chatbotId ?? undefined });
      setSummary(data);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch analytics summary';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, [orgId, chatbotId]);

  const fetchTimeseries = useCallback(async (params?: {
    event_type?: AnalyticsEventType;
    days?: number;
    interval?: 'hour' | 'day' | 'week';
  }) => {
    if (!orgId) return;
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.getAnalyticsTimeseries(orgId, { ...params, chatbot_id: chatbotId ?? undefined });
      setTimeseries(data);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch analytics timeseries';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, [orgId, chatbotId]);

  const fetchChatbotAnalytics = useCallback(async (days?: number) => {
    if (!chatbotId) return;
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.getChatbotAnalytics(chatbotId, days);
      setSummary(data);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch chatbot analytics';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId]);

  // Computed metrics
  const metrics = summary ? {
    totalEvents: summary.total_events,
    totalQueries: summary.events_by_type['chat_message_sent'] || 0,
    totalResponses: summary.events_by_type['chat_response_received'] || 0,
    totalFeedback: summary.events_by_type['feedback_submitted'] || 0,
    totalHandoffs: summary.events_by_type['handoff_created'] || 0,
    resolutionRate: summary.events_by_type['chat_response_received'] && summary.events_by_type['chat_message_sent']
      ? (summary.events_by_type['chat_response_received'] / summary.events_by_type['chat_message_sent']) * 100
      : 0,
    fallbackRate: 0, // Would need additional data
    handoffRate: summary.events_by_type['chat_message_sent']
      ? ((summary.events_by_type['handoff_created'] || 0) / summary.events_by_type['chat_message_sent']) * 100
      : 0,
    avgLatencyMs: summary.avg_latency_ms || 0,
    totalTokens: summary.total_tokens,
    totalCostUsd: summary.total_cost_usd,
  } : null;

  return {
    summary,
    timeseries,
    topUnanswered,
    metrics,
    isLoading,
    error,
    fetchSummary,
    fetchTimeseries,
    fetchChatbotAnalytics,
  };
};