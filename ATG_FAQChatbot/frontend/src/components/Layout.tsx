/**
 * Main layout component with sidebar navigation.
 */
import React, { useState } from 'react';
import { Outlet, NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { useWorkspaces } from '../hooks/useWorkspaces';
import {
  LayoutDashboard,
  Bot,
  BookOpen,
  Settings,
  LogOut,
  Menu,
  X,
  ChevronRight,
  Plus,
  Database,
  BarChart2,
  LifeBuoy,
  Key,
  Webhook,
  Monitor,
  Globe,
} from 'lucide-react';
import { clsx } from 'clsx';

export const Layout: React.FC = () => {
  const { user, logout, isAuthenticated } = useAuth();
  const { workspaces, fetchWorkspaces, currentWorkspace, fetchWorkspace } = useWorkspaces();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [showWorkspaceSwitcher, setShowWorkspaceSwitcher] = useState(false);

  React.useEffect(() => {
    if (isAuthenticated) {
      fetchWorkspaces();
    }
  }, [isAuthenticated, fetchWorkspaces]);

  const handleWorkspaceSelect = async (workspaceId: number) => {
    await fetchWorkspace(workspaceId);
    setShowWorkspaceSwitcher(false);
    setSidebarOpen(false);
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const navigation = [
    { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
    { name: 'Chat', href: '/chat', icon: Bot },
    { name: 'FAQs', href: '/faqs', icon: BookOpen },
    { name: 'Playground', href: '/playground', icon: Monitor },
    { name: 'Ingestion', href: '/ingestion', icon: Database },
    { name: 'Analytics', href: '/analytics', icon: BarChart2 },
    { name: 'Handoffs', href: '/handoffs', icon: LifeBuoy },
    { name: 'API Keys', href: '/api-keys', icon: Key },
    { name: 'Webhooks', href: '/webhooks', icon: Webhook },
    { name: 'Widget', href: '/widget', icon: Globe },
    { name: 'Settings', href: '/settings', icon: Settings },
  ];

  if (!isAuthenticated) {
    return <Outlet />;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Mobile sidebar backdrop */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/50 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={clsx(
          'fixed top-0 left-0 z-50 h-full w-64 bg-white border-r border-gray-200 transition-transform duration-300 lg:translate-x-0',
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        )}
      >
        <div className="flex flex-col h-full">
          {/* Header */}
          <div className="flex items-center justify-between p-4 border-b border-gray-200">
            <h1 className="text-xl font-bold text-primary-600">CiteFAQ</h1>
            <button
              className="lg:hidden p-2 text-gray-500 hover:text-gray-700"
              onClick={() => setSidebarOpen(false)}
            >
              <X size={24} />
            </button>
          </div>

          {/* Workspace Switcher */}
          <div className="p-4 border-b border-gray-200">
            <button
              className="w-full flex items-center justify-between px-3 py-2 text-sm text-gray-700 bg-gray-50 rounded-lg hover:bg-gray-100"
              onClick={() => setShowWorkspaceSwitcher(!showWorkspaceSwitcher)}
            >
              <span className="truncate">
                {currentWorkspace?.name || 'Select workspace'}
              </span>
              <ChevronRight size={16} className={clsx('transition-transform', showWorkspaceSwitcher && 'rotate-90')} />
            </button>

            {showWorkspaceSwitcher && (
              <div className="mt-2 max-h-48 overflow-y-auto">
                {workspaces.map((ws) => (
                  <button
                    key={ws.id}
                    onClick={() => handleWorkspaceSelect(ws.id)}
                    className={clsx(
                      'w-full text-left px-3 py-2 text-sm rounded-lg transition-colors',
                      currentWorkspace?.id === ws.id
                        ? 'bg-primary-50 text-primary-700'
                        : 'text-gray-700 hover:bg-gray-50'
                    )}
                  >
                    {ws.name}
                  </button>
                ))}
                <button
                  onClick={() => navigate('/settings')}
                  className="w-full flex items-center gap-2 px-3 py-2 text-sm text-primary-600 hover:bg-primary-50 rounded-lg mt-2"
                >
                  <Plus size={16} />
                  New Workspace
                </button>
              </div>
            )}
          </div>

          {/* Navigation */}
          <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
            {navigation.map((item) => (
              <NavLink
                key={item.name}
                to={item.href}
                className={({ isActive }) =>
                  clsx(
                    'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
                    isActive
                      ? 'bg-primary-50 text-primary-700'
                      : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                  )
                }
                onClick={() => setSidebarOpen(false)}
              >
                <item.icon size={20} />
                {item.name}
              </NavLink>
            ))}
          </nav>

          {/* User menu */}
          <div className="p-4 border-t border-gray-200">
            <div className="flex items-center gap-3 px-3 py-2">
              <div className="w-8 h-8 rounded-full bg-primary-100 flex items-center justify-center">
                <span className="text-sm font-medium text-primary-700">
                  {user?.full_name?.[0] || user?.email?.[0]?.toUpperCase() || 'U'}
                </span>
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-gray-900 truncate">{user?.full_name || 'User'}</p>
                <p className="text-xs text-gray-500 truncate">{user?.email}</p>
              </div>
            </div>
            <button
              onClick={handleLogout}
              className="w-full flex items-center gap-3 px-3 py-2 text-sm text-gray-600 hover:bg-gray-50 hover:text-gray-900 rounded-lg mt-2"
            >
              <LogOut size={20} />
              Sign Out
            </button>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <div className="lg:pl-64">
        {/* Top bar */}
        <header className="sticky top-0 z-30 bg-white border-b border-gray-200">
          <div className="flex items-center justify-between px-4 py-3 lg:px-6">
            <button
              className="lg:hidden p-2 text-gray-500 hover:text-gray-700"
              onClick={() => setSidebarOpen(true)}
            >
              <Menu size={24} />
            </button>

            <div className="flex-1 lg:flex-none">
              <h2 className="text-lg font-semibold text-gray-900">
                {currentWorkspace?.name || 'Welcome to CiteFAQ'}
              </h2>
            </div>
          </div>
        </header>

        {/* Page content */}
        <main className="p-4 lg:p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
};