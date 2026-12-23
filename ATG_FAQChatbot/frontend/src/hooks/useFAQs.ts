/**
 * Hook for FAQ management.
 */
import { useState, useCallback } from 'react';
import { api } from '../services/api';
import type { FAQ, FAQCreate, FAQUpdate, FAQBulkCreate } from '../types';

export const useFAQs = (workspaceId: number | null) => {
  const [faqs, setFaqs] = useState<FAQ[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchFAQs = useCallback(async (params?: { category?: string; is_published?: boolean }) => {
    if (!workspaceId) return;
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.listFaqs(workspaceId, params);
      setFaqs(data);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch FAQs';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, [workspaceId]);

  const createFAQ = useCallback(async (data: FAQCreate) => {
    if (!workspaceId) throw new Error('No workspace selected');
    setIsLoading(true);
    setError(null);
    try {
      const faq = await api.createFaq(workspaceId, data);
      setFaqs((prev) => [faq, ...prev]);
      return faq;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to create FAQ';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [workspaceId]);

  const bulkCreateFAQs = useCallback(async (data: FAQBulkCreate) => {
    if (!workspaceId) throw new Error('No workspace selected');
    setIsLoading(true);
    setError(null);
    try {
      const faqs = await api.bulkCreateFaqs(workspaceId, data);
      setFaqs((prev) => [...faqs, ...prev]);
      return faqs;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to create FAQs';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [workspaceId]);

  const updateFAQ = useCallback(async (id: number, data: FAQUpdate) => {
    if (!workspaceId) throw new Error('No workspace selected');
    setIsLoading(true);
    setError(null);
    try {
      const faq = await api.updateFaq(workspaceId, id, data);
      setFaqs((prev) => prev.map((f) => (f.id === id ? faq : f)));
      return faq;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to update FAQ';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [workspaceId]);

  const deleteFAQ = useCallback(async (id: number) => {
    if (!workspaceId) throw new Error('No workspace selected');
    setIsLoading(true);
    setError(null);
    try {
      await api.deleteFaq(workspaceId, id);
      setFaqs((prev) => prev.filter((f) => f.id !== id));
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to delete FAQ';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [workspaceId]);

  return {
    faqs,
    isLoading,
    error,
    fetchFAQs,
    createFAQ,
    bulkCreateFAQs,
    updateFAQ,
    deleteFAQ,
  };
};