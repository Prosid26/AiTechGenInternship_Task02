/**
 * Widget settings component for configuring the embeddable widget.
 */
import React, { useState, useEffect } from 'react';
import { useWorkspaces } from '../hooks/useWorkspaces';
import { api } from '../services/api';
import { Copy, Check, Loader2, Trash2, Plus, Key, Shield, Globe } from 'lucide-react';
import { clsx } from 'clsx';
import type { WidgetKey, WidgetKeyCreate } from '../types';

interface WidgetSettingsProps {
  workspaceId?: number;
}

export const WidgetSettings: React.FC<WidgetSettingsProps> = ({ workspaceId: propWorkspaceId }) => {
  const { currentWorkspace, fetchWorkspace } = useWorkspaces();
  const workspaceId = propWorkspaceId || currentWorkspace?.id;

  const [keys, setKeys] = useState<WidgetKey[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [creating, setCreating] = useState(false);
  const [formData, setFormData] = useState<WidgetKeyCreate>({
    name: '',
    rate_limit_per_minute: 60,
    rate_limit_per_day: 10000,
    allowed_origins: '*',
  });
  const [copiedKey, setCopiedKey] = useState<string | null>(null);
  const [embedCode, setEmbedCode] = useState('');

  useEffect(() => {
    if (workspaceId) {
      fetchKeys();
      fetchWorkspace(workspaceId);
    }
  }, [workspaceId, fetchWorkspace]);

  const fetchKeys = async () => {
    if (!workspaceId) return;
    setIsLoading(true);
    try {
      const data = await api.listWidgetKeys(workspaceId);
      setKeys(data);
    } catch (err) {
      console.error('Failed to fetch widget keys:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleCreateKey = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!workspaceId) return;

    setCreating(true);
    try {
      const key = await api.createWidgetKey(workspaceId, formData);
      setKeys((prev) => [key, ...prev]);
      closeCreateModal();
    } catch (err) {
      console.error('Failed to create widget key:', err);
    } finally {
      setCreating(false);
    }
  };

  const handleDeleteKey = async (keyId: number) => {
    if (!workspaceId) return;
    if (!confirm('Are you sure you want to delete this widget key? This cannot be undone.')) return;

    try {
      await api.deleteWidgetKey(workspaceId, keyId);
      setKeys((prev) => prev.filter((k) => k.id !== keyId));
    } catch (err) {
      console.error('Failed to delete widget key:', err);
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedKey(text);
    setTimeout(() => setCopiedKey(null), 2000);
  };

  const openCreateModal = () => {
    setFormData({
      name: '',
      rate_limit_per_minute: 60,
      rate_limit_per_day: 10000,
      allowed_origins: '*',
    });
    setShowCreateModal(true);
  };

  const closeCreateModal = () => {
    setShowCreateModal(false);
  };

  // Generate embed code for the first key
  useEffect(() => {
    if (keys.length > 0 && currentWorkspace) {
      const key = keys[0];
      const code = `<script
  src="${window.location.origin}/widget/citefaq-widget.js"
  data-widget-key="${key.public_key}"
  async
></script>`;
      setEmbedCode(code);
    }
  }, [keys, currentWorkspace]);

  if (!workspaceId) {
    return (
      <div className="text-center p-8 text-gray-500">
        <Key className="w-12 h-12 mx-auto mb-4 text-gray-300" />
        <p>Select a workspace to manage widget settings</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Embed Code */}
      <div className="card p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
            <Globe className="w-5 h-5 text-primary-600" />
            Widget Embed Code
          </h3>
          {embedCode && (
            <button
              onClick={() => copyToClipboard(embedCode)}
              className={clsx(
                'btn-secondary text-sm',
                copiedKey === embedCode && 'bg-green-100 text-green-700 border-green-300'
              )}
            >
              {copiedKey === embedCode ? (
                <>
                  <Check className="w-4 h-4 mr-2" />
                  Copied!
                </>
              ) : (
                <>
                  <Copy className="w-4 h-4 mr-2" />
                  Copy
                </>
              )}
            </button>
          )}
        </div>

        {embedCode ? (
          <div className="relative">
            <pre className="bg-gray-900 text-gray-100 p-4 rounded-lg overflow-x-auto text-sm">
              <code>{embedCode}</code>
            </pre>
            {copiedKey === embedCode && (
              <div className="absolute top-2 right-2 bg-green-600 text-white px-2 py-1 rounded text-xs">
                Copied to clipboard!
              </div>
            )}
          </div>
        ) : (
          <p className="text-gray-500 text-center py-8">
            Create a widget key to generate embed code
          </p>
        )}
      </div>

      {/* Widget Keys */}
      <div className="card">
        <div className="p-4 border-b border-gray-200 flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
            <Key className="w-5 h-5 text-primary-600" />
            Widget Keys
          </h3>
          <button onClick={openCreateModal} className="btn-primary">
            <Plus className="w-4 h-4 mr-2" />
            Create Key
          </button>
        </div>

        <div className="divide-y divide-gray-200">
          {isLoading ? (
            <div className="p-8 text-center">
              <Loader2 className="w-8 h-8 text-primary-600 animate-spin mx-auto mb-2" />
              <p className="text-gray-500">Loading widget keys...</p>
            </div>
          ) : (
            keys.length === 0 ? (
              <div className="p-8 text-center text-gray-500">
                <Key className="w-12 h-12 mx-auto mb-4 text-gray-300" />
                <p className="mb-4">No widget keys created yet</p>
                <button onClick={openCreateModal} className="btn-primary">
                  <Plus className="w-4 h-4 mr-2" />
                  Create Your First Key
                </button>
              </div>
            ) : (
              keys.map((key) => (
                <div key={key.id} className="p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <h4 className="font-medium text-gray-900">{key.name}</h4>
                      {key.is_active ? (
                        <span className="badge-success">Active</span>
                      ) : (
                        <span className="badge-warning">Inactive</span>
                      )}
                    </div>

                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-sm text-gray-600">
                      <div className="flex items-center gap-2">
                        <Shield className="w-4 h-4" />
                        <span>Rate: {key.rate_limit_per_minute}/min</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <Globe className="w-4 h-4" />
                        <span>Origins: {key.allowed_origins.length > 30 ? key.allowed_origins.slice(0, 30) + '...' : key.allowed_origins}</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <Key className="w-4 h-4" />
                        <span className="font-mono text-xs bg-gray-100 px-2 py-0.5 rounded">
                          {key.public_key}
                        </span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="text-gray-500">
                          Created: {new Date(key.created_at).toLocaleDateString()}
                        </span>
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center gap-2 sm:ml-4">
                    <button
                      onClick={() => copyToClipboard(key.public_key)}
                      className={clsx(
                        'btn-secondary text-sm',
                        copiedKey === key.public_key && 'bg-green-100 text-green-700 border-green-300'
                      )}
                      title="Copy public key"
                    >
                      {copiedKey === key.public_key ? (
                        <>
                          <Check className="w-4 h-4 mr-2" />
                          Copied
                        </>
                      ) : (
                        <>
                          <Copy className="w-4 h-4 mr-2" />
                          Copy Key
                        </>
                      )}
                    </button>
                    <button
                      onClick={() => handleDeleteKey(key.id)}
                      className="btn-secondary text-sm text-red-600 border-red-300 hover:bg-red-50"
                      title="Delete key"
                    >
                      <Trash2 className="w-4 h-4 mr-2" />
                      Delete
                    </button>
                  </div>
                </div>
              ))
            )
          )}

        </div>

        {/* Create Key Modal */}
        {showCreateModal && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
            <div className="bg-white rounded-xl shadow-xl max-w-md w-full">
              <div className="flex items-center justify-between p-4 border-b border-gray-200">
                <h3 className="text-lg font-semibold text-gray-900">Create Widget Key</h3>
                <button
                  onClick={closeCreateModal}
                  className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>

              <form onSubmit={handleCreateKey} className="p-4 space-y-4">
                <div>
                  <label className="label">Key Name *</label>
                  <input
                    type="text"
                    value={formData.name}
                    onChange={(e) => setFormData((prev) => ({ ...prev, name: e.target.value }))}
                    className="input"
                    placeholder="e.g., Production Website"
                    required
                  />
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="label">Rate Limit (per minute)</label>
                    <input
                      type="number"
                      value={formData.rate_limit_per_minute}
                      onChange={(e) => setFormData((prev) => ({ ...prev, rate_limit_per_minute: parseInt(e.target.value) || 60 }))}
                      className="input"
                      min={1}
                      max={1000}
                    />
                  </div>
                  <div>
                    <label className="label">Rate Limit (per day)</label>
                    <input
                      type="number"
                      value={formData.rate_limit_per_day}
                      onChange={(e) => setFormData((prev) => ({ ...prev, rate_limit_per_day: parseInt(e.target.value) || 10000 }))}
                      className="input"
                      min={1}
                      max={1000000}
                    />
                  </div>
                </div>

                <div>
                  <label className="label">Allowed Origins</label>
                  <input
                    type="text"
                    value={formData.allowed_origins}
                    onChange={(e) => setFormData((prev) => ({ ...prev, allowed_origins: e.target.value }))}
                    className="input"
                    placeholder="* or https://example.com,https://app.example.com"
                  />
                  <p className="text-xs text-gray-500 mt-1">
                    Comma-separated list. Use * to allow all origins.
                  </p>
                </div>

                <div className="flex justify-end gap-3 pt-4 border-t border-gray-200">
                  <button type="button" onClick={closeCreateModal} className="btn-secondary">
                    Cancel
                  </button>
                  <button type="submit" disabled={creating} className="btn-primary">
                    {creating ? (
                      <>
                        <Loader2 className="w-4 h-4 animate-spin mr-2" />
                        Creating...
                      </>
                    ) : (
                      'Create Key'
                    )}
                  </button>
                </div>
              </form>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};