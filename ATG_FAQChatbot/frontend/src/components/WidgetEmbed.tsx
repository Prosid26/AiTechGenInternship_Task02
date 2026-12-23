/**
 * Widget Embed component for generating embed snippets and preview.
 */
import React, { useState, useEffect } from 'react';
import { useWorkspaces } from '../hooks/useWorkspaces';
import { api } from '../services/api';
import {
  Copy, Check, Loader2, Globe, Code, Eye,
  Shield, X, Plus, Trash2, Key
} from 'lucide-react';
import { clsx } from 'clsx';
import type { WidgetKey, WidgetConfig } from '../types';

interface WidgetEmbedProps {
  workspaceId?: number;
}

export const WidgetEmbed: React.FC<WidgetEmbedProps> = ({ workspaceId: propWorkspaceId }) => {
  const { currentWorkspace, fetchWorkspace } = useWorkspaces();
  const workspaceId = propWorkspaceId || currentWorkspace?.id;

  const [keys, setKeys] = useState<WidgetKey[]>([]);
  const [widgetConfig, setWidgetConfig] = useState<WidgetConfig | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [selectedKey, setSelectedKey] = useState<WidgetKey | null>(null);
  const [embedCode, setEmbedCode] = useState('');
  const [copiedCode, setCopiedCode] = useState<string | null>(null);
  const [allowedDomains, setAllowedDomains] = useState<string>('');
  const [domainInput, setDomainInput] = useState('');

  useEffect(() => {
    if (workspaceId) {
      fetchWorkspace(workspaceId);
      loadWidgetKeys();
      loadWidgetConfig();
    }
  }, [workspaceId, fetchWorkspace]);

  const loadWidgetKeys = async () => {
    if (!workspaceId) return;
    try {
      const data = await api.listWidgetKeys(workspaceId);
      setKeys(data);
      if (data.length > 0 && !selectedKey) {
        setSelectedKey(data[0]);
        generateEmbedCode(data[0]);
      }
    } catch (err) {
      console.error('Failed to load widget keys:', err);
    }
  };

  const loadWidgetConfig = async () => {
    if (!workspaceId || !selectedKey) return;
    try {
      const config = await api.getWidgetConfig(selectedKey.public_key);
      setWidgetConfig(config);
    } catch (err) {
      console.error('Failed to load widget config:', err);
    }
  };

  const generateEmbedCode = (key: WidgetKey) => {
    const code = `<!-- CiteFAQ Widget -->
<script
  src="${window.location.origin}/widget/citefaq-widget.js"
  data-widget-key="${key.public_key}"
  async
></script>`;
    setEmbedCode(code);
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedCode(text);
    setTimeout(() => setCopiedCode(null), 2000);
  };

  const handleKeySelect = (key: WidgetKey) => {
    setSelectedKey(key);
    generateEmbedCode(key);
    loadWidgetConfig();
  };

  const handleCreateKey = async () => {
    const name = prompt('Enter a name for the new widget key:');
    if (!name) return;

    setIsLoading(true);
    try {
      const key = await api.createWidgetKey(workspaceId!, { name });
      setKeys(prev => [key, ...prev]);
      setSelectedKey(key);
      generateEmbedCode(key);
    } catch (err) {
      console.error('Failed to create widget key:', err);
      alert('Failed to create widget key');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDeleteKey = async (keyId: number) => {
    if (!confirm('Are you sure you want to delete this widget key? This cannot be undone.')) return;

    try {
      await api.deleteWidgetKey(workspaceId!, keyId);
      setKeys(prev => prev.filter(k => k.id !== keyId));
      if (selectedKey?.id === keyId) {
        const newKey = keys.find(k => k.id !== keyId);
        if (newKey) {
          setSelectedKey(newKey);
          generateEmbedCode(newKey);
        } else {
          setSelectedKey(null);
          setEmbedCode('');
        }
      }
    } catch (err) {
      console.error('Failed to delete widget key:', err);
      alert('Failed to delete widget key');
    }
  };

  const handleDomainAdd = () => {
    if (!domainInput.trim()) return;
    const domains = allowedDomains.split(',').map(d => d.trim()).filter(Boolean);
    if (!domains.includes(domainInput.trim())) {
      setAllowedDomains([...domains, domainInput.trim()].join(', '));
    }
    setDomainInput('');
  };

  const handleDomainRemove = (domain: string) => {
    const domains = allowedDomains.split(',').map(d => d.trim()).filter(d => d !== domain);
    setAllowedDomains(domains.join(', '));
  };

  if (!workspaceId) {
    return (
      <div className="text-center p-8 text-gray-500">
        <Globe className="w-12 h-12 mx-auto mb-4 text-gray-300" />
        <p>Select a workspace to configure widget embed</p>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <Globe className="w-7 h-7 text-primary-600" />
            Widget Embed
          </h2>
          <p className="text-gray-500 mt-1">Generate embed code for your website</p>
        </div>
        <button onClick={handleCreateKey} disabled={isLoading} className="btn-primary">
          <Plus className="w-4 h-4 mr-2" />
          {isLoading ? 'Creating...' : 'Create Widget Key'}
        </button>
      </div>

      {/* Widget Keys */}
      <div className="card mb-6">
        <div className="p-4 border-b border-gray-200 flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
            <Key className="w-5 h-5 text-primary-600" />
            Widget Keys
          </h3>
        </div>

        <div className="divide-y divide-gray-200">
          {isLoading && keys.length === 0 ? (
            <div className="p-8 text-center">
              <Loader2 className="w-8 h-8 text-primary-600 animate-spin mx-auto mb-2" />
              <p className="text-gray-500">Loading widget keys...</p>
            </div>
          ) : keys.length === 0 ? (
            <div className="p-8 text-center text-gray-500">
              <Key className="w-12 h-12 mx-auto mb-4 text-gray-300" />
              <p className="mb-4">No widget keys created yet</p>
              <button onClick={handleCreateKey} className="btn-primary">
                <Plus className="w-4 h-4 mr-2" />
                Create Your First Key
              </button>
            </div>
          ) : (
            keys.map(key => (
              <div key={key.id} className="p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <h4 className="font-medium text-gray-900">{key.name}</h4>
                    {key.is_active ? (
                      <span className="badge-success">Active</span>
                    ) : (
                      <span className="badge-warning">Inactive</span>
                    )}
                    {selectedKey?.id === key.id && (
                      <span className="badge-primary">Selected</span>
                    )}
                  </div>

                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-sm text-gray-600 mb-2">
                    <div className="flex items-center gap-2">
                      <Key className="w-4 h-4" />
                      <span className="font-mono text-xs bg-gray-100 px-2 py-0.5 rounded">
                        {key.public_key}
                      </span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Shield className="w-4 h-4" />
                      <span>Rate: {key.rate_limit_per_minute}/min</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Globe className="w-4 h-4" />
                      <span>Origins: {key.allowed_origins.length > 30 ? key.allowed_origins.slice(0, 30) + '...' : key.allowed_origins}</span>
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
                    onClick={() => handleKeySelect(key)}
                    disabled={selectedKey?.id === key.id}
                    className={clsx(
                      'btn-secondary text-sm',
                      selectedKey?.id === key.id && 'bg-primary-50 text-primary-700 border-primary-300'
                    )}
                  >
                    {selectedKey?.id === key.id ? (
                      <>
                        <Check className="w-4 h-4 mr-2" />
                        Selected
                      </>
                    ) : (
                      'Select'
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
          )}
        </div>
      </div>

      {/* Embed Code */}
      <div className="card mb-6">
        <div className="p-4 border-b border-gray-200 flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
            <Code className="w-5 h-5 text-primary-600" />
            Embed Code
          </h3>
          {embedCode && (
            <button
              onClick={() => copyToClipboard(embedCode)}
              className={clsx(
                'btn-secondary text-sm',
                copiedCode === embedCode && 'bg-green-100 text-green-700 border-green-300'
              )}
            >
              {copiedCode === embedCode ? (
                <span>
                  <Check className="w-4 h-4 mr-2" />
                  Copied!
                </span>
              ) : (
                <span>
                  <Copy className="w-4 h-4 mr-2" />
                  Copy
                </span>
              )}
            </button>
          )}
        </div>

        {embedCode ? (
          <div className="relative p-4">
            <pre className="bg-gray-900 text-gray-100 p-4 rounded-lg overflow-x-auto text-sm">
              <code>{embedCode}</code>
            </pre>
            {copiedCode === embedCode && (
              <div className="absolute top-2 right-2 bg-green-600 text-white px-2 py-1 rounded text-xs">
                Copied to clipboard!
              </div>
            )}
          </div>
        ) : (
          <div className="p-8 text-center text-gray-500">
            <Key className="w-12 h-12 mx-auto mb-4 text-gray-300" />
            <p>Select a widget key to generate embed code</p>
          </div>
        )}
      </div>

      {/* Domain Allowlist */}
      <div className="card mb-6">
        <div className="p-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
            <Shield className="w-5 h-5 text-primary-600" />
            Allowed Domains
          </h3>
        </div>
        <div className="p-4">
          <p className="text-sm text-gray-500 mb-4">
            Specify which domains are allowed to embed this widget. Use <code className="bg-gray-100 px-1.5 py-0.5 rounded">*</code> to allow all domains, or list specific domains (one per line or comma-separated).
          </p>

          <div className="flex gap-2 mb-4">
            <input
              type="text"
              value={domainInput}
              onChange={(e) => setDomainInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && (e.preventDefault(), handleDomainAdd())}
              className="input flex-1"
              placeholder="example.com or https://app.example.com"
            />
            <button onClick={handleDomainAdd} className="btn-secondary">
              <Plus className="w-4 h-4 mr-1" />
              Add
            </button>
          </div>

          {allowedDomains.split(',').map(d => d.trim()).filter(Boolean).map((domain, index) => (
            <span key={index} className="inline-flex items-center gap-1 badge bg-gray-100 text-gray-700 mr-2 mb-2">
              {domain}
              <button
                onClick={() => handleDomainRemove(domain)}
                className="hover:bg-gray-200 rounded-full p-0.5"
              >
                <X className="w-3 h-3" />
              </button>
            </span>
          ))}

          {allowedDomains.split(',').map(d => d.trim()).filter(Boolean).length === 0 && (
            <p className="text-sm text-gray-500">No domains configured (using widget key's allowed origins)</p>
          )}
        </div>
      </div>

      {/* Widget Preview */}
      <div className="card">
        <div className="p-4 border-b border-gray-200 flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
            <Eye className="w-5 h-5 text-primary-600" />
            Widget Preview
          </h3>
        </div>
        <div className="p-4">
          {widgetConfig && selectedKey ? (
            <div className="relative">
              <WidgetPreview config={widgetConfig} />
              <div className="mt-4 p-4 bg-gray-50 rounded-lg">
                <h4 className="font-medium text-gray-900 mb-2">Widget Configuration</h4>
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <p className="text-gray-500">Primary Color</p>
                    <div className="flex items-center gap-2">
                      <div className="w-6 h-6 rounded border border-gray-300" style={{ backgroundColor: widgetConfig.widget_primary_color }} />
                      <span className="font-mono">{widgetConfig.widget_primary_color}</span>
                    </div>
                  </div>
                  <div>
                    <p className="text-gray-500">Position</p>
                    <p className="capitalize">{widgetConfig.widget_position.replace('-', ' ')}</p>
                  </div>
                  <div>
                    <p className="text-gray-500">Theme</p>
                    <p className="capitalize">{widgetConfig.widget_theme}</p>
                  </div>
                  <div>
                    <p className="text-gray-500">Title</p>
                    <p>{widgetConfig.widget_title}</p>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div className="text-center py-8 text-gray-500">
              <Eye className="w-12 h-12 mx-auto mb-4 text-gray-300" />
              <p>Select a widget key to see preview</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

// Widget Preview Component
const WidgetPreview: React.FC<{ config: WidgetConfig }> = ({ config }) => {
  return (
    <div className="fixed bottom-4 right-4 w-80 bg-white rounded-xl shadow-xl border border-gray-200 overflow-hidden" style={{
      position: 'relative',
      bottom: 0,
      right: 0,
      maxWidth: '100%'
    }}>
      <div
        className="px-4 py-3 flex items-center justify-between"
        style={{ backgroundColor: config.widget_primary_color }}
      >
        <span className="text-white font-medium">{config.widget_title}</span>
        <button className="text-white/80 hover:text-white p-1">
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>
      <div className="p-4">
        <p className="text-gray-600 text-sm">{config.widget_welcome_message}</p>
      </div>
      <div className="px-4 py-3 border-t border-gray-200 bg-gray-50">
        <button
          className="w-full px-4 py-2 text-sm font-medium rounded-lg text-white"
          style={{ backgroundColor: config.widget_primary_color }}
        >
          Start Chat
        </button>
      </div>
    </div>
  );
};