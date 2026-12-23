/**
 * Webhooks management component.
 */
import React, { useState, useEffect } from 'react';
import { useWebhooks } from '../hooks/useWebhooks';
import { useWorkspaces } from '../hooks/useWorkspaces';
import { useChatbots } from '../hooks/useChatbots';
import {
  Zap, Copy, Check, Loader2, Trash2, Plus, Shield, Eye, EyeOff,
  ChevronDown, ChevronUp, AlertCircle, CheckCircle, XCircle,
  Send, RotateCcw, Key as KeyIcon
} from 'lucide-react';
import { clsx } from 'clsx';
import type { Webhook, WebhookCreate, WebhookUpdate, WebhookDelivery, AnalyticsEventType } from '../types';

interface WebhooksProps {
  orgId?: number;
}

export const Webhooks: React.FC<WebhooksProps> = ({ orgId: propOrgId }) => {
  const orgId = propOrgId || 1;
  const { currentWorkspace } = useWorkspaces();
  const chatbotId = currentWorkspace?.id;

  const {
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
    eventTypes
  } = useWebhooks(orgId);

  const { chatbots } = useChatbots(orgId);

  const [showCreateModal, setShowCreateModal] = useState(false);
  const [creating, setCreating] = useState(false);
  const [formData, setFormData] = useState<WebhookCreate>({
    name: '',
    url: '',
    events: [],
    chatbot_ids: [],
    max_retries: 3,
    retry_delay_seconds: 60,
  });
  const [editingWebhook, setEditingWebhook] = useState<Webhook | null>(null);
  const [showSecret, setShowSecret] = useState<string | null>(null);
  const [copiedSecret, setCopiedSecret] = useState<string | null>(null);
  const [testingWebhook, setTestingWebhook] = useState<number | null>(null);
  const [testResult, setTestResult] = useState<{ success: boolean; status_code?: number; response?: string; error?: string } | null>(null);
  const [showDeliveries, setShowDeliveries] = useState<number | null>(null);

  useEffect(() => {
    fetchWebhooks();
    if (chatbotId) {
      // Chatbots are fetched automatically by useChatbots
    }
  }, [fetchWebhooks, chatbotId]);

  const handleCreateWebhook = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreating(true);
    try {
      await createWebhook(formData);
      setShowCreateModal(false);
      setFormData({
        name: '',
        url: '',
        events: [],
        chatbot_ids: [],
        max_retries: 3,
        retry_delay_seconds: 60,
      });
    } catch (err) {
      // Error handled by hook
    } finally {
      setCreating(false);
    }
  };

  const handleUpdateWebhook = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingWebhook) return;
    setCreating(true);
    try {
      await updateWebhook(editingWebhook.id, formData);
      setShowCreateModal(false);
      setEditingWebhook(null);
      setFormData({
        name: '',
        url: '',
        events: [],
        chatbot_ids: [],
        max_retries: 3,
        retry_delay_seconds: 60,
      });
    } catch (err) {
      // Error handled by hook
    } finally {
      setCreating(false);
    }
  };

  const handleEdit = (webhook: Webhook) => {
    setEditingWebhook(webhook);
    setFormData({
      name: webhook.name,
      url: webhook.url,
      events: webhook.events,
      chatbot_ids: webhook.chatbot_ids || [],
      max_retries: webhook.max_retries,
      retry_delay_seconds: webhook.retry_delay_seconds,
    });
    setShowCreateModal(true);
  };

  const handleDelete = async (webhookId: number) => {
    if (!confirm('Are you sure you want to delete this webhook? This cannot be undone.')) return;
    try {
      await deleteWebhook(webhookId);
    } catch (err) {
      // Error handled by hook
    }
  };

  const handleTest = async (webhookId: number) => {
    setTestingWebhook(webhookId);
    setTestResult(null);
    try {
      const result = await testWebhook(webhookId);
      setTestResult(result);
    } catch (err) {
      setTestResult({ success: false, error: err instanceof Error ? err.message : 'Test failed' });
    } finally {
      setTestingWebhook(null);
    }
  };

  const handleViewDeliveries = (webhookId: number) => {
    if (showDeliveries === webhookId) {
      setShowDeliveries(null);
    } else {
      setShowDeliveries(webhookId);
      fetchDeliveries(webhookId);
    }
  };

  const toggleEvent = (event: AnalyticsEventType) => {
    setFormData(prev => ({
      ...prev,
      events: prev.events.includes(event)
        ? prev.events.filter(e => e !== event)
        : [...prev.events, event]
    }));
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedSecret(text);
    setTimeout(() => setCopiedSecret(null), 2000);
  };

  const getStatusBadge = (webhook: Webhook) => {
    if (!webhook.is_active) {
      return <span className="badge-warning">Inactive</span>;
    }
    if (webhook.failure_count > 0 && webhook.last_failure_at && (!webhook.last_success_at || new Date(webhook.last_failure_at) > new Date(webhook.last_success_at))) {
      return <span className="badge-danger">Failing</span>;
    }
    return <span className="badge-success">Active</span>;
  };

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <Zap className="w-7 h-7 text-primary-600" />
            Webhooks
          </h2>
          <p className="text-gray-500 mt-1">Configure HTTP callbacks for real-time event notifications</p>
        </div>
        <button onClick={() => { setEditingWebhook(null); setShowCreateModal(true); }} className="btn-primary">
          <Plus className="w-4 h-4 mr-2" />
          Create Webhook
        </button>
      </div>

      {/* Last Created Secret Alert */}
      {lastCreatedSecret && (
        <div className="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-green-100 rounded-lg">
                <CheckCircle className="w-5 h-5 text-green-600" />
              </div>
              <div>
                <p className="font-medium text-green-800">Webhook Created Successfully!</p>
                <p className="text-sm text-green-700">Copy the HMAC secret now - it won't be shown again</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <code className="bg-white px-3 py-1 rounded font-mono text-sm text-gray-900 break-all max-w-xs">{lastCreatedSecret}</code>
              <button
                onClick={() => { copyToClipboard(lastCreatedSecret); clearLastCreatedSecret(); }}
                className="btn-secondary text-sm"
              >
                <Copy className="w-4 h-4 mr-1" />
                Copy
              </button>
              <button
                onClick={() => clearLastCreatedSecret()}
                className="p-2 text-green-600 hover:bg-green-100 rounded-lg"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Webhooks List */}
      <div className="flex-1 overflow-y-auto">
        {isLoading && (
          <div className="flex items-center justify-center h-64">
            <Loader2 className="w-8 h-8 text-primary-600 animate-spin" />
          </div>
        )}

        {error && (
          <div className="p-4 text-center text-red-600 bg-red-50 rounded-lg">
            {error}
          </div>
        )}

        {!isLoading && webhooks.length === 0 && (
          <div className="flex flex-col items-center justify-center h-64 text-gray-500">
            <Zap className="w-12 h-12 mb-4 text-gray-300" />
            <p className="text-lg mb-2">No webhooks configured</p>
            <p className="text-sm mb-4">Create a webhook to receive real-time event notifications</p>
            <button onClick={() => setShowCreateModal(true)} className="btn-primary">
              <Plus className="w-4 h-4 mr-2" />
              Create Webhook
            </button>
          </div>
        )}

        <div className="divide-y divide-gray-200">
          {webhooks.map(webhook => (
            <div key={webhook.id} className="p-4 hover:bg-gray-50 transition-colors">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <h4 className="font-medium text-gray-900">{webhook.name}</h4>
                    {getStatusBadge(webhook)}
                  </div>

                  <div className="flex flex-wrap items-center gap-4 text-sm text-gray-600 mb-2">
                    <div className="flex items-center gap-1">
                      <KeyIcon className="w-4 h-4" />
                      <span className="font-mono text-xs bg-gray-100 px-2 py-0.5 rounded">
                        {webhook.url.length > 50 ? webhook.url.slice(0, 50) + '...' : webhook.url}
                      </span>
                    </div>
                    <div className="flex items-center gap-1">
                      <Shield className="w-4 h-4" />
                      <span>Retries: {webhook.max_retries} • Delay: {webhook.retry_delay_seconds}s</span>
                    </div>
                  </div>

                  {/* Events */}
                  <div className="flex flex-wrap gap-1 mb-3">
                    {webhook.events.map(event => (
                      <span key={event} className="badge bg-blue-100 text-blue-800 text-xs">
                        {event.replace(/_/g, ' ')}
                      </span>
                    ))}
                  </div>

                  {/* Chatbots */}
                  {webhook.chatbot_ids && webhook.chatbot_ids.length > 0 && (
                    <div className="flex items-center gap-2 text-xs text-gray-500 mb-2">
                      <Zap className="w-3 h-3" />
                      <span>
                        Chatbots: {webhook.chatbot_ids.map(id => chatbots.find(c => c.id === id)?.name || `#${id}`).join(', ')}
                      </span>
                    </div>
                  )}

                  {/* Stats */}
                  <div className="flex items-center gap-4 text-xs text-gray-500">
                    <span>Failures: {webhook.failure_count}</span>
                    {webhook.last_triggered_at && (
                      <span>Last triggered: {new Date(webhook.last_triggered_at).toLocaleString()}</span>
                    )}
                    {webhook.last_success_at && (
                      <span className="text-green-600">Last success: {new Date(webhook.last_success_at).toLocaleString()}</span>
                    )}
                    {webhook.last_failure_at && (
                      <span className="text-red-600">Last failure: {new Date(webhook.last_failure_at).toLocaleString()}</span>
                    )}
                  </div>
                </div>

                <div className="flex items-center gap-2 sm:ml-4">
                  <button
                    onClick={() => handleTest(webhook.id)}
                    disabled={testingWebhook === webhook.id}
                    className="btn-secondary text-sm"
                    title="Test webhook"
                  >
                    {testingWebhook === webhook.id ? (
                      <Loader2 className="w-4 h-4 animate-spin" />
                    ) : (
                      <>
                        <Send className="w-4 h-4 mr-2" />
                        Test
                      </>
                    )}
                  </button>

                  <button
                    onClick={() => handleViewDeliveries(webhook.id)}
                    className="btn-secondary text-sm"
                    title="View deliveries"
                  >
                    <RotateCcw className="w-4 h-4 mr-2" />
                    Deliveries
                  </button>

                  <button
                    onClick={() => handleEdit(webhook)}
                    className="btn-secondary text-sm"
                    title="Edit"
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                    </svg>
                  </button>

                  {webhook.is_active ? (
                    <button
                      onClick={() => updateWebhook(webhook.id, { is_active: false })}
                      className="btn-secondary text-sm text-yellow-600 border-yellow-300 hover:bg-yellow-50"
                      title="Disable"
                    >
                      <XCircle className="w-4 h-4 mr-2" />
                      Disable
                    </button>
                  ) : (
                    <button
                      onClick={() => updateWebhook(webhook.id, { is_active: true })}
                      className="btn-secondary text-sm text-green-600 border-green-300 hover:bg-green-50"
                      title="Enable"
                    >
                      <CheckCircle className="w-4 h-4 mr-2" />
                      Enable
                    </button>
                  )}

                  <button
                    onClick={() => handleDelete(webhook.id)}
                    className="btn-secondary text-sm text-red-600 border-red-300 hover:bg-red-50"
                    title="Delete"
                  >
                    <Trash2 className="w-4 h-4 mr-2" />
                    Delete
                  </button>
                </div>
              </div>

              {/* Deliveries */}
              {showDeliveries === webhook.id && (
                <div className="mt-4 pt-4 border-t border-gray-200">
                  <h5 className="font-medium text-gray-900 mb-3">Recent Deliveries</h5>
                  {deliveries.length === 0 ? (
                    <p className="text-gray-500 text-sm">No deliveries yet</p>
                  ) : (
                    <div className="space-y-2 max-h-64 overflow-y-auto">
                      {deliveries.map(delivery => (
                        <div key={delivery.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                          <div className="flex items-center gap-3">
                            <span className={clsx('badge', delivery.success ? 'badge-success' : 'badge-danger')}>
                              {delivery.success ? 'Success' : 'Failed'}
                            </span>
                            <span className="text-sm font-mono text-gray-600">{delivery.event_type}</span>
                            <span className="text-xs text-gray-500">Attempt #{delivery.attempt}</span>
                          </div>
                          <div className="flex items-center gap-2 text-sm text-gray-500">
                            {delivery.status_code && (
                              <span className={clsx('px-2 py-0.5 rounded text-xs', delivery.success ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700')}>
                                {delivery.status_code}
                              </span>
                            )}
                            <span>{new Date(delivery.created_at).toLocaleString()}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {/* Test Result */}
              {testResult && testingWebhook === null && (
                <div className="mt-4 pt-4 border-t border-gray-200 p-3 rounded-lg" style={{ backgroundColor: testResult.success ? '#f0fdf4' : '#fef2f2' }}>
                  <div className="flex items-center gap-2">
                    {testResult.success ? (
                      <CheckCircle className="w-5 h-5 text-green-600" />
                    ) : (
                      <XCircle className="w-5 h-5 text-red-600" />
                    )}
                    <span className="font-medium" style={{ color: testResult.success ? '#166534' : '#991b1b' }}>
                      {testResult.success ? 'Test successful' : 'Test failed'}
                    </span>
                    {testResult.status_code && (
                      <span className="text-sm text-gray-600">Status: {testResult.status_code}</span>
                    )}
                    {testResult.error && (
                      <span className="text-sm text-red-600">Error: {testResult.error}</span>
                    )}
                    {testResult.response && (
                      <details className="mt-2">
                        <summary className="text-xs text-gray-500 cursor-pointer">Response</summary>
                        <pre className="mt-1 text-xs bg-gray-100 p-2 rounded overflow-x-auto">{testResult.response}</pre>
                      </details>
                    )}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Create/Edit Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
          <div className="bg-white rounded-xl shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between p-4 border-b border-gray-200">
              <h3 className="text-lg font-semibold text-gray-900">
                {editingWebhook ? 'Edit Webhook' : 'Create Webhook'}
              </h3>
              <button
                onClick={() => { setShowCreateModal(false); setEditingWebhook(null); setFormData({ name: '', url: '', events: [], chatbot_ids: [], max_retries: 3, retry_delay_seconds: 60 }); }}
                className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <form onSubmit={editingWebhook ? handleUpdateWebhook : handleCreateWebhook} className="p-4 space-y-4">
              <div>
                <label className="label">Webhook Name *</label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => setFormData(prev => ({ ...prev, name: e.target.value }))}
                  className="input"
                  placeholder="e.g., Slack Notifications, CRM Sync"
                  required
                />
              </div>

              <div>
                <label className="label">URL *</label>
                <input
                  type="url"
                  value={formData.url}
                  onChange={(e) => setFormData(prev => ({ ...prev, url: e.target.value }))}
                  className="input"
                  placeholder="https://your-server.com/webhook"
                  required
                />
              </div>

              <div>
                <label className="label">Events to Subscribe</label>
                <div className="flex flex-wrap gap-2">
                  {eventTypes.map(event => (
                    <label key={event.value} className="flex items-center gap-2 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={formData.events.includes(event.value)}
                        onChange={() => toggleEvent(event.value)}
                        className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
                      />
                      <span className="text-sm text-gray-700">{event.label}</span>
                    </label>
                  ))}
                </div>
                <p className="text-xs text-gray-500 mt-1">Select events that will trigger this webhook</p>
              </div>

              <div>
                <label className="label">Chatbots (optional)</label>
                <div className="flex flex-wrap gap-2">
                  {chatbots.map(chatbot => (
                    <label key={chatbot.id} className="flex items-center gap-2 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={formData.chatbot_ids?.includes(chatbot.id) || false}
                        onChange={(e) => setFormData(prev => ({
                          ...prev,
                          chatbot_ids: e.target.checked
                            ? [...(prev.chatbot_ids || []), chatbot.id]
                            : (prev.chatbot_ids || []).filter(id => id !== chatbot.id)
                        }))}
                        className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
                      />
                      <span className="text-sm text-gray-700">{chatbot.name}</span>
                    </label>
                  ))}
                </div>
                <p className="text-xs text-gray-500 mt-1">Leave empty to receive events for all chatbots</p>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Max Retries</label>
                  <input
                    type="number"
                    value={formData.max_retries}
                    onChange={(e) => setFormData(prev => ({ ...prev, max_retries: parseInt(e.target.value) || 3 }))}
                    className="input"
                    min={0}
                    max={10}
                  />
                </div>
                <div>
                  <label className="label">Retry Delay (seconds)</label>
                  <input
                    type="number"
                    value={formData.retry_delay_seconds}
                    onChange={(e) => setFormData(prev => ({ ...prev, retry_delay_seconds: parseInt(e.target.value) || 60 }))}
                    className="input"
                    min={1}
                    max={3600}
                  />
                </div>
              </div>

              <div className="flex justify-end gap-3 pt-4 border-t border-gray-200">
                <button type="button" onClick={() => { setShowCreateModal(false); setEditingWebhook(null); setFormData({ name: '', url: '', events: [], chatbot_ids: [], max_retries: 3, retry_delay_seconds: 60 }); }} className="btn-secondary">
                  Cancel
                </button>
                <button type="submit" disabled={creating || !formData.name.trim() || !formData.url.trim()} className="btn-primary">
                  {creating ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin mr-2" />
                      {editingWebhook ? 'Updating...' : 'Creating...'}
                    </>
                  ) : (
                    editingWebhook ? 'Update Webhook' : 'Create Webhook'
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};