/**
 * Hook for ingestion management and review.
 */
import { useState, useCallback } from 'react';
import { api } from '../services/api';
import type { IngestionJob, IngestionResultResponse, IngestionReviewItem, IngestionReviewDecision, IngestionStatus } from '../types';

export const useIngestion = (chatbotId: number | null) => {
  const [jobs, setJobs] = useState<IngestionJob[]>([]);
  const [reviewItems, setReviewItems] = useState<IngestionReviewItem[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchJobs = useCallback(async (params?: { status?: IngestionStatus; skip?: number; limit?: number }) => {
    if (!chatbotId) return;
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.listIngestionJobs(chatbotId, params);
      setJobs(data);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch ingestion jobs';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId]);

  const fetchReviewItems = useCallback(async (params?: { status?: string; skip?: number; limit?: number }) => {
    if (!chatbotId) return;
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.listReviewItems(chatbotId, params);
      setReviewItems(data);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to fetch review items';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId]);

  const ingestCSV = useCallback(async (file: File, name: string) => {
    if (!chatbotId) throw new Error('No chatbot selected');
    setIsLoading(true);
    setError(null);
    try {
      const result = await api.ingestCSV(chatbotId, file, name);
      await fetchJobs();
      return result;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to ingest CSV';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId, fetchJobs]);

  const ingestFile = useCallback(async (file: File, name?: string) => {
    if (!chatbotId) throw new Error('No chatbot selected');
    setIsLoading(true);
    setError(null);
    try {
      const result = await api.ingestFile(chatbotId, file, name);
      await fetchJobs();
      return result;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to ingest file';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId, fetchJobs]);

  const ingestWebCrawl = useCallback(async (startUrl: string, maxPages?: number, name?: string) => {
    if (!chatbotId) throw new Error('No chatbot selected');
    setIsLoading(true);
    setError(null);
    try {
      const result = await api.ingestWebCrawl(chatbotId, startUrl, maxPages, name);
      await fetchJobs();
      return result;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to ingest web crawl';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId, fetchJobs]);

  const decideReviewItem = useCallback(async (itemId: number, decision: IngestionReviewDecision) => {
    if (!chatbotId) throw new Error('No chatbot selected');
    setIsLoading(true);
    setError(null);
    try {
      const result = await api.decideReviewItem(chatbotId, itemId, decision);
      setReviewItems(prev => prev.map(item => item.id === itemId ? result : item));
      return result;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to process review decision';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId]);

  const bulkDecide = useCallback(async (itemIds: number[], decision: IngestionReviewDecision) => {
    if (!chatbotId) throw new Error('No chatbot selected');
    setIsLoading(true);
    setError(null);
    try {
      const results = await Promise.all(
        itemIds.map(id => api.decideReviewItem(chatbotId, id, decision))
      );
      const updatedItems = new Map(results.map(r => [r.id, r]));
      setReviewItems(prev => prev.map(item => updatedItems.get(item.id) || item));
      return results;
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to process bulk review';
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [chatbotId]);

  return {
    jobs,
    reviewItems,
    isLoading,
    error,
    fetchJobs,
    fetchReviewItems,
    ingestCSV,
    ingestFile,
    ingestWebCrawl,
    decideReviewItem,
    bulkDecide,
  };
};