/**
 * ATG_FAQChatbot Widget - Vanilla TypeScript IIFE
 *
 * Zero-dependency Shadow DOM widget for embedding FAQ chat.
 * Usage:
 * <script src="citefaq-widget.js" data-widget-key="cfq_pub_xxx" async></script>
 */

// Types
interface WidgetConfig {
  workspace_name: string;
  widget_primary_color: string;
  widget_position: string;
  widget_theme: string;
  widget_title: string;
  widget_welcome_message: string;
}

interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  citations?: Citation[];
}

interface Citation {
  faq_id: number;
  question: string;
  answer: string;
  relevance_score: number;
}

interface WidgetChatResponse {
  session_id: string;
  message: string;
  citations: Array<{
    faq_id: number;
    question: string;
    answer: string;
    relevance_score: number;
  }>;
}

interface WidgetState {
  isOpen: boolean;
  messages: ChatMessage[];
  inputValue: string;
  isSending: boolean;
  error: string | null;
  sessionId: string | null;
  config: WidgetConfig | null;
}

// SVG Icons as strings
const Icons = {
  bot: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"/><path d="M8 11h8M12 17v4"/><circle cx="8" cy="8" r="1"/><circle cx="16" cy="8" r="1"/></svg>`,
  close: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>`,
  send: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>`,
  user: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>`,
  check: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>`,
  error: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>`,
  typing: `<div class="widget-typing-dot"></div><div class="widget-typing-dot"></div><div class="widget-typing-dot"></div>`,
};

// Global state
let state: WidgetState = {
  isOpen: false,
  messages: [],
  inputValue: '',
  isSending: false,
  error: null,
  sessionId: null,
  config: null,
};

let shadowRoot: ShadowRoot | null = null;
let widgetHost: HTMLElement | null = null;
let widgetKey: string = '';
let apiUrl: string = '';

// Format message with simple markdown
function formatMessage(content: string): string {
  return content
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/`(.*?)`/g, '<code style="background:#f3f4f6;padding:2px 6px;border-radius:4px;font-family:monospace;font-size:0.9em">$1</code>')
    .replace(/\n/g, '<br />');
}

// Helper to shade color
function shadeColor(color: string, percent: number): string {
  const num = parseInt(color.replace('#', ''), 16);
  const amt = Math.round(2.55 * percent);
  const R = Math.max(0, Math.min(255, (num >> 16) + amt));
  const G = Math.max(0, Math.min(255, ((num >> 8) & 0x00FF) + amt));
  const B = Math.max(0, Math.min(255, (num & 0x0000FF) + amt));
  return '#' + (0x1000000 + R * 0x10000 + G * 0x100 + B).toString(16).slice(1);
}

// Create element helper
function createElement(html: string): HTMLElement {
  const template = document.createElement('template');
  template.innerHTML = html.trim();
  return template.content.firstElementChild as HTMLElement;
}

// Render the widget button
function renderButton(): HTMLElement {
  const primaryColor = state.config?.widget_primary_color || '#3B82F6';
  const button = createElement(`
    <button class="widget-button" aria-label="Open chat" style="background-color: ${primaryColor};">
      ${Icons.bot}
    </button>
  `);
  button.addEventListener('click', () => {
    state.isOpen = true;
    render();
  });
  return button;
}

// Render the chat window
function renderChatWindow(): HTMLElement | null {
  if (!state.isOpen || !state.config) return null;

  const primaryColor = state.config.widget_primary_color;

  const container = createElement(`<div class="widget-window" role="dialog" aria-label="Chat" aria-modal="true"></div>`);

  // Header
  const header = createElement(`
    <header class="widget-header" style="background-color: ${primaryColor};">
      <h2 class="widget-title">${escapeHtml(state.config.widget_title)}</h2>
      <button class="widget-close" aria-label="Close chat">${Icons.close}</button>
    </header>
  `);
  header.querySelector('.widget-close')?.addEventListener('click', () => {
    state.isOpen = false;
    render();
  });
  container.appendChild(header);

  // Error
  if (state.error) {
    const errorDiv = createElement(`
      <div class="widget-error" role="alert">
        ${Icons.error}
        ${escapeHtml(state.error)}
      </div>
    `);
    container.appendChild(errorDiv);
  }

  // Messages
  const messagesDiv = createElement(`<div class="widget-messages" role="log" aria-live="polite"></div>`);

  if (state.messages.length === 0) {
    const welcome = createElement(`
      <div class="widget-welcome">
        <div class="widget-welcome-icon">${Icons.bot}</div>
        <p class="widget-welcome-text">${escapeHtml(state.config.workspace_name)}</p>
        <p class="widget-welcome-subtext">${escapeHtml(state.config.widget_welcome_message)}</p>
      </div>
    `);
    messagesDiv.appendChild(welcome);
  } else {
    state.messages.forEach((message, _index) => {
      const msgDiv = createElement(`
        <div class="widget-message ${message.role}">
          <div class="widget-avatar">${message.role === 'user' ? Icons.user : Icons.bot}</div>
          <div class="widget-bubble"></div>
        </div>
      `);
      const bubble = msgDiv.querySelector('.widget-bubble')!;
      bubble.innerHTML = formatMessage(message.content);

      if (message.citations && message.citations.length > 0) {
        const citationsDiv = createElement(`<div class="widget-citations"></div>`);
        message.citations.forEach((citation) => {
          const citationDiv = createElement(`
            <div class="widget-citation">
              <div class="widget-citation-header">
                <span>Source: ${escapeHtml(citation.question)}</span>
                <span class="widget-citation-score">${Math.round(citation.relevance_score * 100)}%</span>
              </div>
              <div class="widget-citation-snippet">${escapeHtml(citation.answer.slice(0, 200))}...</div>
            </div>
          `);
          citationsDiv.appendChild(citationDiv);
        });
        bubble.appendChild(citationsDiv);
      }

      messagesDiv.appendChild(msgDiv);
    });
  }

  // Typing indicator
  if (state.isSending) {
    const typingDiv = createElement(`
      <div class="widget-typing" aria-label="AI is typing">
        ${Icons.typing}
      </div>
    `);
    messagesDiv.appendChild(typingDiv);
  }

  // Scroll anchor
  const anchor = document.createElement('div');
  messagesDiv.appendChild(anchor);

  container.appendChild(messagesDiv);

  // Scroll to bottom
  setTimeout(() => {
    anchor.scrollIntoView({ behavior: 'smooth' });
  }, 0);

  // Input form
  const form = createElement(`
    <form class="widget-input-area">
      <div class="widget-input-wrapper">
        <input
          type="text"
          class="widget-input"
          placeholder="Type a message..."
          ${state.isSending ? 'disabled' : ''}
          aria-label="Message"
        />
        <button
          type="submit"
          class="widget-send"
          ${!state.inputValue.trim() || state.isSending ? 'disabled' : ''}
          aria-label="Send message"
          style="background-color: ${primaryColor};"
        >
          ${Icons.send}
        </button>
      </div>
    </form>
  `);

  const input = form.querySelector('.widget-input') as HTMLInputElement;
  const sendBtn = form.querySelector('.widget-send') as HTMLButtonElement;

  input.value = state.inputValue;
  input.addEventListener('input', (e) => {
    state.inputValue = (e.target as HTMLInputElement).value;
    sendBtn.disabled = !state.inputValue.trim() || state.isSending;
  });

  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  });

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    handleSubmit();
  });

  container.appendChild(form);

  return container;
}

// Handle form submission
async function handleSubmit(): Promise<void> {
  if (!state.inputValue.trim() || state.isSending || !state.config) return;

  const userMessage = state.inputValue;
  state.inputValue = '';
  state.error = null;

  // Add user message
  state.messages.push({ role: 'user', content: userMessage });
  state.isSending = true;
  render();

  try {
    const response = await fetch(`${apiUrl}/api/v1/widget/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Widget-Key': widgetKey,
      },
      body: JSON.stringify({
        message: userMessage,
        session_id: state.sessionId,
        widget_key: widgetKey,
      }),
    });

    if (!response.ok) {
      throw new Error('Failed to send message');
    }

    const data: WidgetChatResponse = await response.json();

    // Update session ID
    state.sessionId = data.session_id;

    // Add assistant message with citations
    const citations: Citation[] = data.citations.map((c) => ({
      faq_id: c.faq_id,
      question: c.question,
      answer: c.answer,
      relevance_score: c.relevance_score,
    }));

    state.messages.push({ role: 'assistant', content: data.message, citations });
  } catch (err) {
    state.error = 'Failed to send message. Please try again.';
    console.error('Widget chat error:', err);
  } finally {
    state.isSending = false;
    render();
  }
}

// Escape HTML
function escapeHtml(text: string): string {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

// Main render function
function render(): void {
  if (!shadowRoot) return;

  // Clear shadow root except styles
  const styles = shadowRoot.querySelector('style');
  shadowRoot.innerHTML = '';
  if (styles) shadowRoot.appendChild(styles);

  // Render button
  const button = renderButton();
  shadowRoot.appendChild(button);

  // Render chat window if open
  if (state.isOpen) {
    const chatWindow = renderChatWindow();
    if (chatWindow) shadowRoot.appendChild(chatWindow);
  }
}

// Initialize widget from script tag
async function initWidget(): Promise<void> {
  const script = document.currentScript as HTMLScriptElement | null;
  if (!script) {
    console.error('ATG_FAQChatbot Widget: Could not find script tag');
    return;
  }

  widgetKey = script.getAttribute('data-widget-key') || '';
  apiUrl = script.getAttribute('data-api-url') || '';
  const position = script.getAttribute('data-position') || 'bottom-right';
  const theme = script.getAttribute('data-theme') || 'auto';
  const primaryColor = script.getAttribute('data-primary-color') || '#3B82F6';

  if (!widgetKey) {
    console.error('ATG_FAQChatbot Widget: Missing data-widget-key attribute');
    return;
  }

  // Create shadow host
  widgetHost = document.createElement('div');
  widgetHost.id = 'atg-faqchatbot-widget-host';
  // Position styles
  const positions: Record<string, Record<string, string>> = {
    'bottom-right': { bottom: '20px', right: '20px' },
    'bottom-left': { bottom: '20px', left: '20px' },
    'top-right': { top: '20px', right: '20px' },
    'top-left': { top: '20px', left: '20px' },
  };
  Object.assign(widgetHost.style, {
    position: 'fixed',
    zIndex: '2147483647',
    ...positions[position],
  });
  document.body.appendChild(widgetHost);

  // Create shadow root
  shadowRoot = widgetHost.attachShadow({ mode: 'open' });

  // Add styles to shadow root
  const style = document.createElement('style');
  style.textContent = `
    :host {
      --widget-primary: ${primaryColor};
      --widget-primary-hover: ${shadeColor(primaryColor, -20)};
      all: initial;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      -webkit-font-smoothing: antialiased;
      -moz-osx-font-smoothing: grayscale;
    }
    * { box-sizing: border-box; }
  `;
  shadowRoot.appendChild(style);

  // Fetch config and render
  try {
    const response = await fetch(`${apiUrl}/api/v1/widget/config/${widgetKey}`);
    if (!response.ok) throw new Error('Failed to load config');
    const config: WidgetConfig = await response.json();

    // Override config with script attributes
    if (position) config.widget_position = position;
    if (theme) config.widget_theme = theme;
    if (primaryColor) config.widget_primary_color = primaryColor;

    state.config = config;
    render();
  } catch (err) {
    console.error('ATG_FAQChatbot Widget: Failed to load config', err);
  }
}

// Auto-initialize when script loads
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initWidget);
} else {
  initWidget();
}

// Export for manual initialization
declare global {
  interface Window {
    ATG_FAQChatbot: {
      init: (options: { widgetKey: string; apiUrl?: string; position?: string; theme?: string; primaryColor?: string }) => void;
    };
    CiteFAQ: {
      init: (options: { widgetKey: string; apiUrl?: string; position?: string; theme?: string; primaryColor?: string }) => void;
    };
  }
}

const initFunction = (options: { widgetKey: string; apiUrl?: string; position?: string; theme?: string; primaryColor?: string }) => {
  const script = document.createElement('script');
  script.src = (document.currentScript as HTMLScriptElement)?.src || '';
  script.setAttribute('data-widget-key', options.widgetKey);
  if (options.apiUrl) script.setAttribute('data-api-url', options.apiUrl);
  if (options.position) script.setAttribute('data-position', options.position);
  if (options.theme) script.setAttribute('data-theme', options.theme);
  if (options.primaryColor) script.setAttribute('data-primary-color', options.primaryColor);
  document.body.appendChild(script);
};

window.ATG_FAQChatbot = { init: initFunction };
window.CiteFAQ = { init: initFunction };

export { initWidget };