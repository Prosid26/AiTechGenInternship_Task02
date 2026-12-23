/**
 * Handoff Tickets component for managing escalated conversations.
 */
import React, { useState, useEffect } from 'react';
import { useHandoffs } from '../hooks/useHandoffs';
import { useWorkspaces } from '../hooks/useWorkspaces';
import {
  TicketPlus, TicketX, UserPlus, MoreVertical, MessageSquare, AlertTriangle,
  Clock, Loader2, Search, Filter, ChevronDown, Mail, Phone, User, Tag, CheckCircle
} from 'lucide-react';
import { clsx } from 'clsx';
import type { HandoffTicket, HandoffStatus, HandoffPriority } from '../types';

interface HandoffTicketsProps {
  chatbotId?: number;
}

export const HandoffTickets: React.FC<HandoffTicketsProps> = ({ chatbotId: propChatbotId }) => {
  const { currentWorkspace } = useWorkspaces();
  const chatbotId = propChatbotId ?? currentWorkspace?.id ?? null;

  const { tickets, openTickets, isLoading, error, fetchTickets, updateTicket, assignTicket, resolveTicket, getTicket } = useHandoffs(chatbotId);

  const [statusFilter, setStatusFilter] = useState<HandoffStatus | 'all'>('all');
  const [priorityFilter, setPriorityFilter] = useState<HandoffPriority | 'all'>('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedTicket, setSelectedTicket] = useState<HandoffTicket | null>(null);
  const [showDetailModal, setShowDetailModal] = useState(false);
  const [showAssignModal, setShowAssignModal] = useState(false);
  const [showResolveModal, setShowResolveModal] = useState(false);
  const [assignUserId, setAssignUserId] = useState('');
  const [resolveData, setResolveData] = useState({ resolution: '', summary: '' });

  useEffect(() => {
    if (chatbotId) {
      fetchTickets();
    }
  }, [chatbotId, fetchTickets]);

  const filteredTickets = tickets.filter(ticket => {
    const matchesSearch = ticket.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      ticket.description?.toLowerCase().includes(searchQuery.toLowerCase()) ||
      ticket.contact_email?.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesStatus = statusFilter === 'all' || ticket.status === statusFilter;
    const matchesPriority = priorityFilter === 'all' || ticket.priority === priorityFilter;
    return matchesSearch && matchesStatus && matchesPriority;
  });

  const getStatusBadge = (status: HandoffStatus) => {
    const styles = {
      open: 'bg-blue-100 text-blue-800',
      in_progress: 'bg-yellow-100 text-yellow-800',
      resolved: 'bg-green-100 text-green-800',
      closed: 'bg-gray-100 text-gray-800',
    };
    return (
      <span className={clsx('badge', styles[status])}>
        {status.replace('_', ' ')}
      </span>
    );
  };

  const getPriorityBadge = (priority: HandoffPriority) => {
    const styles = {
      low: 'bg-gray-100 text-gray-800',
      medium: 'bg-blue-100 text-blue-800',
      high: 'bg-orange-100 text-orange-800',
      urgent: 'bg-red-100 text-red-800',
    };
    const icons = {
      low: Clock,
      medium: AlertTriangle,
      high: AlertTriangle,
      urgent: AlertTriangle,
    };
    const Icon = icons[priority];
    return (
      <span className={clsx('badge flex items-center gap-1', styles[priority])}>
        <Icon className="w-3 h-3" />
        {priority.charAt(0).toUpperCase() + priority.slice(1)}
      </span>
    );
  };

  const handleOpenDetail = (ticket: HandoffTicket) => {
    setSelectedTicket(ticket);
    setShowDetailModal(true);
  };

  const handleAssign = async (ticketId: number) => {
    if (!assignUserId) return;
    try {
      await assignTicket(ticketId, parseInt(assignUserId));
      setShowAssignModal(false);
      setAssignUserId('');
    } catch (err) {
      // Error handled by hook
    }
  };

  const handleResolve = async (ticketId: number) => {
    if (!resolveData.resolution.trim()) return;
    try {
      await resolveTicket(ticketId, resolveData.resolution, resolveData.summary);
      setShowResolveModal(false);
      setResolveData({ resolution: '', summary: '' });
    } catch (err) {
      // Error handled by hook
    }
  };

  const handleUpdateStatus = async (ticketId: number, status: HandoffStatus) => {
    try {
      await updateTicket(ticketId, { status });
    } catch (err) {
      // Error handled by hook
    }
  };

  if (!chatbotId) {
    return (
      <div className="text-center p-8 text-gray-500">
        <TicketPlus className="w-12 h-12 mx-auto mb-4 text-gray-300" />
        <p>Select a workspace to manage handoff tickets</p>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Handoff Tickets</h2>
          <p className="text-gray-500 mt-1">Manage escalated conversations</p>
        </div>
        <div className="flex gap-2">
          <span className={clsx('badge', openTickets.length > 0 ? 'bg-red-100 text-red-800' : 'bg-gray-100 text-gray-600')}>
            {openTickets.length} Open
          </span>
        </div>
      </div>

      {/* Filters */}
      <div className="flex flex-col sm:flex-row gap-4 mb-6 p-4 bg-gray-50 rounded-lg">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search tickets..."
            className="input pl-10"
          />
        </div>
        <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value as HandoffStatus | 'all')} className="input">
          <option value="all">All Statuses</option>
          <option value="open">Open</option>
          <option value="in_progress">In Progress</option>
          <option value="resolved">Resolved</option>
          <option value="closed">Closed</option>
        </select>
        <select value={priorityFilter} onChange={(e) => setPriorityFilter(e.target.value as HandoffPriority | 'all')} className="input">
          <option value="all">All Priorities</option>
          <option value="urgent">Urgent</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
      </div>

      {/* Tickets List */}
      <div className="flex-1 overflow-y-auto">
        {isLoading && (
          <div className="flex items-center justify-center h-64">
            <Loader2 className="w-8 h-8 text-primary-600 animate-spin" />
          </div>
        )}

        {error && (
          <div className="p-4 text-center text-red-600 bg-red-50 rounded-lg">
            {error}
          </div>
        )}

        {!isLoading && filteredTickets.length === 0 && (
          <div className="flex flex-col items-center justify-center h-64 text-gray-500">
            <TicketX className="w-12 h-12 mb-4 opacity-50" />
            <p className="text-lg">No tickets found</p>
            <p className="text-sm">Tickets will appear when users request handoff</p>
          </div>
        )}

        <div className="divide-y divide-gray-200">
          {filteredTickets.map(ticket => (
            <div key={ticket.id} className="p-4 hover:bg-gray-50 transition-colors cursor-pointer" onClick={() => handleOpenDetail(ticket)}>
              <div className="flex items-start gap-4">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <h4 className="font-medium text-gray-900 truncate">{ticket.title}</h4>
                    {getStatusBadge(ticket.status)}
                    {getPriorityBadge(ticket.priority)}
                  </div>

                  {ticket.description && (
                    <p className="text-gray-600 text-sm mb-2 line-clamp-1">{ticket.description}</p>
                  )}

                  <div className="flex flex-wrap items-center gap-3 text-sm text-gray-500">
                    {ticket.contact_name && (
                      <span className="flex items-center gap-1">
                        <User className="w-3 h-3" />
                        {ticket.contact_name}
                      </span>
                    )}
                    {ticket.contact_email && (
                      <span className="flex items-center gap-1">
                        <Mail className="w-3 h-3" />
                        {ticket.contact_email}
                      </span>
                    )}
                    {ticket.contact_phone && (
                      <span className="flex items-center gap-1">
                        <Phone className="w-3 h-3" />
                        {ticket.contact_phone}
                      </span>
                    )}
                    {ticket.tags && ticket.tags.length > 0 && (
                      <span className="flex items-center gap-1">
                        <Tag className="w-3 h-3" />
                        {ticket.tags.join(', ')}
                      </span>
                    )}
                    <span className="flex items-center gap-1">
                      <Clock className="w-3 h-3" />
                      {new Date(ticket.created_at).toLocaleString()}
                    </span>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  <MessageSquare className="w-5 h-5 text-gray-400" />
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Detail Modal */}
      {showDetailModal && selectedTicket && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
          <div className="bg-white rounded-xl shadow-xl max-w-3xl w-full max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between p-4 border-b border-gray-200">
              <h3 className="text-lg font-semibold text-gray-900">Ticket Details</h3>
              <button
                onClick={() => setShowDetailModal(false)}
                className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <div className="p-4 space-y-6">
              {/* Header Info */}
              <div className="flex flex-wrap items-center gap-3">
                <h4 className="text-xl font-semibold text-gray-900">{selectedTicket.title}</h4>
                {getStatusBadge(selectedTicket.status)}
                {getPriorityBadge(selectedTicket.priority)}
              </div>

              {selectedTicket.description && (
                <div className="border-t border-gray-200 pt-4">
                  <h5 className="font-medium text-gray-900 mb-2">Description</h5>
                  <p className="text-gray-600">{selectedTicket.description}</p>
                </div>
              )}

              {/* Contact Info */}
              {(selectedTicket.contact_name || selectedTicket.contact_email || selectedTicket.contact_phone) && (
                <div className="border-t border-gray-200 pt-4">
                  <h5 className="font-medium text-gray-900 mb-3">Contact Information</h5>
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                    {selectedTicket.contact_name && (
                      <div className="flex items-center gap-2 p-3 bg-gray-50 rounded-lg">
                        <User className="w-5 h-5 text-gray-400" />
                        <div>
                          <p className="text-sm text-gray-500">Name</p>
                          <p className="font-medium">{selectedTicket.contact_name}</p>
                        </div>
                      </div>
                    )}
                    {selectedTicket.contact_email && (
                      <div className="flex items-center gap-2 p-3 bg-gray-50 rounded-lg">
                        <Mail className="w-5 h-5 text-gray-400" />
                        <div>
                          <p className="text-sm text-gray-500">Email</p>
                          <p className="font-medium">{selectedTicket.contact_email}</p>
                        </div>
                      </div>
                    )}
                    {selectedTicket.contact_phone && (
                      <div className="flex items-center gap-2 p-3 bg-gray-50 rounded-lg">
                        <Phone className="w-5 h-5 text-gray-400" />
                        <div>
                          <p className="text-sm text-gray-500">Phone</p>
                          <p className="font-medium">{selectedTicket.contact_phone}</p>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              )}

              {/* Conversation Context */}
              {(selectedTicket.user_question || selectedTicket.bot_response) && (
                <div className="border-t border-gray-200 pt-4">
                  <h5 className="font-medium text-gray-900 mb-3">Conversation Context</h5>
                  <div className="space-y-3">
                    {selectedTicket.user_question && (
                      <div className="bg-blue-50 p-3 rounded-lg">
                        <p className="text-sm text-blue-700 font-medium">User Question</p>
                        <p className="text-gray-900 mt-1">{selectedTicket.user_question}</p>
                      </div>
                    )}
                    {selectedTicket.bot_response && (
                      <div className="bg-gray-100 p-3 rounded-lg">
                        <p className="text-sm text-gray-700 font-medium">Bot Response</p>
                        <p className="text-gray-900 mt-1">{selectedTicket.bot_response}</p>
                      </div>
                    )}
                  </div>
                </div>
              )}

              {/* Resolution */}
              {selectedTicket.resolution && (
                <div className="border-t border-gray-200 pt-4 bg-green-50 rounded-lg p-4">
                  <h5 className="font-medium text-green-800 mb-2 flex items-center gap-2">
                    <CheckCircle className="w-5 h-5" />
                    Resolution
                  </h5>
                  <p className="text-green-700">{selectedTicket.resolution}</p>
                  {selectedTicket.resolution_summary && (
                    <p className="text-sm text-green-600 mt-1">{selectedTicket.resolution_summary}</p>
                  )}
                  {selectedTicket.resolved_at && (
                    <p className="text-xs text-green-500 mt-2">Resolved: {new Date(selectedTicket.resolved_at).toLocaleString()}</p>
                  )}
                </div>
              )}

              {/* Metadata */}
              <div className="border-t border-gray-200 pt-4">
                <h5 className="font-medium text-gray-900 mb-3">Ticket Information</h5>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-sm">
                  <div>
                    <p className="text-gray-500">Ticket ID</p>
                    <p className="font-mono">{selectedTicket.id}</p>
                  </div>
                  <div>
                    <p className="text-gray-500">Created</p>
                    <p>{new Date(selectedTicket.created_at).toLocaleString()}</p>
                  </div>
                  <div>
                    <p className="text-gray-500">Updated</p>
                    <p>{new Date(selectedTicket.updated_at).toLocaleString()}</p>
                  </div>
                  <div>
                    <p className="text-gray-500">Assigned To</p>
                    <p>{selectedTicket.assigned_to ? `User #${selectedTicket.assigned_to}` : 'Unassigned'}</p>
                  </div>
                </div>
              </div>

              {/* Actions */}
              <div className="flex flex-wrap gap-3 pt-4 border-t border-gray-200">
                {selectedTicket.status === 'open' && (
                  <>
                    <button
                      onClick={() => { setShowAssignModal(true); setAssignUserId(''); }}
                      className="btn-secondary"
                    >
                      <UserPlus className="w-4 h-4 mr-2" />
                      Assign
                    </button>
                    <button
                      onClick={() => handleUpdateStatus(selectedTicket.id, 'in_progress')}
                      className="btn-primary"
                    >
                      Start Work
                    </button>
                  </>
                )}
                {selectedTicket.status === 'in_progress' && (
                  <button
                    onClick={() => setShowResolveModal(true)}
                    className="btn-success"
                  >
                    <CheckCircle className="w-4 h-4 mr-2" />
                    Resolve
                  </button>
                )}
                {selectedTicket.status === 'resolved' && (
                  <button
                    onClick={() => handleUpdateStatus(selectedTicket.id, 'closed')}
                    className="btn-secondary"
                  >
                    Close Ticket
                  </button>
                )}
                {selectedTicket.status !== 'open' && selectedTicket.status !== 'closed' && (
                  <button
                    onClick={() => handleUpdateStatus(selectedTicket.id, 'open')}
                    className="btn-secondary text-gray-600 border-gray-300"
                  >
                    Reopen
                  </button>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Assign Modal */}
      {showAssignModal && selectedTicket && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
          <div className="bg-white rounded-xl shadow-xl max-w-md w-full">
            <div className="flex items-center justify-between p-4 border-b border-gray-200">
              <h3 className="text-lg font-semibold text-gray-900">Assign Ticket</h3>
              <button
                onClick={() => setShowAssignModal(false)}
                className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            <div className="p-4 space-y-4">
              <p className="text-gray-600">Enter the user ID to assign this ticket to:</p>
              <input
                type="number"
                value={assignUserId}
                onChange={(e) => setAssignUserId(e.target.value)}
                className="input"
                placeholder="User ID"
                min={1}
              />
              <div className="flex justify-end gap-3 pt-4 border-t border-gray-200">
                <button onClick={() => setShowAssignModal(false)} className="btn-secondary">Cancel</button>
                <button onClick={() => handleAssign(selectedTicket.id)} className="btn-primary">Assign</button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Resolve Modal */}
      {showResolveModal && selectedTicket && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
          <div className="bg-white rounded-xl shadow-xl max-w-md w-full">
            <div className="flex items-center justify-between p-4 border-b border-gray-200">
              <h3 className="text-lg font-semibold text-gray-900">Resolve Ticket</h3>
              <button
                onClick={() => { setShowResolveModal(false); setResolveData({ resolution: '', summary: '' }); }}
                className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            <div className="p-4 space-y-4">
              <div>
                <label className="label">Resolution *</label>
                <textarea
                  value={resolveData.resolution}
                  onChange={(e) => setResolveData(prev => ({ ...prev, resolution: e.target.value }))}
                  className="input"
                  rows={3}
                  placeholder="Describe how this issue was resolved..."
                  required
                />
              </div>
              <div>
                <label className="label">Summary (optional)</label>
                <textarea
                  value={resolveData.summary}
                  onChange={(e) => setResolveData(prev => ({ ...prev, summary: e.target.value }))}
                  className="input"
                  rows={2}
                  placeholder="Brief summary for reporting..."
                />
              </div>
              <div className="flex justify-end gap-3 pt-4 border-t border-gray-200">
                <button
                  onClick={() => { setShowResolveModal(false); setResolveData({ resolution: '', summary: '' }); }}
                  className="btn-secondary"
                >
                  Cancel
                </button>
                <button onClick={() => handleResolve(selectedTicket.id)} className="btn-success">
                  <CheckCircle className="w-4 h-4 mr-2" />
                  Resolve
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};