/**
 * Dashboard page with chat interface and workspace overview.
 */
import React from 'react';
import { useWorkspaces } from '../hooks/useWorkspaces';
import { ChatInterface } from '../components/ChatInterface';
import { LayoutDashboard, Bot, BookOpen, Settings, Users, Plus, TrendingUp } from 'lucide-react';
import { Link } from 'react-router-dom';
import { clsx } from 'clsx';

export const Dashboard: React.FC = () => {
  const { currentWorkspace, fetchWorkspaces } = useWorkspaces();

  const stats = [
    {
      name: 'FAQs',
      value: currentWorkspace?.faq_count || 0,
      icon: BookOpen,
      color: 'text-blue-600 bg-blue-100',
      href: '/faqs',
    },
    {
      name: 'Chat Sessions',
      value: currentWorkspace?.chat_session_count || 0,
      icon: Bot,
      color: 'text-green-600 bg-green-100',
      href: '/chat',
    },
    {
      name: 'Widget Keys',
      value: currentWorkspace?.widget_key_count || 0,
      icon: Settings,
      color: 'text-purple-600 bg-purple-100',
      href: '/settings',
    },
  ];

  if (!currentWorkspace) {
    return (
      <div className="text-center p-12">
        <LayoutDashboard className="w-16 h-16 mx-auto mb-4 text-gray-300" />
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Welcome to CiteFAQ</h2>
        <p className="text-gray-500 mb-6 max-w-md mx-auto">
          Select a workspace from the sidebar or create a new one to get started with your AI-powered FAQ chatbot.
        </p>
        <Link to="/settings" className="btn-primary inline-flex items-center gap-2">
          <Plus className="w-4 h-4" />
          Create Workspace
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Workspace Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{currentWorkspace.name}</h1>
          <p className="text-gray-500 mt-1">{currentWorkspace.description || 'No description provided'}</p>
        </div>
        <Link to="/faqs" className="btn-primary">
          <Plus className="w-4 h-4 mr-2" />
          Add FAQ
        </Link>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {stats.map((stat) => (
          <Link
            key={stat.name}
            to={stat.href}
            className="card p-6 hover:shadow-md transition-shadow"
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">{stat.name}</p>
                <p className="text-3xl font-bold text-gray-900 mt-1">{stat.value}</p>
              </div>
              <div className={clsx('p-3 rounded-xl', stat.color)}>
                <stat.icon className="w-6 h-6" />
              </div>
            </div>
          </Link>
        ))}
      </div>

      {/* Chat Interface */}
      <div className="h-[600px]">
        <ChatInterface workspaceId={currentWorkspace.id} />
      </div>
    </div>
  );
};