/**
 * Hook for webhook management.
 */
import { useState, useCallback } from 'react';
import { api } from '../services/api';
import type { Webhook, WebhookCreate, WebhookUpdate, WebhookCreateResponse, WebhookDelivery, AnalyticsEventType } from '../types';

export const useWebhooks = (orgId: number | null) => {
  const [webhooks, setWebhooks] = useState<Webhook[]>([]);
  const [deliveries, setDeliveries] = useState<WebhookDelivery[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastCreatedSecret, setLastCreatedSecret] = useState<string | null>(null);

  const fetchWebhooks = useCallback(async (activeOnly = true) => {
    if (!orgId) return;
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.listWebhooks(orgId, activeOnly);
      setWebhooks(data);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch webhooks';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, [orgId]);

  const createWebhook = useCallback(async (data: WebhookCreate) => {
    if (!orgId) throw new Error('No organization selected');
    setIsLoading(true);
    setError(null);
    try {
      const result = await api.createWebhook(orgId, data);
      setWebhooks(prev => [result.webhook, ...prev]);
      setLastCreatedSecret(result.secret);
      return result;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to create webhook';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [orgId]);

  const updateWebhook = useCallback(async (webhookId: number, data: WebhookUpdate) => {
    if (!orgId) throw new Error('No organization selected');
    setIsLoading(true);
    setError(null);
    try {
      const result = await api.updateWebhook(orgId, webhookId, data);
      setWebhooks(prev => prev.map(w => w.id === webhookId ? result : w));
      return result;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to update webhook';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [orgId]);

  const testWebhook = useCallback(async (webhookId: number) => {
    if (!orgId) throw new Error('No organization selected');
    setIsLoading(true);
    setError(null);
    try {
      return await api.testWebhook(orgId, webhookId);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to test webhook';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [orgId]);

  const fetchDeliveries = useCallback(async (webhookId: number, params?: { skip?: number; limit?: number }) => {
    if (!orgId) return;
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.listWebhookDeliveries(orgId, webhookId, params);
      setDeliveries(data);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch webhook deliveries';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, [orgId]);

  const deleteWebhook = useCallback(async (webhookId: number) => {
    if (!orgId) throw new Error('No organization selected');
    setIsLoading(true);
    setError(null);
    try {
      await api.deleteWebhook(orgId, webhookId);
      setWebhooks(prev => prev.filter(w => w.id !== webhookId));
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to delete webhook';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [orgId]);

  const clearLastCreatedSecret = useCallback(() => {
    setLastCreatedSecret(null);
  }, []);

  // Available event types from AnalyticsEventType
  const eventTypes: { value: AnalyticsEventType; label: string; description: string }[] = [
    { value: 'chat_message_sent', label: 'Chat Message Sent', description: 'User sends a message' },
    { value: 'chat_response_received', label: 'Chat Response Received', description: 'Bot responds to user' },
    { value: 'feedback_submitted', label: 'Feedback Submitted', description: 'User submits feedback' },
    { value: 'handoff_created', label: 'Handoff Created', description: 'Support ticket created' },
    { value: 'widget_loaded', label: 'Widget Loaded', description: 'Widget loads on page' },
    { value: 'widget_interaction', label: 'Widget Interaction', description: 'User interacts with widget' },
    { value: 'ingestion_completed', label: 'Ingestion Completed', description: 'Content ingestion finishes' },
    { value: 'faq_created', label: 'FAQ Created', description: 'New FAQ added' },
    { value: 'faq_updated', label: 'FAQ Updated', description: 'FAQ modified' },
  ];

  return {
    webhooks,
    deliveries,
    isLoading,
    error,
    lastCreatedSecret,
    fetchWebhooks,
    createWebhook,
    updateWebhook,
    testWebhook,
    fetchDeliveries,
    deleteWebhook,
    clearLastCreatedSecret,
    eventTypes,
  };
};