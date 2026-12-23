/**
 * Chat interface component for the dashboard.
 */
import React, { useState, useRef, useEffect } from 'react';
import { useChat } from '../hooks/useChat';
import { useWorkspaces } from '../hooks/useWorkspaces';
import { Send, Bot, User, Copy, Sparkles } from 'lucide-react';
import { clsx } from 'clsx';
import type { Citation } from '../types';

interface ChatInterfaceProps {
  workspaceId?: number;
  isWidget?: boolean;
  onMinimize?: () => void;
}

export const ChatInterface: React.FC<ChatInterfaceProps> = ({
  workspaceId: propWorkspaceId,
  isWidget = false,
  onMinimize,
}) => {
  const { currentWorkspace } = useWorkspaces();
  const workspaceId = propWorkspaceId ?? currentWorkspace?.id ?? null;

  const {
    messages,
    isSending,
    error,
    sendMessage,
    currentSession,
    clearCurrentSession,
  } = useChat(workspaceId);

  const [input, setInput] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Focus textarea on mount
  useEffect(() => {
    textareaRef.current?.focus();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isSending) return;

    const message = input;
    setInput('');
    await sendMessage(message, currentSession?.id);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
  };

  const formatMessage = (content: string) => {
    // Simple markdown-like formatting
    return content
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      .replace(/`(.*?)`/g, '<code class="bg-gray-100 px-1.5 py-0.5 rounded text-sm font-mono">$1</code>')
      .replace(/\n/g, '<br />');
  };

  if (!workspaceId) {
    return (
      <div className="flex flex-col h-full items-center justify-center text-center p-8">
        <Sparkles className="w-16 h-16 text-gray-300 mb-4" />
        <h3 className="text-lg font-medium text-gray-900 mb-2">Select a workspace</h3>
        <p className="text-gray-500">Choose a workspace from the sidebar to start chatting</p>
      </div>
    );
  }

  return (
    <div className={clsx('flex flex-col h-full bg-white rounded-xl border border-gray-200 overflow-hidden', isWidget && 'fixed bottom-4 right-4 w-96 h-[500px] z-50 shadow-xl')}>
      {/* Header */}
      {!isWidget && (
        <div className="flex items-center justify-between px-4 py-3 border-b border-gray-200">
          <div className="flex items-center gap-2">
            <Bot className="w-5 h-5 text-primary-600" />
            <h3 className="font-semibold text-gray-900">Chat</h3>
            {currentSession && (
              <span className="text-xs text-gray-500 bg-gray-100 px-2 py-0.5 rounded">
                Session: {currentSession.id}
              </span>
            )}
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={clearCurrentSession}
              className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
              title="New chat"
            >
              <Bot className="w-4 h-4" />
            </button>
            {onMinimize && (
              <button
                onClick={onMinimize}
                className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
                title="Minimize"
              >
                <span className="sr-only">Minimize</span>
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 12H4" />
                </svg>
              </button>
            )}
          </div>
        </div>
      )}

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 scrollbar-thin">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full text-center text-gray-500">
            <Bot className="w-12 h-12 mb-3 opacity-50" />
            <p className="text-sm">Start a conversation by asking a question</p>
          </div>
        )}

        {messages.map((message, index) => (
          <div
            key={`${message.id}-${index}`}
            className={clsx(
              'flex gap-3',
              message.role === 'user' ? 'flex-row-reverse' : 'flex-row'
            )}
          >
            <div
              className={clsx(
                'w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0',
                message.role === 'user'
                  ? 'bg-primary-100 text-primary-700'
                  : 'bg-gray-100 text-gray-600'
              )}
            >
              {message.role === 'user' ? (
                <User className="w-4 h-4" />
              ) : (
                <Bot className="w-4 h-4" />
              )}
            </div>

            <div
              className={clsx(
                'max-w-[80%] px-4 py-2 rounded-2xl',
                message.role === 'user'
                  ? 'bg-primary-600 text-white rounded-br-md'
                  : 'bg-gray-100 text-gray-900 rounded-bl-md'
              )}
            >
              <div
                className="prose prose-sm max-w-none"
                dangerouslySetInnerHTML={{ __html: formatMessage(message.content) }}
              />

              {/* Citations */}
              {message.citations && message.citations.length > 0 && (
                <div className="mt-2 space-y-1">
                  {message.citations.map((citation: Citation) => (
                    <div
                      key={citation.id}
                      className={clsx(
                        'text-xs px-2 py-1 rounded bg-white/50 border',
                        message.role === 'user' ? 'border-primary-200' : 'border-gray-200'
                      )}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-medium">
                          Source: {citation.faq_question}
                        </span>
                        <span className="text-gray-500">
                          {Math.round(citation.relevance_score * 100)}% match
                        </span>
                      </div>
                      <div className="flex items-center gap-1 mt-1">
                        <span className="text-gray-600 line-clamp-2">{citation.snippet}</span>
                        <button
                          onClick={() => copyToClipboard(citation.snippet)}
                          className="p-1 text-gray-400 hover:text-gray-600"
                          title="Copy"
                        >
                          <Copy className="w-3 h-3" />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}

        {/* Typing indicator */}
        {isSending && (
          <div className="flex gap-3">
            <div className="w-8 h-8 rounded-full bg-gray-100 flex items-center justify-center flex-shrink-0">
              <Bot className="w-4 h-4 text-gray-600" />
            </div>
            <div className="px-4 py-2 bg-gray-100 rounded-2xl rounded-bl-md">
              <div className="flex gap-1">
                <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Error */}
      {error && (
        <div className="px-4 py-2 bg-red-50 border-t border-red-200">
          <div className="flex items-center gap-2 text-red-700 text-sm">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
            {error}
          </div>
        </div>
      )}

      {/* Input */}
      <form onSubmit={handleSubmit} className="p-4 border-t border-gray-200">
        <div className="flex gap-2">
          <textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask a question..."
            className="flex-1 resize-none px-4 py-2 text-sm border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            rows={1}
            disabled={isSending}
          />
          <button
            type="submit"
            disabled={!input.trim() || isSending}
            className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center gap-2"
          >
            <Send className="w-4 h-4" />
            <span className="hidden sm:inline">Send</span>
          </button>
        </div>
        <p className="mt-2 text-xs text-gray-500 text-center">
          Powered by CiteFAQ • Press Enter to send, Shift+Enter for new line
        </p>
      </form>
    </div>
  );
};