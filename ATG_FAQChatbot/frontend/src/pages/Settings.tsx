/**
 * Settings page with tabs for different settings sections.
 */
import React, { useState } from 'react';
import { useParams, useNavigate, Outlet } from 'react-router-dom';
import { useWorkspaces } from '../hooks/useWorkspaces';
import { Sidebar } from '../components/Sidebar';
import { WidgetSettings } from '../components/WidgetSettings';
import { ArrowLeft, Loader2 } from 'lucide-react';
import { Link } from 'react-router-dom';
import { clsx } from 'clsx';

const settingsTabs = [
  { name: 'General', href: 'general', icon: 'settings' },
  { name: 'Appearance', href: 'appearance', icon: 'palette' },
  { name: 'Widget Keys', href: 'keys', icon: 'key' },
  { name: 'Members', href: 'members', icon: 'users' },
];

export const Settings: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { currentWorkspace, fetchWorkspace, workspaces } = useWorkspaces();
  const [activeTab, setActiveTab] = useState('general');

  React.useEffect(() => {
    if (id) {
      fetchWorkspace(parseInt(id));
    }
  }, [id, fetchWorkspace]);

  const renderTabContent = () => {
    switch (activeTab) {
      case 'keys':
        return <WidgetSettings workspaceId={currentWorkspace?.id} />;
      case 'appearance':
        return <AppearanceSettings workspace={currentWorkspace} />;
      case 'members':
        return <MembersSettings workspace={currentWorkspace} />;
      case 'general':
      default:
        return <GeneralSettings workspace={currentWorkspace} />;
    }
  };

  if (!currentWorkspace) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="w-8 h-8 text-primary-600 animate-spin" />
      </div>
    );
  }

  return (
    <div className="h-full flex">
      {/* Sidebar */}
      <Sidebar />

      {/* Main Content */}
      <div className="flex-1 p-6 lg:p-8 overflow-y-auto">
        {/* Header */}
        <div className="flex items-center gap-4 mb-8">
          <button
            onClick={() => navigate(`/workspaces/${currentWorkspace.id}`)}
            className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
            <p className="text-gray-500">{currentWorkspace.name}</p>
          </div>
        </div>

        {/* Tabs */}
        <div className="border-b border-gray-200 mb-6">
          <nav className="flex gap-8" aria-label="Settings sections">
            {settingsTabs.map((tab) => (
              <button
                key={tab.name}
                onClick={() => setActiveTab(tab.href)}
                className={clsx(
                  'pb-4 border-b-2 font-medium text-sm transition-colors',
                  activeTab === tab.href
                    ? 'border-primary-600 text-primary-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                )}
              >
                {tab.name}
              </button>
            ))}
          </nav>
        </div>

        {/* Tab Content */}
        {renderTabContent()}
      </div>
    </div>
  );
};

// General Settings Component
const GeneralSettings: React.FC<{ workspace: any }> = ({ workspace }) => {
  const { updateWorkspace } = useWorkspaces();
  const [formData, setFormData] = useState({
    name: workspace.name,
    description: workspace.description || '',
    is_active: workspace.is_active,
  });
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await updateWorkspace(workspace.id, formData);
      setSaved(true);
      setTimeout(() => setSaved(false), 3000);
    } catch (err) {
      console.error('Failed to update workspace:', err);
    } finally {
      setSaving(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="max-w-2xl space-y-6">
      <div className="card p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-6">General Information</h2>

        <div>
          <label htmlFor="name" className="label">Workspace Name *</label>
          <input
            id="name"
            type="text"
            value={formData.name}
            onChange={(e) => setFormData((prev) => ({ ...prev, name: e.target.value }))}
            className="input"
            required
          />
        </div>

        <div>
          <label htmlFor="description" className="label">Description</label>
          <textarea
            id="description"
            value={formData.description}
            onChange={(e) => setFormData((prev) => ({ ...prev, description: e.target.value }))}
            className="input"
            rows={3}
            placeholder="Describe your workspace..."
          />
        </div>

        <div className="flex items-center gap-3">
          <input
            id="is_active"
            type="checkbox"
            checked={formData.is_active}
            onChange={(e) => setFormData((prev) => ({ ...prev, is_active: e.target.checked }))}
            className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
          />
          <label htmlFor="is_active" className="text-sm text-gray-700">
            Workspace is active
          </label>
        </div>

        <div className="flex justify-end pt-4 border-t border-gray-200">
          <button type="submit" disabled={saving} className="btn-primary">
            {saving ? 'Saving...' : saved ? 'Saved!' : 'Save Changes'}
          </button>
        </div>
      </div>
    </form>
  );
};

// Appearance Settings Component
const AppearanceSettings: React.FC<{ workspace: any }> = ({ workspace }) => {
  const { updateWorkspace } = useWorkspaces();
  const [formData, setFormData] = useState({
    widget_primary_color: workspace.widget_primary_color,
    widget_position: workspace.widget_position,
    widget_theme: workspace.widget_theme,
    widget_title: workspace.widget_title,
    widget_welcome_message: workspace.widget_welcome_message,
  });
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await updateWorkspace(workspace.id, formData);
      setSaved(true);
      setTimeout(() => setSaved(false), 3000);
    } catch (err) {
      console.error('Failed to update appearance:', err);
    } finally {
      setSaving(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="max-w-2xl space-y-6">
      <div className="card p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-6">Widget Appearance</h2>

        <div>
          <label htmlFor="widget_primary_color" className="label">Primary Color</label>
          <div className="flex items-center gap-4">
            <input
              id="widget_primary_color"
              type="color"
              value={formData.widget_primary_color}
              onChange={(e) => setFormData((prev) => ({ ...prev, widget_primary_color: e.target.value }))}
              className="w-12 h-12 rounded border border-gray-300 cursor-pointer"
            />
            <input
              type="text"
              value={formData.widget_primary_color}
              onChange={(e) => setFormData((prev) => ({ ...prev, widget_primary_color: e.target.value }))}
              className="input flex-1 font-mono"
              placeholder="#3B82F6"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label htmlFor="widget_position" className="label">Widget Position</label>
            <select
              id="widget_position"
              value={formData.widget_position}
              onChange={(e) => setFormData((prev) => ({ ...prev, widget_position: e.target.value }))}
              className="input"
            >
              <option value="bottom-right">Bottom Right</option>
              <option value="bottom-left">Bottom Left</option>
            </select>
          </div>

          <div>
            <label htmlFor="widget_theme" className="label">Theme</label>
            <select
              id="widget_theme"
              value={formData.widget_theme}
              onChange={(e) => setFormData((prev) => ({ ...prev, widget_theme: e.target.value }))}
              className="input"
            >
              <option value="auto">Auto (System)</option>
              <option value="light">Light</option>
              <option value="dark">Dark</option>
            </select>
          </div>
        </div>

        <div>
          <label htmlFor="widget_title" className="label">Widget Title</label>
          <input
            id="widget_title"
            type="text"
            value={formData.widget_title}
            onChange={(e) => setFormData((prev) => ({ ...prev, widget_title: e.target.value }))}
            className="input"
            placeholder="Chat with us"
          />
        </div>

        <div>
          <label htmlFor="widget_welcome_message" className="label">Welcome Message</label>
          <textarea
            id="widget_welcome_message"
            value={formData.widget_welcome_message}
            onChange={(e) => setFormData((prev) => ({ ...prev, widget_welcome_message: e.target.value }))}
            className="input"
            rows={2}
            placeholder="How can I help you today?"
          />
        </div>

        {/* Preview */}
        <div className="border-t border-gray-200 pt-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Preview</h3>
          <div className="relative">
            <WidgetPreview settings={formData} />
          </div>
        </div>

        <div className="flex justify-end pt-4 border-t border-gray-200">
          <button type="submit" disabled={saving} className="btn-primary">
            {saving ? 'Saving...' : saved ? 'Saved!' : 'Save Changes'}
          </button>
        </div>
      </div>
    </form>
  );
};

// Widget Preview Component
const WidgetPreview: React.FC<{ settings: any }> = ({ settings }) => {
  return (
    <div className="fixed bottom-4 right-4 w-80 bg-white rounded-xl shadow-xl border border-gray-200 overflow-hidden" style={{
      position: 'relative',
      bottom: 0,
      right: 0,
      maxWidth: '100%'
    }}>
      <div
        className="px-4 py-3 flex items-center justify-between"
        style={{ backgroundColor: settings.widget_primary_color }}
      >
        <span className="text-white font-medium">{settings.widget_title}</span>
        <button className="text-white/80 hover:text-white p-1">
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>
      <div className="p-4">
        <p className="text-gray-600 text-sm">{settings.widget_welcome_message}</p>
      </div>
      <div className="px-4 py-3 border-t border-gray-200 bg-gray-50">
        <button
          className="w-full px-4 py-2 text-sm font-medium rounded-lg text-white"
          style={{ backgroundColor: settings.widget_primary_color }}
        >
          Start Chat
        </button>
      </div>
    </div>
  );
};

// Members Settings Component (placeholder)
const MembersSettings: React.FC<{ workspace: any }> = ({ workspace }) => {
  return (
    <div className="max-w-2xl">
      <div className="card p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Team Members</h2>
        <div className="text-center py-12 text-gray-500">
          <svg className="w-12 h-12 mx-auto mb-4 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
          </svg>
          <p className="text-lg">Member management coming soon</p>
          <p className="text-sm mt-2">Invite team members to collaborate on this workspace</p>
        </div>
      </div>
    </div>
  );
};