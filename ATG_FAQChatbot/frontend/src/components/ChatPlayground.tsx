/**
 * Enhanced Test Chat Playground component with citations, confidence scores, and fallback indicators.
 */
import React, { useState, useRef, useEffect, useCallback } from 'react';
import { useChat } from '../hooks/useChat';
import { useWorkspaces } from '../hooks/useWorkspaces';
import { Send, Bot, User, Copy, Check, Loader2, Sparkles, AlertTriangle,
  Shield, ExternalLink, BarChart2, Flag, MessageSquare } from 'lucide-react';
import { clsx } from 'clsx';
import type { ChatMessage, Citation } from '../types';

interface ChatPlaygroundProps {
  workspaceId?: number;
}

export const ChatPlayground: React.FC<ChatPlaygroundProps> = ({ workspaceId: propWorkspaceId }) => {
  const { currentWorkspace } = useWorkspaces();
  const workspaceId = propWorkspaceId ?? currentWorkspace?.id ?? null;

  const {
    messages,
    isSending,
    error,
    sendMessage,
    currentSession,
    fetchSession,
    clearCurrentSession,
  } = useChat(workspaceId);

  const [input, setInput] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const [showCitations, setShowCitations] = useState(true);
  const [selectedMessage, setSelectedMessage] = useState<ChatMessage | null>(null);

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

  const getConfidenceColor = (score: number) => {
    if (score >= 0.8) return 'text-green-600 bg-green-100';
    if (score >= 0.6) return 'text-yellow-600 bg-yellow-100';
    if (score >= 0.4) return 'text-orange-600 bg-orange-100';
    return 'text-red-600 bg-red-100';
  };

  const getConfidenceLabel = (score: number) => {
    if (score >= 0.8) return 'High';
    if (score >= 0.6) return 'Medium';
    if (score >= 0.4) return 'Low';
    return 'Very Low';
  };

  if (!workspaceId) {
    return (
      <div className="flex flex-col h-full items-center justify-center text-center p-8">
        <Sparkles className="w-16 h-16 text-gray-300 mb-4" />
        <h3 className="text-lg font-medium text-gray-900 mb-2">Select a workspace</h3>
        <p className="text-gray-500">Choose a workspace from the sidebar to start testing the chatbot</p>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full bg-white rounded-xl border border-gray-200 overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-gray-200">
        <div className="flex items-center gap-2">
          <Bot className="w-5 h-5 text-primary-600" />
          <h3 className="font-semibold text-gray-900">Test Chat Playground</h3>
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
            title="New conversation"
          >
            <MessageSquare className="w-4 h-4" />
          </button>
          <label className="flex items-center gap-2 text-sm text-gray-600 cursor-pointer">
            <input
              type="checkbox"
              checked={showCitations}
              onChange={(e) => setShowCitations(e.target.checked)}
              className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
            />
            Show Citations
          </label>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 scrollbar-thin">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full text-center text-gray-500">
            <Bot className="w-12 h-12 mb-3 opacity-50" />
            <p className="text-sm">Start a conversation by asking a question</p>
            <p className="text-xs text-gray-400 mt-1">Test your chatbot's responses and view citations</p>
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
                'max-w-[85%] px-4 py-2 rounded-2xl relative',
                message.role === 'user'
                  ? 'bg-primary-600 text-white rounded-br-md'
                  : 'bg-gray-100 text-gray-900 rounded-bl-md'
              )}
            >
              <div
                className="prose prose-sm max-w-none"
                dangerouslySetInnerHTML={{ __html: formatMessage(message.content) }}
              />

              {/* Confidence Score & Fallback Indicator for Assistant Messages */}
              {message.role === 'assistant' && (
                <div className="mt-2 flex items-center gap-2 flex-wrap">
                  {/* Confidence Score */}
                  {message.confidence !== undefined && (
                    <div className="flex items-center gap-1">
                      <BarChart2 className="w-3 h-3 text-gray-400" />
                      <span className={clsx(
                        'text-xs font-medium px-2 py-0.5 rounded',
                        getConfidenceColor(message.confidence || 0)
                      )}>
                        Confidence: {(message.confidence! * 100).toFixed(0)}% ({getConfidenceLabel(message.confidence || 0)})
                      </span>
                    </div>
                  )}

                  {/* Fallback Indicator */}
                  {message.is_fallback && (
                    <div className="flex items-center gap-1 text-xs px-2 py-0.5 rounded bg-yellow-100 text-yellow-800">
                      <AlertTriangle className="w-3 h-3" />
                      Fallback Response
                    </div>
                  )}

                  {/* Escalation Indicator */}
                  {message.escalated && (
                    <div className="flex items-center gap-1 text-xs px-2 py-0.5 rounded bg-red-100 text-red-800">
                      <Flag className="w-3 h-3" />
                      Escalated to Human
                    </div>
                  )}

                  {/* Model Info */}
                  {message.model && (
                    <span className="text-xs text-gray-500 px-2 py-0.5 rounded bg-gray-200">
                      {message.model}
                    </span>
                  )}
                </div>
              )}

              {/* Citations */}
              {showCitations && message.citations && message.citations.length > 0 && (
                <div className="mt-3 space-y-2 border-t border-gray-200 pt-3">
                  <div className="flex items-center gap-1 text-xs font-medium text-gray-500">
                    <Shield className="w-3 h-3" />
                    Sources ({message.citations.length})
                  </div>
                  {message.citations.map((citation: Citation) => (
                    <div
                      key={citation.id}
                      className={clsx(
                        'text-xs p-2 rounded border',
                        message.role === 'user' ? 'border-primary-200 bg-white/50' : 'border-gray-200 bg-white/50'
                      )}
                    >
                      <div className="flex items-center justify-between mb-1">
                        <span className="font-medium text-gray-900">
                          {citation.faq_question || `FAQ #${citation.faq_id}`}
                        </span>
                        {citation.relevance_score !== undefined && (
                          <span className={clsx(
                            'text-xs font-medium px-1.5 py-0.5 rounded',
                            getConfidenceColor(citation.relevance_score)
                          )}>
                            {(citation.relevance_score * 100).toFixed(0)}%
                          </span>
                        )}
                      </div>
                      <div className="flex items-start gap-2">
                        <div className="flex-1 min-w-0">
                          <p className="text-gray-600 line-clamp-2">{citation.snippet || citation.faq_answer}</p>
                          {citation.faq_version && (
                            <span className="text-xs text-gray-400">v{citation.faq_version}</span>
                          )}
                        </div>
                        <button
                          onClick={() => copyToClipboard(citation.snippet || citation.faq_answer || '')}
                          className="p-1 text-gray-400 hover:text-gray-600 flex-shrink-0"
                          title="Copy citation"
                        >
                          <Copy className="w-3 h-3" />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {/* Click to expand citations */}
              {!showCitations && message.citations && message.citations.length > 0 && (
                <button
                  onClick={() => setSelectedMessage(message)}
                  className="mt-2 text-xs text-primary-600 hover:text-primary-700 underline"
                >
                  View {message.citations.length} citation{message.citations.length > 1 ? 's' : ''}
                </button>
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
            <AlertTriangle className="w-4 h-4" />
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
            placeholder="Ask a question to test the chatbot..."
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

      {/* Citation Detail Modal */}
      {selectedMessage && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
          <div className="bg-white rounded-xl shadow-xl max-w-2xl w-full max-h-[80vh] overflow-y-auto">
            <div className="flex items-center justify-between p-4 border-b border-gray-200">
              <h3 className="text-lg font-semibold text-gray-900">Citations</h3>
              <button
                onClick={() => setSelectedMessage(null)}
                className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            <div className="p-4 space-y-3">
              {selectedMessage.citations?.map((citation: Citation) => (
                <div key={citation.id} className="p-4 border border-gray-200 rounded-lg">
                  <div className="flex items-center justify-between mb-2">
                    <h4 className="font-medium text-gray-900">{citation.faq_question || `FAQ #${citation.faq_id}`}</h4>
                    {citation.relevance_score !== undefined && (
                      <span className={clsx(
                        'text-xs font-medium px-2 py-0.5 rounded',
                        getConfidenceColor(citation.relevance_score)
                      )}>
                        {(citation.relevance_score * 100).toFixed(0)}% match
                      </span>
                    )}
                  </div>
                  <p className="text-gray-600 text-sm mb-2">{citation.snippet || citation.faq_answer}</p>
                  <div className="flex items-center gap-4 text-xs text-gray-500">
                    <span>FAQ ID: {citation.faq_id}</span>
                    {citation.faq_version && <span>Version: {citation.faq_version}</span>}
                    <span>Source: {citation.source_type || 'FAQ'}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};