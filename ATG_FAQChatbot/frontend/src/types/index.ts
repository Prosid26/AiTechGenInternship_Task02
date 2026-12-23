/**
 * TypeScript type definitions for the frontend.
 * These mirror the backend Pydantic schemas.
 */

// User types
export interface User {
  id: number;
  email: string;
  full_name: string | null;
  is_active: boolean;
  is_superuser: boolean;
  created_at: string;
  updated_at: string;
}

export interface UserCreate {
  email: string;
  password: string;
  full_name?: string;
}

export interface UserUpdate {
  email?: string;
  full_name?: string;
  is_active?: boolean;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  full_name?: string;
}

export interface Token {
  access_token: string;
  token_type: string;
}

// Workspace types
export interface Workspace {
  id: number;
  name: string;
  slug: string;
  description: string | null;
  is_active: boolean;
  owner_id: number;
  created_at: string;
  updated_at: string;
  widget_primary_color: string;
  widget_position: string;
  widget_theme: string;
  widget_title: string;
  widget_welcome_message: string;
}

export interface WorkspaceDetail extends Workspace {
  faq_count: number;
  chat_session_count: number;
  widget_key_count: number;
}

export interface WorkspaceCreate {
  name: string;
  slug: string;
  description?: string;
}

export interface WorkspaceUpdate {
  name?: string;
  description?: string;
  is_active?: boolean;
  widget_primary_color?: string;
  widget_position?: 'bottom-right' | 'bottom-left';
  widget_theme?: 'light' | 'dark' | 'auto';
  widget_title?: string;
  widget_welcome_message?: string;
}

// FAQ types
export interface FAQ {
  id: number;
  question: string;
  answer: string;
  category: string | null;
  tags: string[] | null;
  priority: number;
  is_published: boolean;
  workspace_id: number;
  created_at: string;
  updated_at: string;
}

export interface FAQCreate {
  question: string;
  answer: string;
  category?: string;
  tags?: string[];
  priority?: number;
  is_published?: boolean;
}

export interface FAQUpdate {
  question?: string;
  answer?: string;
  category?: string;
  tags?: string[];
  priority?: number;
  is_published?: boolean;
}

export interface FAQBulkCreate {
  faqs: FAQCreate[];
}

// Chat types
export type MessageRole = 'user' | 'assistant' | 'system';

export interface ChatMessage {
  id: number;
  role: MessageRole;
  content: string;
  created_at: string;
  citations?: Citation[];
  confidence?: number;
  is_fallback?: boolean;
  escalated?: boolean;
  model?: string;
}

export interface Citation {
  id: number;
  faq_id: number;
  faq_question: string;
  faq_answer: string;
  relevance_score: number;
  snippet: string;
  faq_version?: number;
  source_type?: string;
}

export interface ChatSession {
  id: number;
  title: string | null;
  user_id: number | null;
  workspace_id: number;
  widget_key_id: number | null;
  created_at: string;
  updated_at: string;
  message_count?: number;
  messages?: ChatMessage[];
}

export interface ChatSessionCreate {
  title?: string;
}

export interface ChatRequest {
  message: string;
  session_id?: number;
}

export interface ChatResponse {
  session_id: number;
  message: ChatMessage;
  citations: Citation[];
}

// Widget types
export interface WidgetKey {
  id: number;
  public_key: string;
  secret_key: string;
  name: string;
  is_active: boolean;
  workspace_id: number;
  created_at: string;
  updated_at: string;
  last_used_at: string | null;
  rate_limit_per_minute: number;
  rate_limit_per_day: number;
  allowed_origins: string;
}

export interface WidgetKeyCreate {
  name: string;
  rate_limit_per_minute?: number;
  rate_limit_per_day?: number;
  allowed_origins?: string;
}

export interface WidgetConfig {
  workspace_name: string;
  widget_primary_color: string;
  widget_position: string;
  widget_theme: string;
  widget_title: string;
  widget_welcome_message: string;
}

export interface WidgetChatRequest {
  message: string;
  session_id?: string;
  widget_key: string;
}

export interface WidgetChatResponse {
  session_id: string;
  message: string;
  citations: Array<{
    faq_id: number;
    question: string;
    answer: string;
    relevance_score: number;
  }>;
}

// API Error type
export interface ApiError {
  detail: string;
}

// Ingestion types
export type IngestionSourceType = 'csv' | 'file' | 'web_crawl';
export type IngestionStatus = 'pending' | 'processing' | 'completed' | 'failed' | 'pending_review';

export interface IngestionJob {
  id: number;
  name: string;
  source_type: IngestionSourceType;
  status: IngestionStatus;
  chatbot_id: number;
  created_by: number;
  created_at: string;
  updated_at: string;
  started_at: string | null;
  completed_at: string | null;
  total_items: number;
  processed_items: number;
  successful_items: number;
  failed_items: number;
  error_message: string | null;
  result_summary: Record<string, unknown> | null;
  risk_level: 'low' | 'medium' | 'high';
  risk_details: string | null;
}

export interface IngestionJobCreate {
  name: string;
  source_type: IngestionSourceType;
  source_config?: Record<string, unknown>;
  source_url?: string;
}

export interface IngestionResultResponse {
  success: boolean;
  items_processed: number;
  items_successful: number;
  items_failed: number;
  errors: Record<string, unknown>[];
  chunks_created: number[];
  faqs_created: number[];
}

export interface IngestionReviewItem {
  id: number;
  question: string;
  answer: string;
  source_type: IngestionSourceType;
  source_reference: string;
  risk_level: 'low' | 'medium' | 'high';
  risk_details: string | null;
  suggested_category: string | null;
  suggested_tags: string[];
  status: 'pending_review' | 'approved' | 'rejected';
  review_notes: string | null;
  reviewed_by: number | null;
  reviewed_at: string | null;
  created_at: string;
}

export interface IngestionReviewDecision {
  action: 'approve' | 'reject';
  notes?: string;
  category?: string;
  tags?: string[];
}

// Feedback types
export type FeedbackType = 'helpful' | 'not_helpful' | 'incorrect' | 'outdated';

export interface Feedback {
  id: number;
  feedback_type: FeedbackType;
  comment: string | null;
  chatbot_id: number;
  message_id: number | null;
  session_id: string | null;
  created_at: string;
  question: string | null;
  answer: string | null;
  citations: Record<string, unknown>[] | null;
  user_id: number | null;
}

export interface FeedbackSummary {
  total: number;
  helpful: number;
  not_helpful: number;
  incorrect: number;
  outdated: number;
  helpful_rate: number;
}

// Handoff types
export type HandoffStatus = 'open' | 'in_progress' | 'resolved' | 'closed';
export type HandoffPriority = 'low' | 'medium' | 'high' | 'urgent';

export interface HandoffTicket {
  id: number;
  title: string;
  description: string | null;
  status: HandoffStatus;
  priority: HandoffPriority;
  chatbot_id: number;
  session_id: number | null;
  created_by: number | null;
  assigned_to: number | null;
  created_at: string;
  updated_at: string;
  resolved_at: string | null;
  closed_at: string | null;
  contact_name: string | null;
  contact_email: string | null;
  contact_phone: string | null;
  user_question: string | null;
  bot_response: string | null;
  tags: string[] | null;
  resolution: string | null;
  resolution_summary: string | null;
}

export interface HandoffCreate {
  title: string;
  description?: string;
  priority?: HandoffPriority;
  session_id?: number;
  contact_name?: string;
  contact_email?: string;
  contact_phone?: string;
  user_question?: string;
  bot_response?: string;
  tags?: string[];
}

export interface HandoffUpdate {
  status?: HandoffStatus;
  priority?: HandoffPriority;
  assigned_to?: number;
  resolution?: string;
  resolution_summary?: string;
  tags?: string[];
}

// Analytics types
export type AnalyticsEventType =
  | 'chat_message_sent'
  | 'chat_response_received'
  | 'feedback_submitted'
  | 'handoff_created'
  | 'widget_loaded'
  | 'widget_interaction'
  | 'ingestion_completed'
  | 'faq_created'
  | 'faq_updated';

export interface AnalyticsSummary {
  total_events: number;
  events_by_type: Record<string, number>;
  events_by_chatbot: Record<string, number>;
  avg_latency_ms: number | null;
  total_tokens: number;
  total_cost_usd: number;
  period_start: string;
  period_end: string;
}

export interface TimeSeriesPoint {
  timestamp: string;
  count: number;
}

export interface TopUnansweredQuestion {
  question: string;
  count: number;
  last_asked: string;
}

// API Key types (organization-level)
export type APIKeyScope = 'read' | 'write' | 'admin' | 'ingestion' | 'chat' | 'analytics';

export interface APIKey {
  id: number;
  name: string;
  key_prefix: string;
  scopes: APIKeyScope[];
  is_active: boolean;
  organization_id: number;
  chatbot_id: number | null;
  created_at: string;
  updated_at: string;
  last_used_at: string | null;
  expires_at: string | null;
  revoked_at: string | null;
  rate_limit_per_minute: number;
  rate_limit_per_day: number;
  allowed_ips: string[] | null;
}

export interface APIKeyCreate {
  name: string;
  scopes?: APIKeyScope[];
  chatbot_id?: number;
  expires_in_days?: number;
  rate_limit_per_minute?: number;
  rate_limit_per_day?: number;
  allowed_ips?: string[];
}

export interface APIKeyCreateResponse {
  api_key: string; // Only returned once!
  key_info: APIKey;
}

// Webhook types
export interface Webhook {
  id: number;
  name: string;
  url: string;
  events: string[];
  is_active: boolean;
  organization_id: number;
  created_at: string;
  updated_at: string;
  last_triggered_at: string | null;
  last_success_at: string | null;
  last_failure_at: string | null;
  failure_count: number;
  max_retries: number;
  retry_delay_seconds: number;
  chatbot_ids: number[] | null;
  secret: string; // Only returned on create
}

export interface WebhookCreate {
  name: string;
  url: string;
  events: string[];
  chatbot_ids?: number[];
  max_retries?: number;
  retry_delay_seconds?: number;
}

export interface WebhookUpdate {
  name?: string;
  url?: string;
  events?: string[];
  chatbot_ids?: number[];
  is_active?: boolean;
  max_retries?: number;
  retry_delay_seconds?: number;
}

export interface WebhookDelivery {
  id: number;
  webhook_id: number;
  event_type: string;
  status_code: number | null;
  success: boolean;
  attempt: number;
  created_at: string;
  completed_at: string | null;
}

export interface WebhookCreateResponse {
  secret: string; // Only returned once!
  webhook: Webhook;
}

// Password Reset types
export interface PasswordResetRequest {
  email: string;
}

export interface PasswordResetConfirm {
  token: string;
  new_password: string;
}

export interface PasswordResetResponse {
  message: string;
  reset_token?: string; // Only in dev
}

// Admin Login types
export interface AdminLoginRequest {
  admin_key: string;
}

// Pagination
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}