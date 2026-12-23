/**
 * Main App component with routing.
 */
import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './hooks/useAuth';
import { Layout } from './components/Layout';
import { Login } from './pages/Login';
import { Register } from './pages/Register';
import { Dashboard } from './pages/Dashboard';
import { WorkspaceDetail } from './pages/WorkspaceDetail';
import { FAQManagement } from './pages/FAQManagement';
import { Settings } from './pages/Settings';
import { PasswordResetRequest } from './pages/PasswordResetRequest';
import { PasswordResetConfirm } from './pages/PasswordResetConfirm';
import { AdminLogin } from './pages/AdminLogin';
import { IngestionReviewPage } from './pages/IngestionReview';
import { AnalyticsPage } from './pages/Analytics';
import { HandoffTicketsPage } from './pages/HandoffTickets';
import { APIKeysPage } from './pages/APIKeys';
import { WebhooksPage } from './pages/Webhooks';
import { ChatPlaygroundPage } from './pages/ChatPlayground';
import { WidgetEmbedPage } from './pages/WidgetEmbed';

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" />
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return <>{children}</>;
};

const PublicRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" />
      </div>
    );
  }

  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  return <>{children}</>;
};

const App: React.FC = () => {
  return (
    <Routes>
      {/* Public routes */}
      <Route path="/login" element={
        <PublicRoute>
          <Login />
        </PublicRoute>
      } />
      <Route path="/register" element={
        <PublicRoute>
          <Register />
        </PublicRoute>
      } />
      <Route path="/password-reset" element={
        <PublicRoute>
          <PasswordResetRequest />
        </PublicRoute>
      } />
      <Route path="/password-reset/confirm" element={
        <PublicRoute>
          <PasswordResetConfirm />
        </PublicRoute>
      } />
      <Route path="/admin/login" element={
        <PublicRoute>
          <AdminLogin />
        </PublicRoute>
      } />

      {/* Protected routes with layout */}
      <Route element={
        <ProtectedRoute>
          <Layout />
        </ProtectedRoute>
      }>
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/workspaces/:id" element={<WorkspaceDetail />} />
        <Route path="/workspaces/:id/faqs" element={<FAQManagement />} />
        <Route path="/workspaces/:id/chat" element={<Dashboard />} />
        <Route path="/workspaces/:id/ingestion" element={<IngestionReviewPage />} />
        <Route path="/workspaces/:id/analytics" element={<AnalyticsPage />} />
        <Route path="/workspaces/:id/handoffs" element={<HandoffTicketsPage />} />
        <Route path="/workspaces/:id/api-keys" element={<APIKeysPage />} />
        <Route path="/workspaces/:id/webhooks" element={<WebhooksPage />} />
        <Route path="/workspaces/:id/playground" element={<ChatPlaygroundPage />} />
        <Route path="/workspaces/:id/widget" element={<WidgetEmbedPage />} />
        <Route path="/workspaces/:id/settings/*" element={<Settings />} />
      </Route>

      {/* Redirect root to dashboard or login */}
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
};

export default App;