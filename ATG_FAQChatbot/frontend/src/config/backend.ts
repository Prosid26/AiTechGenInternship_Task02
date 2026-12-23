/**
 * Central backend URL configuration.
 *
 * In development, Vite proxies /api and /widget to localhost:8000
 * In production, this should point to the deployed API URL
 */

// Get API URL from environment or use default
const getApiUrl = (): string => {
  // Vite exposes env vars prefixed with VITE_
  if (import.meta.env.VITE_API_URL) {
    return import.meta.env.VITE_API_URL;
  }

  // Development default (proxied through Vite)
  if (import.meta.env.DEV) {
    return '';
  }

  // Production fallback
  return 'https://citefaq-api.onrender.com';
};

export const API_BASE_URL = getApiUrl();

export const API_ENDPOINTS = {
  auth: {
    register: '/api/v1/auth/register',
    login: '/api/v1/auth/login',
    me: '/api/v1/auth/me',
    refresh: '/api/v1/auth/refresh',
    logout: '/api/v1/auth/logout',
    logoutAll: '/api/v1/auth/logout-all',
    passwordResetRequest: '/api/v1/auth/password-reset/request',
    passwordResetConfirm: '/api/v1/auth/password-reset/confirm',
    passwordResetVerify: '/api/v1/auth/password-reset/verify-token',
    adminLogin: '/api/v1/auth/admin-login',
  },
  workspaces: {
    list: '/api/v1/workspaces',
    create: '/api/v1/workspaces',
    get: (id: number) => `/api/v1/workspaces/${id}`,
    update: (id: number) => `/api/v1/workspaces/${id}`,
    delete: (id: number) => `/api/v1/workspaces/${id}`,
  },
  faqs: {
    list: (workspaceId: number) => `/api/v1/workspaces/${workspaceId}/faqs`,
    create: (workspaceId: number) => `/api/v1/workspaces/${workspaceId}/faqs`,
    bulkCreate: (workspaceId: number) => `/api/v1/workspaces/${workspaceId}/faqs/bulk`,
    get: (workspaceId: number, id: number) => `/api/v1/workspaces/${workspaceId}/faqs/${id}`,
    update: (workspaceId: number, id: number) => `/api/v1/workspaces/${workspaceId}/faqs/${id}`,
    delete: (workspaceId: number, id: number) => `/api/v1/workspaces/${workspaceId}/faqs/${id}`,
  },
  chat: {
    send: (workspaceId: number) => `/api/v1/workspaces/${workspaceId}/chat`,
    history: (workspaceId: number) => `/api/v1/workspaces/${workspaceId}/chat/history`,
    session: (workspaceId: number, sessionId: number) => `/api/v1/workspaces/${workspaceId}/chat/sessions/${sessionId}`,
    deleteSession: (workspaceId: number, sessionId: number) => `/api/v1/workspaces/${workspaceId}/chat/sessions/${sessionId}`,
  },
  widget: {
    config: (publicKey: string) => `/api/v1/widget/config/${publicKey}`,
    chat: '/api/v1/widget/chat',
    keys: {
      list: (workspaceId: number) => `/api/v1/widget/keys?workspace_id=${workspaceId}`,
      create: (workspaceId: number) => `/api/v1/widget/keys?workspace_id=${workspaceId}`,
      delete: (workspaceId: number, keyId: number) => `/api/v1/widget/keys/${keyId}?workspace_id=${workspaceId}`,
    },
  },
  // Ingestion endpoints
  ingestion: {
    csv: (chatbotId: number) => `/api/v1/ingestion/chatbots/${chatbotId}/csv`,
    file: (chatbotId: number) => `/api/v1/ingestion/chatbots/${chatbotId}/file`,
    crawl: (chatbotId: number) => `/api/v1/ingestion/chatbots/${chatbotId}/crawl`,
    jobs: (chatbotId: number) => `/api/v1/ingestion/chatbots/${chatbotId}/jobs`,
    job: (chatbotId: number, jobId: number) => `/api/v1/ingestion/chatbots/${chatbotId}/jobs/${jobId}`,
    review: {
      list: (chatbotId: number) => `/api/v1/ingestion/chatbots/${chatbotId}/review`,
      decide: (chatbotId: number, itemId: number) => `/api/v1/ingestion/chatbots/${chatbotId}/review/${itemId}`,
    },
  },
  // Feedback endpoints
  feedback: {
    list: (chatbotId: number) => `/api/v1/feedback/chatbots/${chatbotId}`,
    summary: (chatbotId: number) => `/api/v1/feedback/chatbots/${chatbotId}/summary`,
    submit: (chatbotId: number) => `/api/v1/feedback/chatbots/${chatbotId}`,
    widgetSubmit: (chatbotId: number) => `/api/v1/feedback/widget/chatbots/${chatbotId}`,
  },
  // Handoff endpoints
  handoffs: {
    list: (chatbotId: number) => `/api/v1/handoffs/chatbots/${chatbotId}`,
    orgList: (orgId: number) => `/api/v1/handoffs/organizations/${orgId}`,
    create: (chatbotId: number) => `/api/v1/handoffs/chatbots/${chatbotId}`,
    widgetCreate: (chatbotId: number) => `/api/v1/handoffs/widget/chatbots/${chatbotId}`,
    get: (handoffId: number) => `/api/v1/handoffs/${handoffId}`,
    update: (handoffId: number) => `/api/v1/handoffs/${handoffId}`,
    assign: (handoffId: number) => `/api/v1/handoffs/${handoffId}/assign`,
    resolve: (handoffId: number) => `/api/v1/handoffs/${handoffId}/resolve`,
  },
  // Analytics endpoints
  analytics: {
    orgSummary: (orgId: number) => `/api/v1/analytics/organizations/${orgId}/summary`,
    orgTimeseries: (orgId: number) => `/api/v1/analytics/organizations/${orgId}/timeseries`,
    chatbotSummary: (chatbotId: number) => `/api/v1/analytics/chatbots/${chatbotId}/summary`,
    events: (orgId: number) => `/api/v1/analytics/organizations/${orgId}/events`,
  },
  // API Keys endpoints (organization-level)
  apiKeys: {
    list: (orgId: number) => `/api/v1/api-keys/organizations/${orgId}`,
    create: (orgId: number) => `/api/v1/api-keys/organizations/${orgId}`,
    get: (orgId: number, keyId: number) => `/api/v1/api-keys/organizations/${orgId}/${keyId}`,
    update: (orgId: number, keyId: number) => `/api/v1/api-keys/organizations/${orgId}/${keyId}`,
    revoke: (orgId: number, keyId: number) => `/api/v1/api-keys/organizations/${orgId}/${keyId}/revoke`,
    delete: (orgId: number, keyId: number) => `/api/v1/api-keys/organizations/${orgId}/${keyId}`,
  },
  // Webhook endpoints
  webhooks: {
    list: (orgId: number) => `/api/v1/webhooks/organizations/${orgId}`,
    create: (orgId: number) => `/api/v1/webhooks/organizations/${orgId}`,
    get: (orgId: number, webhookId: number) => `/api/v1/webhooks/organizations/${orgId}/${webhookId}`,
    update: (orgId: number, webhookId: number) => `/api/v1/webhooks/organizations/${orgId}/${webhookId}`,
    test: (orgId: number, webhookId: number) => `/api/v1/webhooks/organizations/${orgId}/${webhookId}/test`,
    deliveries: (orgId: number, webhookId: number) => `/api/v1/webhooks/organizations/${orgId}/${webhookId}/deliveries`,
    delete: (orgId: number, webhookId: number) => `/api/v1/webhooks/organizations/${orgId}/${webhookId}`,
  },
  // Chatbot endpoints (organization-level)
  chatbots: {
    list: (orgId: number) => `/api/v1/chatbots?organization_id=${orgId}`,
    create: (orgId: number) => `/api/v1/chatbots?organization_id=${orgId}`,
    get: (chatbotId: number) => `/api/v1/chatbots/${chatbotId}`,
    update: (chatbotId: number) => `/api/v1/chatbots/${chatbotId}`,
    delete: (chatbotId: number) => `/api/v1/chatbots/${chatbotId}`,
    widgetKeys: {
      list: (chatbotId: number) => `/api/v1/chatbots/${chatbotId}/widget-keys`,
      create: (chatbotId: number) => `/api/v1/chatbots/${chatbotId}/widget-keys`,
      delete: (chatbotId: number, keyId: number) => `/api/v1/chatbots/${chatbotId}/widget-keys/${keyId}`,
    },
  },
  health: '/health',
  detailedHealth: '/api/v1/health',
};

// Helper to build full URL
export const buildUrl = (endpoint: string): string => {
  return `${API_BASE_URL}${endpoint}`;
};

// Check if we're in development mode
export const isDevelopment = import.meta.env.DEV;