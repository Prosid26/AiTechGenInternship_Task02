/**
 * API service for making HTTP requests to the backend.
 */
import axios, { AxiosInstance, AxiosError, InternalAxiosRequestConfig } from 'axios';
import { buildUrl, API_ENDPOINTS } from '../config/backend';
import type { ApiError } from '../types';

class ApiService {
  private client: AxiosInstance;
  private token: string | null = null;

  constructor() {
    this.client = axios.create({
      baseURL: buildUrl(''),
      headers: {
        'Content-Type': 'application/json',
      },
      withCredentials: false,
    });

    // Request interceptor to add auth token
    this.client.interceptors.request.use(
      (config: InternalAxiosRequestConfig) => {
        if (this.token && config.headers) {
          config.headers.Authorization = `Bearer ${this.token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError<ApiError>) => {
        if (error.response?.status === 401) {
          // Token expired or invalid
          this.clearToken();
          // Redirect to login if not already there
          if (window.location.pathname !== '/login') {
            window.location.href = '/login';
          }
        }
        return Promise.reject(error);
      }
    );
  }

  setToken(token: string | null) {
    this.token = token;
    if (token) {
      localStorage.setItem('auth_token', token);
    } else {
      localStorage.removeItem('auth_token');
    }
  }

  getToken(): string | null {
    if (!this.token) {
      this.token = localStorage.getItem('auth_token');
    }
    return this.token;
  }

  clearToken() {
    this.token = null;
    localStorage.removeItem('auth_token');
  }

  isAuthenticated(): boolean {
    return !!this.getToken();
  }

  // Generic request methods
  async get<T>(url: string, params?: Record<string, unknown>) {
    const response = await this.client.get<T>(url, { params });
    return response.data;
  }

  async post<T>(url: string, data?: unknown) {
    const response = await this.client.post<T>(url, data);
    return response.data;
  }

  async patch<T>(url: string, data?: unknown) {
    const response = await this.client.patch<T>(url, data);
    return response.data;
  }

  async delete<T>(url: string) {
    const response = await this.client.delete<T>(url);
    return response.data;
  }

  // Auth endpoints
  async register(data: { email: string; password: string; full_name?: string }) {
    return this.post<{ access_token: string; token_type: string }>(API_ENDPOINTS.auth.register, data);
  }

  async login(data: { email: string; password: string }) {
    return this.post<{ access_token: string; token_type: string }>(API_ENDPOINTS.auth.login, data);
  }

  async getMe() {
    return this.get<import('../types').User>(API_ENDPOINTS.auth.me);
  }

  // Workspace endpoints
  async listWorkspaces() {
    return this.get<import('../types').Workspace[]>(API_ENDPOINTS.workspaces.list);
  }

  async createWorkspace(data: import('../types').WorkspaceCreate) {
    return this.post<import('../types').Workspace>(API_ENDPOINTS.workspaces.create, data);
  }

  async getWorkspace(id: number) {
    return this.get<import('../types').WorkspaceDetail>(API_ENDPOINTS.workspaces.get(id));
  }

  async updateWorkspace(id: number, data: import('../types').WorkspaceUpdate) {
    return this.patch<import('../types').Workspace>(API_ENDPOINTS.workspaces.update(id), data);
  }

  async deleteWorkspace(id: number) {
    return this.delete<void>(API_ENDPOINTS.workspaces.delete(id));
  }

  // FAQ endpoints
  async listFaqs(workspaceId: number, params?: { category?: string; is_published?: boolean; skip?: number; limit?: number }) {
    return this.get<import('../types').FAQ[]>(API_ENDPOINTS.faqs.list(workspaceId), params);
  }

  async createFaq(workspaceId: number, data: import('../types').FAQCreate) {
    return this.post<import('../types').FAQ>(API_ENDPOINTS.faqs.create(workspaceId), data);
  }

  async bulkCreateFaqs(workspaceId: number, data: import('../types').FAQBulkCreate) {
    return this.post<import('../types').FAQ[]>(API_ENDPOINTS.faqs.bulkCreate(workspaceId), data);
  }

  async getFaq(workspaceId: number, id: number) {
    return this.get<import('../types').FAQ>(API_ENDPOINTS.faqs.get(workspaceId, id));
  }

  async updateFaq(workspaceId: number, id: number, data: import('../types').FAQUpdate) {
    return this.patch<import('../types').FAQ>(API_ENDPOINTS.faqs.update(workspaceId, id), data);
  }

  async deleteFaq(workspaceId: number, id: number) {
    return this.delete<void>(API_ENDPOINTS.faqs.delete(workspaceId, id));
  }

  // Chat endpoints
  async sendChatMessage(workspaceId: number, data: import('../types').ChatRequest) {
    return this.post<import('../types').ChatResponse>(API_ENDPOINTS.chat.send(workspaceId), data);
  }

  async getChatHistory(workspaceId: number, params?: { skip?: number; limit?: number }) {
    return this.get<import('../types').ChatSession[]>(API_ENDPOINTS.chat.history(workspaceId), params);
  }

  async getChatSession(workspaceId: number, sessionId: number) {
    return this.get<import('../types').ChatSession>(API_ENDPOINTS.chat.session(workspaceId, sessionId));
  }

  async deleteChatSession(workspaceId: number, sessionId: number) {
    return this.delete<void>(API_ENDPOINTS.chat.deleteSession(workspaceId, sessionId));
  }

  // Widget endpoints
  async getWidgetConfig(publicKey: string) {
    return this.get<import('../types').WidgetConfig>(API_ENDPOINTS.widget.config(publicKey));
  }

  async widgetChat(data: import('../types').WidgetChatRequest) {
    return this.post<import('../types').WidgetChatResponse>(API_ENDPOINTS.widget.chat, data);
  }

  async listWidgetKeys(workspaceId: number) {
    return this.get<import('../types').WidgetKey[]>(API_ENDPOINTS.widget.keys.list(workspaceId));
  }

  async createWidgetKey(workspaceId: number, data: import('../types').WidgetKeyCreate) {
    return this.post<import('../types').WidgetKey>(API_ENDPOINTS.widget.keys.create(workspaceId), data);
  }

  async deleteWidgetKey(workspaceId: number, keyId: number) {
    return this.delete<void>(API_ENDPOINTS.widget.keys.delete(workspaceId, keyId));
  }

  // Health endpoints
  async healthCheck() {
    return this.get<{ status: string; service: string; version: string }>(API_ENDPOINTS.health);
  }

  async detailedHealthCheck() {
    return this.get<{
      status: string;
      service: string;
      version: string;
      database: { status: string; error?: string };
      llm_provider: { configured: boolean; provider: string };
    }>(API_ENDPOINTS.detailedHealth);
  }

  // Auth extended endpoints
  async refreshToken() {
    return this.post<{ access_token: string; token_type: string }>(API_ENDPOINTS.auth.refresh);
  }

  async logout() {
    return this.post<void>(API_ENDPOINTS.auth.logout);
  }

  async logoutAll() {
    return this.post<void>(API_ENDPOINTS.auth.logoutAll);
  }

  async requestPasswordReset(email: string) {
    return this.post<{ message: string; reset_token?: string }>(API_ENDPOINTS.auth.passwordResetRequest, { email });
  }

  async confirmPasswordReset(token: string, newPassword: string) {
    return this.post<{ message: string }>(API_ENDPOINTS.auth.passwordResetConfirm, { token, new_password: newPassword });
  }

  async verifyResetToken(token: string) {
    return this.post<{ valid: boolean; email: string }>(API_ENDPOINTS.auth.passwordResetVerify, { token });
  }

  async adminLogin(adminKey: string) {
    return this.post<{ access_token: string; token_type: string }>(API_ENDPOINTS.auth.adminLogin, { admin_key: adminKey });
  }

  // Ingestion endpoints
  async ingestCSV(chatbotId: number, file: File, name: string) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('name', name);
    const response = await this.client.post<import('../types').IngestionResultResponse>(
      API_ENDPOINTS.ingestion.csv(chatbotId),
      formData,
      { headers: { 'Content-Type': 'multipart/form-data' } }
    );
    return response.data;
  }

  async ingestFile(chatbotId: number, file: File, name?: string) {
    const formData = new FormData();
    formData.append('file', file);
    if (name) formData.append('name', name);
    const response = await this.client.post<import('../types').IngestionResultResponse>(
      API_ENDPOINTS.ingestion.file(chatbotId),
      formData,
      { headers: { 'Content-Type': 'multipart/form-data' } }
    );
    return response.data;
  }

  async ingestWebCrawl(chatbotId: number, startUrl: string, maxPages?: number, name?: string) {
    const formData = new FormData();
    formData.append('start_url', startUrl);
    if (maxPages) formData.append('max_pages', maxPages.toString());
    if (name) formData.append('name', name);
    const response = await this.client.post<import('../types').IngestionResultResponse>(
      API_ENDPOINTS.ingestion.crawl(chatbotId),
      formData,
      { headers: { 'Content-Type': 'multipart/form-data' } }
    );
    return response.data;
  }

  async listIngestionJobs(chatbotId: number, params?: { status?: import('../types').IngestionStatus; skip?: number; limit?: number }) {
    return this.get<import('../types').IngestionJob[]>(API_ENDPOINTS.ingestion.jobs(chatbotId), params);
  }

  async getIngestionJob(chatbotId: number, jobId: number) {
    return this.get<import('../types').IngestionJob>(API_ENDPOINTS.ingestion.job(chatbotId, jobId));
  }

  async listReviewItems(chatbotId: number, params?: { status?: string; skip?: number; limit?: number }) {
    return this.get<import('../types').IngestionReviewItem[]>(API_ENDPOINTS.ingestion.review.list(chatbotId), params);
  }

  async decideReviewItem(chatbotId: number, itemId: number, decision: import('../types').IngestionReviewDecision) {
    return this.post<import('../types').IngestionReviewItem>(API_ENDPOINTS.ingestion.review.decide(chatbotId, itemId), decision);
  }

  // Feedback endpoints
  async listFeedback(chatbotId: number, params?: { feedback_type?: import('../types').FeedbackType; skip?: number; limit?: number }) {
    return this.get<import('../types').Feedback[]>(API_ENDPOINTS.feedback.list(chatbotId), params);
  }

  async getFeedbackSummary(chatbotId: number, days?: number) {
    return this.get<import('../types').FeedbackSummary>(API_ENDPOINTS.feedback.summary(chatbotId), { days });
  }

  async submitFeedback(chatbotId: number, data: { feedback_type: import('../types').FeedbackType; comment?: string; message_id?: number; question?: string; answer?: string; citations?: Record<string, unknown>[] }) {
    return this.post<import('../types').Feedback>(API_ENDPOINTS.feedback.submit(chatbotId), data);
  }

  // Handoff endpoints
  async listHandoffs(chatbotId: number, params?: { status?: import('../types').HandoffStatus; priority?: import('../types').HandoffPriority; assigned_to?: number; skip?: number; limit?: number }) {
    return this.get<import('../types').HandoffTicket[]>(API_ENDPOINTS.handoffs.list(chatbotId), params);
  }

  async listOrgHandoffs(orgId: number, params?: { chatbot_id?: number; status?: import('../types').HandoffStatus; priority?: import('../types').HandoffPriority; assigned_to?: number; skip?: number; limit?: number }) {
    return this.get<import('../types').HandoffTicket[]>(API_ENDPOINTS.handoffs.orgList(orgId), params);
  }

  async createHandoff(chatbotId: number, data: import('../types').HandoffCreate) {
    return this.post<import('../types').HandoffTicket>(API_ENDPOINTS.handoffs.create(chatbotId), data);
  }

  async getHandoff(handoffId: number, chatbotId: number) {
    return this.get<import('../types').HandoffTicket>(`${API_ENDPOINTS.handoffs.get(handoffId)}?chatbot_id=${chatbotId}`);
  }

  async updateHandoff(handoffId: number, chatbotId: number, data: import('../types').HandoffUpdate) {
    return this.patch<import('../types').HandoffTicket>(`${API_ENDPOINTS.handoffs.update(handoffId)}?chatbot_id=${chatbotId}`, data);
  }

  async assignHandoff(handoffId: number, chatbotId: number, userId: number) {
    return this.post<import('../types').HandoffTicket>(`${API_ENDPOINTS.handoffs.assign(handoffId)}?chatbot_id=${chatbotId}`, { user_id: userId });
  }

  async resolveHandoff(handoffId: number, chatbotId: number, resolution: string, resolutionSummary?: string) {
    return this.post<import('../types').HandoffTicket>(`${API_ENDPOINTS.handoffs.resolve(handoffId)}?chatbot_id=${chatbotId}`, { resolution, resolution_summary: resolutionSummary });
  }

  // Analytics endpoints
  async getAnalyticsSummary(orgId: number, params?: { chatbot_id?: number; days?: number }) {
    return this.get<import('../types').AnalyticsSummary>(API_ENDPOINTS.analytics.orgSummary(orgId), params);
  }

  async getAnalyticsTimeseries(orgId: number, params?: { event_type?: import('../types').AnalyticsEventType; chatbot_id?: number; days?: number; interval?: 'hour' | 'day' | 'week' }) {
    return this.get<import('../types').TimeSeriesPoint[]>(API_ENDPOINTS.analytics.orgTimeseries(orgId), params);
  }

  async getChatbotAnalytics(chatbotId: number, days?: number) {
    return this.get<import('../types').AnalyticsSummary>(API_ENDPOINTS.analytics.chatbotSummary(chatbotId), { days });
  }

  // API Keys endpoints
  async listApiKeys(orgId: number, activeOnly?: boolean) {
    return this.get<import('../types').APIKey[]>(API_ENDPOINTS.apiKeys.list(orgId), { active_only: activeOnly });
  }

  async createApiKey(orgId: number, data: import('../types').APIKeyCreate) {
    return this.post<import('../types').APIKeyCreateResponse>(API_ENDPOINTS.apiKeys.create(orgId), data);
  }

  async getApiKey(orgId: number, keyId: number) {
    return this.get<import('../types').APIKey>(API_ENDPOINTS.apiKeys.get(orgId, keyId));
  }

  async updateApiKey(orgId: number, keyId: number, data: Partial<import('../types').APIKeyCreate>) {
    return this.patch<import('../types').APIKey>(API_ENDPOINTS.apiKeys.update(orgId, keyId), data);
  }

  async revokeApiKey(orgId: number, keyId: number) {
    return this.post<import('../types').APIKey>(API_ENDPOINTS.apiKeys.revoke(orgId, keyId));
  }

  async deleteApiKey(orgId: number, keyId: number) {
    return this.delete<void>(API_ENDPOINTS.apiKeys.delete(orgId, keyId));
  }

  // Webhook endpoints
  async listWebhooks(orgId: number, activeOnly?: boolean) {
    return this.get<import('../types').Webhook[]>(API_ENDPOINTS.webhooks.list(orgId), { active_only: activeOnly });
  }

  async createWebhook(orgId: number, data: import('../types').WebhookCreate) {
    return this.post<import('../types').WebhookCreateResponse>(API_ENDPOINTS.webhooks.create(orgId), data);
  }

  async getWebhook(orgId: number, webhookId: number) {
    return this.get<import('../types').Webhook>(API_ENDPOINTS.webhooks.get(orgId, webhookId));
  }

  async updateWebhook(orgId: number, webhookId: number, data: import('../types').WebhookUpdate) {
    return this.patch<import('../types').Webhook>(API_ENDPOINTS.webhooks.update(orgId, webhookId), data);
  }

  async testWebhook(orgId: number, webhookId: number) {
    return this.post<{ success: boolean; status_code?: number; response?: string; error?: string }>(API_ENDPOINTS.webhooks.test(orgId, webhookId));
  }

  async listWebhookDeliveries(orgId: number, webhookId: number, params?: { skip?: number; limit?: number }) {
    return this.get<import('../types').WebhookDelivery[]>(API_ENDPOINTS.webhooks.deliveries(orgId, webhookId), params);
  }

  async deleteWebhook(orgId: number, webhookId: number) {
    return this.delete<void>(API_ENDPOINTS.webhooks.delete(orgId, webhookId));
  }

  // Chatbot endpoints
  async listChatbots(orgId: number) {
    return this.get<import('../types').Workspace[]>(API_ENDPOINTS.chatbots.list(orgId));
  }

  async createChatbot(orgId: number, data: { name: string; slug: string; description?: string }) {
    return this.post<import('../types').Workspace>(API_ENDPOINTS.chatbots.create(orgId), data);
  }

  async getChatbot(chatbotId: number) {
    return this.get<import('../types').Workspace>(API_ENDPOINTS.chatbots.get(chatbotId));
  }

  async updateChatbot(chatbotId: number, data: Partial<import('../types').WorkspaceUpdate>) {
    return this.patch<import('../types').Workspace>(API_ENDPOINTS.chatbots.update(chatbotId), data);
  }

  async deleteChatbot(chatbotId: number) {
    return this.delete<void>(API_ENDPOINTS.chatbots.delete(chatbotId));
  }

  async listWidgetKeysForChatbot(chatbotId: number) {
    return this.get<import('../types').WidgetKey[]>(API_ENDPOINTS.chatbots.widgetKeys.list(chatbotId));
  }

  async createWidgetKeyForChatbot(chatbotId: number, name: string) {
    return this.post<import('../types').WidgetKey>(API_ENDPOINTS.chatbots.widgetKeys.create(chatbotId), { name });
  }

  async deleteWidgetKeyForChatbot(chatbotId: number, keyId: number) {
    return this.delete<void>(API_ENDPOINTS.chatbots.widgetKeys.delete(chatbotId, keyId));
  }
}

// Export singleton instance
export const api = new ApiService();