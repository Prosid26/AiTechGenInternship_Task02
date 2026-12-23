/**
 * API Keys management component (organization-level).
 */
import React, { useState, useEffect } from 'react';
import { useApiKeys } from '../hooks/useApiKeys';
import {
  Key, Copy, Check, Loader2, Trash2, Plus, Shield, Calendar, CheckCircle, AlertCircle
} from 'lucide-react';
import { clsx } from 'clsx';
import type { APIKey, APIKeyCreate, APIKeyScope } from '../types';

interface APIKeysProps {
  orgId?: number;
}

export const APIKeys: React.FC<APIKeysProps> = ({ orgId: propOrgId }) => {
  // For now, use a default orgId since we don't have org context in the current architecture
  const orgId = propOrgId || 1;

  const {
    keys,
    isLoading,
    error,
    lastCreatedKey,
    fetchKeys,
    createKey,
    revokeKey,
    deleteKey,
    updateKey,
    clearLastCreatedKey,
    scopeOptions
  } = useApiKeys(orgId);

  const [showCreateModal, setShowCreateModal] = useState(false);
  const [creating, setCreating] = useState(false);
  const [formData, setFormData] = useState<APIKeyCreate>({
    name: '',
    scopes: ['read'],
    expires_in_days: 365,
    rate_limit_per_minute: 60,
    rate_limit_per_day: 10000,
    allowed_ips: [],
  });
  const [showKey, setShowKey] = useState<number | null>(null);
  const [copiedKey, setCopiedKey] = useState<string | null>(null);
  const [editingKey, setEditingKey] = useState<APIKey | null>(null);

  useEffect(() => {
    fetchKeys();
  }, [fetchKeys]);

  const handleCreateKey = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreating(true);
    try {
      await createKey(formData);
      setShowCreateModal(false);
      setFormData({
        name: '',
        scopes: ['read'],
        expires_in_days: 365,
        rate_limit_per_minute: 60,
        rate_limit_per_day: 10000,
        allowed_ips: [],
      });
    } catch (err) {
      // Error handled by hook
    } finally {
      setCreating(false);
    }
  };

  const handleRevoke = async (keyId: number) => {
    if (!confirm('Are you sure you want to revoke this API key? This cannot be undone.')) return;
    try {
      await revokeKey(keyId);
    } catch (err) {
      // Error handled by hook
    }
  };

  const handleDelete = async (keyId: number) => {
    if (!confirm('Are you sure you want to permanently delete this API key? This cannot be undone.')) return;
    try {
      await deleteKey(keyId);
    } catch (err) {
      // Error handled by hook
    }
  };

  const handleEdit = (key: APIKey) => {
    setEditingKey(key);
    setFormData({
      name: key.name,
      scopes: key.scopes,
      expires_in_days: key.expires_at ? Math.ceil((new Date(key.expires_at).getTime() - Date.now()) / (1000 * 60 * 60 * 24)) : 365,
      rate_limit_per_minute: key.rate_limit_per_minute,
      rate_limit_per_day: key.rate_limit_per_day,
      allowed_ips: key.allowed_ips || [],
    });
    setShowCreateModal(true);
  };

  const handleUpdateKey = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingKey) return;
    setCreating(true);
    try {
      await updateKey(editingKey.id, formData);
      setShowCreateModal(false);
      setEditingKey(null);
      setFormData({
        name: '',
        scopes: ['read'],
        expires_in_days: 365,
        rate_limit_per_minute: 60,
        rate_limit_per_day: 10000,
        allowed_ips: [],
      });
    } catch (err) {
      // Error handled by hook
    } finally {
      setCreating(false);
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedKey(text);
    setTimeout(() => setCopiedKey(null), 2000);
  };

  const toggleScope = (scope: APIKeyScope) => {
    setFormData(prev => {
      const currentScopes = prev.scopes ?? [];
      return {
        ...prev,
        scopes: currentScopes.includes(scope)
          ? currentScopes.filter(s => s !== scope)
          : [...currentScopes, scope]
      };
    });
  };

  const handleAllowedIpsChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const ips = e.target.value.split(',').map(ip => ip.trim()).filter(Boolean);
    setFormData(prev => ({ ...prev, allowed_ips: ips }));
  };

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <Key className="w-7 h-7 text-primary-600" />
            API Keys
          </h2>
          <p className="text-gray-500 mt-1">Manage organization-level API keys for programmatic access</p>
        </div>
        <button onClick={() => { setEditingKey(null); setShowCreateModal(true); }} className="btn-primary">
          <Plus className="w-4 h-4 mr-2" />
          Create API Key
        </button>
      </div>

      {/* Last Created Key Alert */}
      {lastCreatedKey && (
        <div className="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-green-100 rounded-lg">
                <CheckCircle className="w-5 h-5 text-green-600" />
              </div>
              <div>
                <p className="font-medium text-green-800">API Key Created Successfully!</p>
                <p className="text-sm text-green-700">Copy this key now - it won't be shown again</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <code className="bg-white px-3 py-1 rounded font-mono text-sm text-gray-900 break-all max-w-xs">{lastCreatedKey}</code>
              <button
                onClick={() => { copyToClipboard(lastCreatedKey); clearLastCreatedKey(); }}
                className="btn-secondary text-sm"
              >
                <Copy className="w-4 h-4 mr-1" />
                Copy
              </button>
              <button
                onClick={() => clearLastCreatedKey()}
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

      {/* Keys List */}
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

        {!isLoading && keys.length === 0 && (
          <div className="flex flex-col items-center justify-center h-64 text-gray-500">
            <Key className="w-12 h-12 mb-4 text-gray-300" />
            <p className="text-lg mb-2">No API keys created yet</p>
            <p className="text-sm mb-4">Create your first API key to enable programmatic access</p>
            <button onClick={() => setShowCreateModal(true)} className="btn-primary">
              <Plus className="w-4 h-4 mr-2" />
              Create API Key
            </button>
          </div>
        )}

        <div className="divide-y divide-gray-200">
          {keys.map(key => (
            <div key={key.id} className="p-4 hover:bg-gray-50 transition-colors">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <h4 className="font-medium text-gray-900">{key.name}</h4>
                    {key.is_active ? (
                      <span className="badge-success">Active</span>
                    ) : (
                      <span className="badge-warning">Revoked</span>
                    )}
                    {key.expires_at && new Date(key.expires_at) < new Date() && (
                      <span className="badge-danger">Expired</span>
                    )}
                  </div>

                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-sm text-gray-600 mb-3">
                    <div className="flex items-center gap-2">
                      <Shield className="w-4 h-4" />
                      <span>Rate: {key.rate_limit_per_minute}/min, {key.rate_limit_per_day}/day</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Key className="w-4 h-4" />
                      <span className="font-mono text-xs bg-gray-100 px-2 py-0.5 rounded">
                        {key.key_prefix}...
                      </span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Calendar className="w-4 h-4" />
                      <span>Created: {new Date(key.created_at).toLocaleDateString()}</span>
                    </div>
                    {key.expires_at && (
                      <div className="flex items-center gap-2">
                        <AlertCircle className="w-4 h-4" />
                        <span>Expires: {new Date(key.expires_at).toLocaleDateString()}</span>
                      </div>
                    )}
                  </div>

                  {/* Scopes */}
                  <div className="flex flex-wrap gap-1 mb-3">
                    {key.scopes.map(scope => (
                      <span key={scope} className="badge bg-primary-100 text-primary-800 text-xs">
                        {scope}
                      </span>
                    ))}
                  </div>

                  {key.allowed_ips && key.allowed_ips.length > 0 && (
                    <div className="flex items-center gap-2 text-xs text-gray-500">
                      <Shield className="w-3 h-3" />
                      <span>Allowed IPs: {key.allowed_ips.slice(0, 3).join(', ')}{key.allowed_ips.length > 3 ? ` +${key.allowed_ips.length - 3} more` : ''}</span>
                    </div>
                  )}
                </div>

                <div className="flex items-center gap-2 sm:ml-4">
                  <button
                    onClick={() => {
                      copyToClipboard(key.key_prefix + '...'); // Can't copy full key, only prefix
                      setShowKey(key.id === showKey ? null : key.id);
                    }}
                    className={clsx(
                      'btn-secondary text-sm',
                      copiedKey === key.key_prefix + '...' && 'bg-green-100 text-green-700 border-green-300'
                    )}
                    title="Copy key prefix"
                  >
                    {copiedKey !== null && copiedKey === key.key_prefix + '...' ? (
                      <>
                        <Check className="w-4 h-4 mr-2" />
                        Copied
                      </>
                    ) : (
                      <>
                        <Copy className="w-4 h-4 mr-2" />
                        Copy Prefix
                      </>
                    )}
                  </button>

                  {key.is_active && (
                    <>
                      <button
                        onClick={() => handleEdit(key)}
                        className="btn-secondary text-sm"
                        title="Edit"
                      >
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                        </svg>
                      </button>
                      <button
                        onClick={() => handleRevoke(key.id)}
                        className="btn-secondary text-sm text-red-600 border-red-300 hover:bg-red-50"
                        title="Revoke key"
                      >
                        <Trash2 className="w-4 h-4 mr-2" />
                        Revoke
                      </button>
                    </>
                  )}
                  {!key.is_active && (
                    <button
                      onClick={() => handleDelete(key.id)}
                      className="btn-secondary text-sm text-red-600 border-red-300 hover:bg-red-50"
                      title="Delete permanently"
                    >
                      <Trash2 className="w-4 h-4 mr-2" />
                      Delete
                    </button>
                  )}
                </div>
              </div>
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
                {editingKey ? 'Edit API Key' : 'Create API Key'}
              </h3>
              <button
                onClick={() => { setShowCreateModal(false); setEditingKey(null); setFormData({ name: '', scopes: ['read'], expires_in_days: 365, rate_limit_per_minute: 60, rate_limit_per_day: 10000, allowed_ips: [] }); }}
                className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <form onSubmit={editingKey ? handleUpdateKey : handleCreateKey} className="p-4 space-y-4">
              <div>
                <label className="label">Key Name *</label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => setFormData(prev => ({ ...prev, name: e.target.value }))}
                  className="input"
                  placeholder="e.g., Production API, Mobile App, CI/CD Pipeline"
                  required
                />
              </div>

              <div>
                <label className="label">Scopes</label>
                <div className="flex flex-wrap gap-2">
                  {scopeOptions.map(scope => (
                    <label key={scope.value} className="flex items-center gap-2 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={(formData.scopes ?? []).includes(scope.value)}
                        onChange={() => toggleScope(scope.value)}
                        className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
                      />
                      <span className="text-sm text-gray-700">{scope.label}</span>
                    </label>
                  ))}
                </div>
                <p className="text-xs text-gray-500 mt-1">Select the permissions for this API key</p>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Expires In (days)</label>
                  <input
                    type="number"
                    value={formData.expires_in_days || 365}
                    onChange={(e) => setFormData(prev => ({ ...prev, expires_in_days: parseInt(e.target.value) || 365 }))}
                    className="input"
                    min={1}
                    max={3650}
                  />
                </div>
                <div>
                  <label className="label">Rate Limit (per minute)</label>
                  <input
                    type="number"
                    value={formData.rate_limit_per_minute}
                    onChange={(e) => setFormData(prev => ({ ...prev, rate_limit_per_minute: parseInt(e.target.value) || 60 }))}
                    className="input"
                    min={1}
                    max={10000}
                  />
                </div>
              </div>

              <div>
                <label className="label">Rate Limit (per day)</label>
                <input
                  type="number"
                  value={formData.rate_limit_per_day}
                  onChange={(e) => setFormData(prev => ({ ...prev, rate_limit_per_day: parseInt(e.target.value) || 10000 }))}
                  className="input"
                  min={1}
                  max={1000000}
                />
              </div>

              <div>
                <label className="label">Allowed IPs (optional)</label>
                <input
                  type="text"
                  value={formData.allowed_ips?.join(', ') || ''}
                  onChange={handleAllowedIpsChange}
                  className="input"
                  placeholder="192.168.1.1, 10.0.0.0/8 (comma separated)"
                />
                <p className="text-xs text-gray-500 mt-1">Leave empty to allow all IPs. Supports CIDR notation.</p>
              </div>

              <div className="flex justify-end gap-3 pt-4 border-t border-gray-200">
                <button type="button" onClick={() => { setShowCreateModal(false); setEditingKey(null); setFormData({ name: '', scopes: ['read'], expires_in_days: 365, rate_limit_per_minute: 60, rate_limit_per_day: 10000, allowed_ips: [] }); }} className="btn-secondary">
                  Cancel
                </button>
                <button type="submit" disabled={creating || !formData.name.trim()} className="btn-primary">
                  {creating ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin mr-2" />
                      {editingKey ? 'Updating...' : 'Creating...'}
                    </>
                  ) : (
                    editingKey ? 'Update Key' : 'Create Key'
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