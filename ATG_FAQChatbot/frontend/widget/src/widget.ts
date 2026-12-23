const STYLES = `
:host {
  --citefaq-primary: #2563eb;
  --citefaq-primary-hover: #1d4ed8;
  --citefaq-primary-light: #dbeafe;
  --citefaq-bg: #ffffff;
  --citefaq-bg-secondary: #f8fafc;
  --citefaq-surface: #ffffff;
  --citefaq-border: #e2e8f0;
  --citefaq-text: #1e293b;
  --citefaq-text-secondary: #64748b;
  --citefaq-text-muted: #94a3b8;
  --citefaq-success: #10b981;
  --citefaq-error: #ef4444;
  --citefaq-warning: #f59e0b;
  --citefaq-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
  --citefaq-shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1);
  --citefaq-radius: 12px;
  --citefaq-radius-sm: 8px;
  --citefaq-transition: 150ms ease;
  --citefaq-font-sans: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  --citefaq-font-mono: ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace;
  --citefaq-z-index: 2147483647;
  font-family: var(--citefaq-font-sans);
  font-size: 14px;
  line-height: 1.5;
  color: var(--citefaq-text);
  background: var(--citefaq-bg);
  display: block;
  position: relative;
  z-index: var(--citefaq-z-index);
  contain: layout style paint;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
button { font-family: inherit; font-size: inherit; cursor: pointer; border: none; background: none; }
input, textarea { font-family: inherit; font-size: inherit; border: none; outline: none; background: transparent; }
a { color: var(--citefaq-primary); text-decoration: none; }
a:hover { text-decoration: underline; }
img { max-width: 100%; height: auto; display: block; }
.citefaq-widget { width: 100%; max-width: 420px; height: 100%; max-height: 600px; display: flex; flex-direction: column; border-radius: var(--citefaq-radius); box-shadow: var(--citefaq-shadow-lg); border: 1px solid var(--citefaq-border); background: var(--citefaq-surface); overflow: hidden; contain: layout style paint; }
.citefaq-widget--closed { width: auto; height: auto; max-width: none; max-height: none; border-radius: 9999px; box-shadow: var(--citefaq-shadow); padding: 0; }
.citefaq-widget__launcher { display: flex; align-items: center; gap: 10px; padding: 12px 16px; background: var(--citefaq-primary); color: white; border-radius: 9999px; border: none; cursor: pointer; transition: background-color var(--citefaq-transition), transform var(--citefaq-transition), box-shadow var(--citefaq-transition); min-width: 160px; }
.citefaq-widget__launcher:hover { background: var(--citefaq-primary-hover); transform: translateY(-1px); box-shadow: var(--citefaq-shadow); }
.citefaq-widget__launcher:focus-visible { outline: 2px solid var(--citefaq-primary); outline-offset: 2px; }
.citefaq-widget__launcher-icon { width: 24px; height: 24px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; }
.citefaq-widget__launcher-text { font-weight: 600; font-size: 14px; white-space: nowrap; }
.citefaq-widget__launcher-badge { background: var(--citefaq-error); color: white; font-size: 11px; font-weight: 700; padding: 2px 6px; border-radius: 9999px; min-width: 18px; text-align: center; flex-shrink: 0; }
.citefaq-widget__panel { display: flex; flex-direction: column; height: 100%; min-height: 500px; width: 100%; }
.citefaq-widget__header { display: flex; align-items: center; justify-content: space-between; padding: 16px; border-bottom: 1px solid var(--citefaq-border); background: var(--citefaq-bg-secondary); flex-shrink: 0; }
.citefaq-widget__header-info { display: flex; align-items: center; gap: 12px; flex: 1; min-width: 0; }
.citefaq-widget__avatar { width: 40px; height: 40px; border-radius: 50%; background: var(--citefaq-primary-light); color: var(--citefaq-primary); display: flex; align-items: center; justify-content: center; flex-shrink: 0; font-weight: 700; font-size: 16px; }
.citefaq-widget__title-group { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.citefaq-widget__title { font-weight: 600; font-size: 15px; color: var(--citefaq-text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.citefaq-widget__status { font-size: 12px; color: var(--citefaq-text-secondary); display: flex; align-items: center; gap: 6px; }
.citefaq-widget__status-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--citefaq-text-muted); transition: background-color var(--citefaq-transition); }
.citefaq-widget__status-dot--online { background: var(--citefaq-success); }
.citefaq-widget__status-dot--connecting { background: var(--citefaq-warning); animation: citefaq-pulse 1.5s ease-in-out infinite; }
.citefaq-widget__status-dot--error { background: var(--citefaq-error); }
@keyframes citefaq-pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.5; } }
.citefaq-widget__close { width: 36px; height: 36px; border-radius: var(--citefaq-radius-sm); display: flex; align-items: center; justify-content: center; color: var(--citefaq-text-secondary); transition: background-color var(--citefaq-transition), color var(--citefaq-transition); flex-shrink: 0; }
.citefaq-widget__close:hover { background: var(--citefaq-border); color: var(--citefaq-text); }
.citefaq-widget__close:focus-visible { outline: 2px solid var(--citefaq-primary); outline-offset: 2px; }
.citefaq-widget__messages { flex: 1; overflow-y: auto; padding: 16px; display: flex; flex-direction: column; gap: 12px; min-height: 0; }
.citefaq-widget__message { display: flex; gap: 8px; max-width: 85%; animation: citefaq-slide-in 200ms ease-out; }
@keyframes citefaq-slide-in { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
.citefaq-widget__message--user { align-self: flex-end; flex-direction: row-reverse; }
.citefaq-widget__message--assistant { align-self: flex-start; }
.citefaq-widget__message-avatar { width: 32px; height: 32px; border-radius: 50%; display: flex; align-items: center; justify-content: center; flex-shrink: 0; font-size: 12px; font-weight: 600; }
.citefaq-widget__message--user .citefaq-widget__message-avatar { background: var(--citefaq-primary); color: white; }
.citefaq-widget__message--assistant .citefaq-widget__message-avatar { background: var(--citefaq-primary-light); color: var(--citefaq-primary); }
.citefaq-widget__message-content { display: flex; flex-direction: column; gap: 4px; max-width: 100%; }
.citefaq-widget__message-bubble { padding: 10px 14px; border-radius: var(--citefaq-radius); font-size: 14px; line-height: 1.5; word-wrap: break-word; }
.citefaq-widget__message--user .citefaq-widget__message-bubble { background: var(--citefaq-primary); color: white; border-bottom-right-radius: 4px; }
.citefaq-widget__message--assistant .citefaq-widget__message-bubble { background: var(--citefaq-bg-secondary); color: var(--citefaq-text); border-bottom-left-radius: 4px; }
.citefaq-widget__message-time { font-size: 11px; color: var(--citefaq-text-muted); padding: 0 4px; display: flex; align-items: center; gap: 4px; }
.citefaq-widget__message--user .citefaq-widget__message-time { justify-content: flex-end; }
.citefaq-widget__citations { display: flex; flex-direction: column; gap: 6px; margin-top: 4px; padding-left: 40px; }
.citefaq-widget__citation { display: flex; align-items: flex-start; gap: 8px; padding: 8px 10px; background: var(--citefaq-bg-secondary); border: 1px solid var(--citefaq-border); border-radius: var(--citefaq-radius-sm); font-size: 12px; transition: border-color var(--citefaq-transition), box-shadow var(--citefaq-transition); }
.citefaq-widget__citation:hover { border-color: var(--citefaq-primary); box-shadow: var(--citefaq-shadow); }
.citefaq-widget__citation-number { width: 18px; height: 18px; border-radius: 50%; background: var(--citefaq-primary); color: white; font-size: 10px; font-weight: 700; display: flex; align-items: center; justify-content: center; flex-shrink: 0; margin-top: 1px; }
.citefaq-widget__citation-content { flex: 1; min-width: 0; }
.citefaq-widget__citation-title { font-weight: 600; color: var(--citefaq-text); margin-bottom: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.citefaq-widget__citation-snippet { color: var(--citefaq-text-secondary); line-height: 1.4; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.citefaq-widget__citation-confidence { display: flex; align-items: center; gap: 4px; font-size: 11px; color: var(--citefaq-text-muted); flex-shrink: 0; margin-top: 2px; }
.citefaq-widget__confidence-bar { width: 40px; height: 4px; background: var(--citefaq-border); border-radius: 2px; overflow: hidden; }
.citefaq-widget__confidence-fill { height: 100%; background: var(--citefaq-success); border-radius: 2px; transition: width 300ms ease; }
.citefaq-widget__typing { display: flex; align-items: center; gap: 8px; padding: 8px 14px; background: var(--citefaq-bg-secondary); border-radius: var(--citefaq-radius); border-bottom-left-radius: 4px; max-width: 85%; align-self: flex-start; animation: citefaq-slide-in 200ms ease-out; }
.citefaq-widget__typing-dots { display: flex; gap: 3px; }
.citefaq-widget__typing-dot { width: 6px; height: 6px; border-radius: 50%; background: var(--citefaq-text-muted); animation: citefaq-typing 1.4s ease-in-out infinite; }
.citefaq-widget__typing-dot:nth-child(2) { animation-delay: 0.2s; }
.citefaq-widget__typing-dot:nth-child(3) { animation-delay: 0.4s; }
@keyframes citefaq-typing { 0%, 60%, 100% { transform: translateY(0); opacity: 0.4; } 30% { transform: translateY(-4px); opacity: 1; } }
.citefaq-widget__typing-text { font-size: 12px; color: var(--citefaq-text-secondary); }
.citefaq-widget__input-area { padding: 12px 16px; border-top: 1px solid var(--citefaq-border); background: var(--citefaq-bg-secondary); flex-shrink: 0; }
.citefaq-widget__input-wrapper { display: flex; align-items: flex-end; gap: 8px; background: var(--citefaq-surface); border: 1px solid var(--citefaq-border); border-radius: var(--citefaq-radius); padding: 8px 12px; transition: border-color var(--citefaq-transition), box-shadow var(--citefaq-transition); }
.citefaq-widget__input-wrapper:focus-within { border-color: var(--citefaq-primary); box-shadow: 0 0 0 3px var(--citefaq-primary-light); }
.citefaq-widget__input { flex: 1; min-height: 20px; max-height: 120px; resize: none; line-height: 1.5; color: var(--citefaq-text); padding: 0; width: 100%; }
.citefaq-widget__input::placeholder { color: var(--citefaq-text-muted); }
.citefaq-widget__send { width: 36px; height: 36px; border-radius: var(--citefaq-radius-sm); background: var(--citefaq-primary); color: white; display: flex; align-items: center; justify-content: center; flex-shrink: 0; transition: background-color var(--citefaq-transition), transform var(--citefaq-transition); }
.citefaq-widget__send:hover:not(:disabled) { background: var(--citefaq-primary-hover); transform: scale(1.05); }
.citefaq-widget__send:disabled { opacity: 0.5; cursor: not-allowed; }
.citefaq-widget__send:focus-visible { outline: 2px solid var(--citefaq-primary); outline-offset: 2px; }
.citefaq-widget__empty { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 32px 16px; text-align: center; color: var(--citefaq-text-secondary); gap: 12px; }
.citefaq-widget__empty-icon { width: 64px; height: 64px; color: var(--citefaq-text-muted); opacity: 0.5; }
.citefaq-widget__empty-title { font-size: 16px; font-weight: 600; color: var(--citefaq-text); }
.citefaq-widget__empty-text { font-size: 13px; max-width: 280px; line-height: 1.5; }
.citefaq-widget__error { display: flex; align-items: center; gap: 8px; padding: 10px 12px; background: #fef2f2; border: 1px solid #fecaca; border-radius: var(--citefaq-radius-sm); color: var(--citefaq-error); font-size: 13px; margin: 0 16px 12px; animation: citefaq-slide-in 200ms ease-out; }
.citefaq-widget__error-button { margin-left: auto; padding: 4px 10px; background: var(--citefaq-error); color: white; border-radius: 4px; font-size: 12px; font-weight: 500; flex-shrink: 0; transition: opacity var(--citefaq-transition); }
.citefaq-widget__error-button:hover { opacity: 0.9; }
.citefaq-widget__footer { padding: 10px 16px; border-top: 1px solid var(--citefaq-border); background: var(--citefaq-bg-secondary); flex-shrink: 0; }
.citefaq-widget__powered-by { display: flex; align-items: center; justify-content: center; gap: 6px; font-size: 11px; color: var(--citefaq-text-muted); }
.citefaq-widget__powered-by-link { font-weight: 500; color: var(--citefaq-text-secondary); transition: color var(--citefaq-transition); }
.citefaq-widget__powered-by-link:hover { color: var(--citefaq-primary); }
@media (max-width: 480px) { .citefaq-widget { max-width: 100vw; max-height: 100vh; border-radius: 0; height: 100vh; width: 100vw; } .citefaq-widget--closed .citefaq-widget__launcher { min-width: 0; padding: 12px; } .citefaq-widget__launcher-text { display: none; } .citefaq-widget__message { max-width: 90%; } .citefaq-widget__citations { padding-left: 36px; } }
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation-duration: 0.01ms !important; animation-iteration-count: 1 !important; transition-duration: 0.01ms !important; } }
@media (prefers-contrast: high) { :host { --citefaq-border: #000; --citefaq-text-secondary: #333; } .citefaq-widget__input-wrapper:focus-within { box-shadow: 0 0 0 3px #000; } }
`;

const SVG_ICONS = {
  chat: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>`,
  close: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>`,
  send: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="22" y1="2" x2="11" y2="13"></line><polygon points="22 2 15 22 11 13 2 9 22 2"></polygon></svg>`,
  bot: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="2" width="20" height="20" rx="5" ry="5"></rect><line x1="9" y1="9" x2="9.01" y2="9"></line><line x1="15" y1="9" x2="15.01" y2="9"></line><path d="M9 14a5 5 0 0 0 6 0"></path></svg>`,
  user: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>`,
  empty: `<svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>`
};

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: number;
  citations?: Citation[];
}

interface Citation {
  id: string;
  title: string;
  snippet: string;
  confidence: number;
  url?: string;
}

interface ChatResponse {
  message: string;
  citations: Citation[];
  session_id: string;
}

type WidgetState = 'closed' | 'open' | 'chatting';

interface WidgetConfig {
  apiBaseUrl: string;
  widgetKey: string;
  title: string;
  subtitle: string;
  placeholder: string;
  launcherText: string;
  primaryColor: string;
  position: 'bottom-right' | 'bottom-left' | 'top-right' | 'top-left';
  autoOpen: boolean;
  showPoweredBy: boolean;
}

const DEFAULT_CONFIG: WidgetConfig = {
  apiBaseUrl: '',
  widgetKey: '',
  title: 'CiteFAQ Assistant',
  subtitle: 'Ask me anything',
  placeholder: 'Type your question...',
  launcherText: 'Chat with us',
  primaryColor: '#2563eb',
  position: 'bottom-right',
  autoOpen: false,
  showPoweredBy: true
};

let config: WidgetConfig = { ...DEFAULT_CONFIG };
let state: WidgetState = 'closed';
let messages: Message[] = [];
let sessionId: string | null = null;
let isLoading = false;
let abortController: AbortController | null = null;
let reconnectAttempts = 0;
const MAX_RECONNECT_ATTEMPTS = 3;
const RECONNECT_DELAY = 1000;

let shadowRoot: ShadowRoot | null = null;
let hostElement: HTMLElement | null = null;
let containerElement: HTMLElement | null = null;

function generateId(): string {
  return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
}

function formatTime(timestamp: number): string {
  const date = new Date(timestamp);
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function escapeHtml(text: string): string {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

function createElement(html: string): HTMLElement {
  const template = document.createElement('template');
  template.innerHTML = html.trim();
  return template.content.firstElementChild as HTMLElement;
}

function applyTheme(customProperties: Record<string, string>): void {
  if (!shadowRoot) return;
  const host = shadowRoot.host as HTMLElement;
  Object.entries(customProperties).forEach(([key, value]) => {
    host.style.setProperty(key, value);
  });
}

function renderLauncher(): string {
  const unreadCount = messages.filter(m => m.role === 'assistant' && !m.content.includes('read')).length;
  return `
    <button class="citefaq-widget__launcher" aria-label="Open chat" aria-expanded="false">
      <span class="citefaq-widget__launcher-icon">${SVG_ICONS.chat}</span>
      <span class="citefaq-widget__launcher-text">${escapeHtml(config.launcherText)}</span>
      ${unreadCount > 0 ? `<span class="citefaq-widget__launcher-badge" aria-label="${unreadCount} unread messages">${unreadCount > 9 ? '9+' : unreadCount}</span>` : ''}
    </button>
  `;
}

function renderHeader(): string {
  const isOnline = state !== 'closed';
  return `
    <header class="citefaq-widget__header">
      <div class="citefaq-widget__header-info">
        <div class="citefaq-widget__avatar" aria-hidden="true">${SVG_ICONS.bot}</div>
        <div class="citefaq-widget__title-group">
          <span class="citefaq-widget__title">${escapeHtml(config.title)}</span>
          <span class="citefaq-widget__status">
            <span class="citefaq-widget__status-dot ${isOnline ? 'citefaq-widget__status-dot--online' : ''}" aria-hidden="true"></span>
            <span>${isOnline ? 'Online' : 'Offline'}</span>
          </span>
        </div>
      </div>
      <button class="citefaq-widget__close" aria-label="Close chat" title="Close">
        ${SVG_ICONS.close}
      </button>
    </header>
  `;
}

function renderMessage(message: Message): string {
  const isUser = message.role === 'user';
  const avatarIcon = isUser ? SVG_ICONS.user : SVG_ICONS.bot;
  const citationsHtml = message.citations && message.citations.length > 0
    ? `<div class="citefaq-widget__citations" role="list" aria-label="Citations">
        ${message.citations.map((citation, index) => `
          <article class="citefaq-widget__citation" role="listitem">
            <span class="citefaq-widget__citation-number" aria-hidden="true">${index + 1}</span>
            <div class="citefaq-widget__citation-content">
              <div class="citefaq-widget__citation-title">${escapeHtml(citation.title)}</div>
              <div class="citefaq-widget__citation-snippet">${escapeHtml(citation.snippet)}</div>
              <div class="citefaq-widget__citation-confidence">
                <span>Confidence</span>
                <div class="citefaq-widget__confidence-bar" role="progressbar" aria-valuenow="${Math.round(citation.confidence * 100)}" aria-valuemin="0" aria-valuemax="100" aria-label="Confidence ${Math.round(citation.confidence * 100)}%">
                  <div class="citefaq-widget__confidence-fill" style="width: ${citation.confidence * 100}%"></div>
                </div>
              </div>
            </div>
          </article>
        `).join('')}
      </div>`
    : '';

  return `
    <article class="citefaq-widget__message citefaq-widget__message--${message.role}" role="${isUser ? 'log' : 'status'}" aria-label="${isUser ? 'Your message' : 'Assistant response'}">
      <div class="citefaq-widget__message-avatar" aria-hidden="true">${avatarIcon}</div>
      <div class="citefaq-widget__message-content">
        <div class="citefaq-widget__message-bubble">${escapeHtml(message.content)}</div>
        <time class="citefaq-widget__message-time" datetime="${new Date(message.timestamp).toISOString()}">${formatTime(message.timestamp)}</time>
        ${citationsHtml}
      </div>
    </article>
  `;
}

function renderTypingIndicator(): string {
  return `
    <div class="citefaq-widget__typing" role="status" aria-live="polite" aria-label="Assistant is typing">
      <div class="citefaq-widget__typing-dots" aria-hidden="true">
        <span class="citefaq-widget__typing-dot"></span>
        <span class="citefaq-widget__typing-dot"></span>
        <span class="citefaq-widget__typing-dot"></span>
      </div>
      <span class="citefaq-widget__typing-text">Assistant is typing...</span>
    </div>
  `;
}

function renderEmptyState(): string {
  return `
    <div class="citefaq-widget__empty" role="status" aria-label="No messages yet">
      <div class="citefaq-widget__empty-icon" aria-hidden="true">${SVG_ICONS.empty}</div>
      <h2 class="citefaq-widget__empty-title">Start a conversation</h2>
      <p class="citefaq-widget__empty-text">Ask me anything about our documentation, products, or services. I'll find the most relevant answers with citations.</p>
    </div>
  `;
}

function renderError(message: string, retryAction?: () => void): string {
  return `
    <div class="citefaq-widget__error" role="alert">
      <span>${escapeHtml(message)}</span>
      ${retryAction ? `<button class="citefaq-widget__error-button" data-retry>Retry</button>` : ''}
    </div>
  `;
}

function renderInputArea(): string {
  return `
    <div class="citefaq-widget__input-area">
      <div class="citefaq-widget__input-wrapper" role="search">
        <textarea
          class="citefaq-widget__input"
          placeholder="${escapeHtml(config.placeholder)}"
          aria-label="Message"
          rows="1"
          data-input
        ></textarea>
        <button class="citefaq-widget__send" aria-label="Send message" data-send disabled>
          ${SVG_ICONS.send}
        </button>
      </div>
    </div>
  `;
}

function renderFooter(): string {
  if (!config.showPoweredBy) return '';
  return `
    <footer class="citefaq-widget__footer">
      <div class="citefaq-widget__powered-by">
        Powered by
        <a href="https://citefaq.example.com" class="citefaq-widget__powered-by-link" target="_blank" rel="noopener noreferrer">CiteFAQ</a>
      </div>
    </footer>
  `;
}

function renderPanel(): string {
  return `
    <div class="citefaq-widget__panel" role="region" aria-label="Chat panel">
      ${renderHeader()}
      <div class="citefaq-widget__messages" role="log" aria-live="polite" aria-atomic="false" data-messages>
        ${messages.length === 0 ? renderEmptyState() : messages.map(renderMessage).join('')}
        ${isLoading ? renderTypingIndicator() : ''}
      </div>
      ${renderInputArea()}
      ${renderFooter()}
    </div>
  `;
}

function render(): string {
  if (state === 'closed') {
    return `<div class="citefaq-widget citefaq-widget--closed" role="region" aria-label="Chat widget">${renderLauncher()}</div>`;
  }
  return `<div class="citefaq-widget" role="region" aria-label="Chat widget">${renderPanel()}</div>`;
}

function updateUI(): void {
  if (!containerElement || !shadowRoot) return;
  containerElement.innerHTML = render();
  attachEventListeners();
  scrollToBottom();
}

function attachEventListeners(): void {
  if (!shadowRoot) return;

  const launcher = shadowRoot.querySelector('.citefaq-widget__launcher');
  const closeBtn = shadowRoot.querySelector('.citefaq-widget__close');
  const sendBtn = shadowRoot.querySelector('.citefaq-widget__send');
  const input = shadowRoot.querySelector('.citefaq-widget__input') as HTMLTextAreaElement;
  const retryBtn = shadowRoot.querySelector('[data-retry]');
  const messagesContainer = shadowRoot.querySelector('[data-messages]');

  if (launcher) {
    launcher.addEventListener('click', () => openWidget());
    launcher.addEventListener('keydown', (e: Event) => {
      const ke = e as KeyboardEvent;
      if (ke.key === 'Enter' || ke.key === ' ') {
        e.preventDefault();
        openWidget();
      }
    });
  }

  if (closeBtn) {
    closeBtn.addEventListener('click', () => closeWidget());
    closeBtn.addEventListener('keydown', (e: Event) => {
      const ke = e as KeyboardEvent;
      if (ke.key === 'Enter' || ke.key === ' ') {
        e.preventDefault();
        closeWidget();
      }
    });
  }

  if (sendBtn && input) {
    sendBtn.addEventListener('click', () => sendMessage());
    input.addEventListener('input', () => {
      const hasContent = input.value.trim().length > 0;
      sendBtn.toggleAttribute('disabled', !hasContent || isLoading);
      autoResizeTextarea(input);
    });
    input.addEventListener('keydown', (e: Event) => {
      const ke = e as KeyboardEvent;
      if (ke.key === 'Enter' && !ke.shiftKey) {
        e.preventDefault();
        if (input.value.trim() && !isLoading) {
          sendMessage();
        }
      }
    });
    input.addEventListener('focus', () => {
      scrollToBottom();
    });
  }

  if (retryBtn) {
    retryBtn.addEventListener('click', () => {
      if (messages.length > 0) {
        const lastUserMessage = [...messages].reverse().find(m => m.role === 'user');
        if (lastUserMessage) {
          sendMessage(lastUserMessage.content);
        }
      }
    });
  }

  if (messagesContainer) {
    const observer = new MutationObserver(() => {
      scrollToBottom();
    });
    observer.observe(messagesContainer, { childList: true, subtree: true });
  }
}

function autoResizeTextarea(textarea: HTMLTextAreaElement): void {
  textarea.style.height = 'auto';
  textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
}

function scrollToBottom(): void {
  if (!shadowRoot) return;
  const messagesContainer = shadowRoot.querySelector('.citefaq-widget__messages');
  if (messagesContainer) {
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
  }
}

function openWidget(): void {
  if (state === 'closed') {
    state = 'open';
    updateUI();
    const input = shadowRoot?.querySelector('.citefaq-widget__input') as HTMLTextAreaElement;
    input?.focus();
    if (config.autoOpen && messages.length === 0) {
      // Could trigger welcome message here
    }
  }
}

function closeWidget(): void {
  if (state !== 'closed') {
    state = 'closed';
    updateUI();
  }
}

function toggleWidget(): void {
  if (state === 'closed') {
    openWidget();
  } else {
    closeWidget();
  }
}

async function sendMessage(content?: string): Promise<void> {
  const input = shadowRoot?.querySelector('.citefaq-widget__input') as HTMLTextAreaElement;
  const messageText = content || input?.value.trim();

  if (!messageText || isLoading) return;

  if (input) {
    input.value = '';
    input.style.height = 'auto';
  }

  const userMessage: Message = {
    id: generateId(),
    role: 'user',
    content: messageText,
    timestamp: Date.now()
  };

  messages.push(userMessage);
  isLoading = true;
  state = 'chatting';
  updateUI();

  try {
    const response = await fetchChat(messageText);
    const assistantMessage: Message = {
      id: generateId(),
      role: 'assistant',
      content: response.message,
      timestamp: Date.now(),
      citations: response.citations
    };
    messages.push(assistantMessage);
    sessionId = response.session_id;
    reconnectAttempts = 0;
  } catch (error) {
    const errorMessage: Message = {
      id: generateId(),
      role: 'assistant',
      content: error instanceof Error ? error.message : 'Failed to send message. Please try again.',
      timestamp: Date.now()
    };
    messages.push(errorMessage);
  } finally {
    isLoading = false;
    updateUI();
    const newInput = shadowRoot?.querySelector('.citefaq-widget__input') as HTMLTextAreaElement;
    newInput?.focus();
  }
}

async function fetchChat(message: string): Promise<ChatResponse> {
  abortController = new AbortController();
  const { signal } = abortController;

  const url = `${config.apiBaseUrl}/api/v1/widget/chat`;
  const body = JSON.stringify({
    message,
    session_id: sessionId,
    widget_key: config.widgetKey
  });

  let response: Response;
  try {
    response = await fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
      },
      body,
      signal
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      throw new Error('Request cancelled');
    }
    throw new Error('Network error. Please check your connection.');
  }

  if (!response.ok) {
    let errorMessage = 'Failed to get response';
    try {
      const errorData = await response.json();
      errorMessage = errorData.detail || errorData.message || errorMessage;
    } catch {
      errorMessage = `Server error (${response.status})`;
    }
    throw new Error(errorMessage);
  }

  const data = await response.json();
  return data as ChatResponse;
}

function initWidget(userConfig: Partial<WidgetConfig> = {}): void {
  config = { ...DEFAULT_CONFIG, ...userConfig };

  if (!config.widgetKey) {
    console.error('[CiteFAQ Widget] widgetKey is required');
    return;
  }

  if (!config.apiBaseUrl) {
    const script = document.currentScript as HTMLScriptElement | null;
    if (script) {
      const src = script.src;
      try {
        const url = new URL(src);
        config.apiBaseUrl = `${url.protocol}//${url.host}`;
      } catch {
        config.apiBaseUrl = window.location.origin;
      }
    } else {
      config.apiBaseUrl = window.location.origin;
    }
  }

  hostElement = document.currentScript as HTMLElement;
  if (!hostElement || hostElement.tagName !== 'SCRIPT') {
    hostElement = document.querySelector('script[data-widget-key]') as HTMLElement;
  }

  if (!hostElement) {
    hostElement = document.createElement('div');
    document.body.appendChild(hostElement);
  }

  const wrapper = document.createElement('div');
  wrapper.style.position = 'fixed';
  wrapper.style.zIndex = '2147483647';
  wrapper.style.pointerEvents = 'none';

  const positions = {
    'bottom-right': { bottom: '24px', right: '24px' },
    'bottom-left': { bottom: '24px', left: '24px' },
    'top-right': { top: '24px', right: '24px' },
    'top-left': { top: '24px', left: '24px' }
  };

  const pos = positions[config.position];
  Object.assign(wrapper.style, pos);

  shadowRoot = wrapper.attachShadow({ mode: 'open' });
  containerElement = document.createElement('div');
  containerElement.style.pointerEvents = 'auto';
  containerElement.style.width = '100%';
  containerElement.style.height = '100%';
  containerElement.style.minWidth = '320px';
  containerElement.style.minHeight = '480px';

  const styleSheet = document.createElement('style');
  styleSheet.textContent = STYLES;
  shadowRoot.appendChild(styleSheet);
  shadowRoot.appendChild(containerElement);

  document.body.appendChild(wrapper);

  if (config.primaryColor) {
    applyTheme({ '--citefaq-primary': config.primaryColor });
  }

  updateUI();

  if (config.autoOpen) {
    setTimeout(() => openWidget(), 500);
  }

  (window as any).CiteFAQWidget = {
    open: openWidget,
    close: closeWidget,
    toggle: toggleWidget,
    sendMessage: (text: string) => sendMessage(text),
    destroy: destroyWidget,
    config: (newConfig: Partial<WidgetConfig>) => {
      config = { ...config, ...newConfig };
      if (newConfig.primaryColor) {
        applyTheme({ '--citefaq-primary': newConfig.primaryColor });
      }
      updateUI();
    }
  };

  console.log('[CiteFAQ Widget] Initialized');
}

function destroyWidget(): void {
  if (abortController) {
    abortController.abort();
  }
  const wrapper = shadowRoot?.host?.parentElement;
  if (wrapper) {
    wrapper.remove();
  }
  shadowRoot = null;
  hostElement = null;
  containerElement = null;
  messages = [];
  sessionId = null;
  state = 'closed';
  isLoading = false;
  delete (window as any).CiteFAQWidget;
}

(() => {
  if (typeof window === 'undefined') return;

  const scripts = document.querySelectorAll('script[data-widget-key]');
  scripts.forEach((script) => {
    const widgetKey = script.getAttribute('data-widget-key');
    const apiBaseUrl = script.getAttribute('data-api-url');
    const title = script.getAttribute('data-title');
    const subtitle = script.getAttribute('data-subtitle');
    const placeholder = script.getAttribute('data-placeholder');
    const launcherText = script.getAttribute('data-launcher-text');
    const primaryColor = script.getAttribute('data-primary-color');
    const position = script.getAttribute('data-position') as WidgetConfig['position'];
    const autoOpen = script.getAttribute('data-auto-open') === 'true';
    const showPoweredBy = script.getAttribute('data-show-powered-by') !== 'false';

    if (widgetKey) {
      initWidget({
        widgetKey,
        apiBaseUrl: apiBaseUrl || '',
        title: title || undefined,
        subtitle: subtitle || undefined,
        placeholder: placeholder || undefined,
        launcherText: launcherText || undefined,
        primaryColor: primaryColor || undefined,
        position: position || undefined,
        autoOpen,
        showPoweredBy
      });
    }
  });

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
      const script = document.querySelector('script[data-widget-key]');
      if (script && !(window as any).CiteFAQWidget) {
        const widgetKey = script.getAttribute('data-widget-key');
        if (widgetKey) {
          initWidget({ widgetKey });
        }
      }
    });
  } else {
    const script = document.querySelector('script[data-widget-key]');
    if (script && !(window as any).CiteFAQWidget) {
      const widgetKey = script.getAttribute('data-widget-key');
      if (widgetKey) {
        initWidget({ widgetKey });
      }
    }
  }
})();

export { initWidget, destroyWidget, openWidget, closeWidget, toggleWidget, sendMessage };