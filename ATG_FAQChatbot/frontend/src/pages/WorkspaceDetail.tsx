/**
 * Workspace detail page.
 */
import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useWorkspaces } from '../hooks/useWorkspaces';
import { ArrowLeft, Edit, Trash2, Users, Key, Palette, Loader2, BookOpen, Bot } from 'lucide-react';
import { Link } from 'react-router-dom';
import { clsx } from 'clsx';

export const WorkspaceDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { currentWorkspace, fetchWorkspace, updateWorkspace, deleteWorkspace, workspaces } = useWorkspaces();
  const [isDeleting, setIsDeleting] = useState(false);

  React.useEffect(() => {
    if (id) {
      fetchWorkspace(parseInt(id));
    }
  }, [id, fetchWorkspace]);

  const handleDelete = async () => {
    if (!id || !confirm('Are you sure you want to delete this workspace? This cannot be undone.')) return;

    setIsDeleting(true);
    try {
      await deleteWorkspace(parseInt(id));
      navigate('/dashboard');
    } catch (err) {
      console.error('Failed to delete workspace:', err);
    } finally {
      setIsDeleting(false);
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
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <button
          onClick={() => navigate('/dashboard')}
          className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
        >
          <ArrowLeft className="w-5 h-5" />
        </button>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{currentWorkspace.name}</h1>
          <p className="text-gray-500">{currentWorkspace.description || 'No description'}</p>
        </div>
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="flex gap-8" aria-label="Workspace sections">
          <Link
            to={`/workspaces/${currentWorkspace.id}`}
            className="pb-4 border-b-2 border-primary-600 text-primary-600 font-medium"
          >
            Overview
          </Link>
          <Link
            to={`/workspaces/${currentWorkspace.id}/faqs`}
            className="pb-4 border-b-2 border-transparent text-gray-500 hover:text-gray-700 font-medium"
          >
            FAQs
          </Link>
          <Link
            to={`/workspaces/${currentWorkspace.id}/chat`}
            className="pb-4 border-b-2 border-transparent text-gray-500 hover:text-gray-700 font-medium"
          >
            Chat
          </Link>
          <Link
            to={`/workspaces/${currentWorkspace.id}/settings`}
            className="pb-4 border-b-2 border-transparent text-gray-500 hover:text-gray-700 font-medium"
          >
            Settings
          </Link>
        </nav>
      </div>

      {/* Overview Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Info */}
        <div className="lg:col-span-2 space-y-6">
          {/* Basic Info */}
          <div className="card p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Basic Information</h2>
            <dl className="space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <dt className="text-sm text-gray-500">Slug</dt>
                  <dd className="font-mono text-sm text-gray-900 mt-1">{currentWorkspace.slug}</dd>
                </div>
                <div>
                  <dt className="text-sm text-gray-500">Status</dt>
                  <dd className="mt-1">
                    <span className={clsx(
                      'badge',
                      currentWorkspace.is_active ? 'badge-success' : 'badge-warning'
                    )}>
                      {currentWorkspace.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </dd>
                </div>
              </div>
              <div>
                <dt className="text-sm text-gray-500">Created</dt>
                <dd className="text-sm text-gray-900 mt-1">
                  {new Date(currentWorkspace.created_at).toLocaleString()}
                </dd>
              </div>
              <div>
                <dt className="text-sm text-gray-500">Last Updated</dt>
                <dd className="text-sm text-gray-900 mt-1">
                  {new Date(currentWorkspace.updated_at).toLocaleString()}
                </dd>
              </div>
            </dl>
          </div>

          {/* Widget Settings Preview */}
          <div className="card p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <Palette className="w-5 h-5 text-primary-600" />
              Widget Appearance
            </h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <dt className="text-sm text-gray-500">Primary Color</dt>
                <dd className="flex items-center gap-3 mt-1">
                  <div
                    className="w-8 h-8 rounded border border-gray-300"
                    style={{ backgroundColor: currentWorkspace.widget_primary_color }}
                  />
                  <span className="font-mono text-sm">{currentWorkspace.widget_primary_color}</span>
                </dd>
              </div>
              <div>
                <dt className="text-sm text-gray-500">Position</dt>
                <dd className="mt-1 capitalize">{currentWorkspace.widget_position.replace('-', ' ')}</dd>
              </div>
              <div>
                <dt className="text-sm text-gray-500">Theme</dt>
                <dd className="mt-1 capitalize">{currentWorkspace.widget_theme}</dd>
              </div>
              <div>
                <dt className="text-sm text-gray-500">Title</dt>
                <dd className="mt-1">{currentWorkspace.widget_title}</dd>
              </div>
              <div className="sm:col-span-2">
                <dt className="text-sm text-gray-500">Welcome Message</dt>
                <dd className="mt-1 text-gray-900">{currentWorkspace.widget_welcome_message}</dd>
              </div>
            </div>
          </div>
        </div>

        {/* Sidebar Actions */}
        <div className="space-y-4">
          <Link
            to={`/workspaces/${currentWorkspace.id}/faqs`}
            className="card p-4 hover:shadow-md transition-shadow"
          >
            <div className="flex items-center gap-3">
              <div className="p-2 bg-blue-100 rounded-lg">
                <BookOpen className="w-5 h-5 text-blue-600" />
              </div>
              <div>
                <p className="font-medium text-gray-900">Manage FAQs</p>
                <p className="text-sm text-gray-500">{currentWorkspace.faq_count} FAQs</p>
              </div>
            </div>
          </Link>

          <Link
            to={`/workspaces/${currentWorkspace.id}/chat`}
            className="card p-4 hover:shadow-md transition-shadow"
          >
            <div className="flex items-center gap-3">
              <div className="p-2 bg-green-100 rounded-lg">
                <Bot className="w-5 h-5 text-green-600" />
              </div>
              <div>
                <p className="font-medium text-gray-900">Test Chat</p>
                <p className="text-sm text-gray-500">Try the chatbot</p>
              </div>
            </div>
          </Link>

          <Link
            to={`/workspaces/${currentWorkspace.id}/settings`}
            className="card p-4 hover:shadow-md transition-shadow"
          >
            <div className="flex items-center gap-3">
              <div className="p-2 bg-purple-100 rounded-lg">
                <Key className="w-5 h-5 text-purple-600" />
              </div>
              <div>
                <p className="font-medium text-gray-900">Widget Keys</p>
                <p className="text-sm text-gray-500">{currentWorkspace.widget_key_count} keys</p>
              </div>
            </div>
          </Link>

          <Link
            to={`/workspaces/${currentWorkspace.id}/settings/appearance`}
            className="card p-4 hover:shadow-md transition-shadow"
          >
            <div className="flex items-center gap-3">
              <div className="p-2 bg-pink-100 rounded-lg">
                <Palette className="w-5 h-5 text-pink-600" />
              </div>
              <div>
                <p className="font-medium text-gray-900">Appearance</p>
                <p className="text-sm text-gray-500">Customize widget</p>
              </div>
            </div>
          </Link>

          <Link
            to={`/workspaces/${currentWorkspace.id}/settings/members`}
            className="card p-4 hover:shadow-md transition-shadow"
          >
            <div className="flex items-center gap-3">
              <div className="p-2 bg-orange-100 rounded-lg">
                <Users className="w-5 h-5 text-orange-600" />
              </div>
              <div>
                <p className="font-medium text-gray-900">Members</p>
                <p className="text-sm text-gray-500">Manage access</p>
              </div>
            </div>
          </Link>

          {/* Danger Zone */}
          <div className="card p-4 border-red-200">
            <h3 className="text-sm font-medium text-red-700 mb-3 flex items-center gap-2">
              <Trash2 className="w-4 h-4" />
              Danger Zone
            </h3>
            <button
              onClick={handleDelete}
              disabled={isDeleting}
              className="w-full btn-danger text-sm"
            >
              {isDeleting ? 'Deleting...' : 'Delete Workspace'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};