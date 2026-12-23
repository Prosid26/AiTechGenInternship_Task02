/**
 * Ingestion Review component for reviewing pending_review items.
 */
import React, { useState, useEffect } from 'react';
import { useIngestion } from '../hooks/useIngestion';
import { useWorkspaces } from '../hooks/useWorkspaces';
import {
  Upload, FileText, Globe, Loader2, AlertTriangle, CheckCircle, XCircle,
  ChevronDown, ChevronUp, Search, Filter, MoreHorizontal, Eye, Edit2
} from 'lucide-react';
import { clsx } from 'clsx';
import type { IngestionReviewItem, IngestionReviewDecision, IngestionSourceType } from '../types';

interface IngestionReviewProps {
  chatbotId?: number;
}

export const IngestionReview: React.FC<IngestionReviewProps> = ({ chatbotId: propChatbotId }) => {
  const { currentWorkspace } = useWorkspaces();
  const chatbotId = propChatbotId ?? currentWorkspace?.id ?? null;

  const {
    jobs,
    reviewItems,
    isLoading,
    error,
    fetchJobs,
    fetchReviewItems,
    ingestCSV,
    ingestFile,
    ingestWebCrawl,
    decideReviewItem,
    bulkDecide
  } = useIngestion(chatbotId);

  const [activeTab, setActiveTab] = useState<'review' | 'jobs' | 'ingest'>('review');
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [riskFilter, setRiskFilter] = useState<string>('all');
  const [selectedItems, setSelectedItems] = useState<number[]>([]);
  const [showIngestModal, setShowIngestModal] = useState(false);
  const [ingestType, setIngestType] = useState<IngestionSourceType>('csv');
  const [ingestForm, setIngestForm] = useState({ name: '', file: null as File | null, url: '', maxPages: 100 });
  const [ingestLoading, setIngestLoading] = useState(false);

  useEffect(() => {
    if (chatbotId) {
      fetchReviewItems();
      fetchJobs();
    }
  }, [chatbotId, fetchReviewItems, fetchJobs]);

  const filteredItems = reviewItems.filter(item => {
    const matchesSearch = item.question.toLowerCase().includes(searchQuery.toLowerCase()) ||
      item.answer.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesStatus = statusFilter === 'all' || item.status === statusFilter;
    const matchesRisk = riskFilter === 'all' || item.risk_level === riskFilter;
    return matchesSearch && matchesStatus && matchesRisk;
  });

  const handleSelectAll = () => {
    if (selectedItems.length === filteredItems.length) {
      setSelectedItems([]);
    } else {
      setSelectedItems(filteredItems.map(item => item.id));
    }
  };

  const handleSelectItem = (id: number) => {
    setSelectedItems(prev => prev.includes(id) ? prev.filter(i => i !== id) : [...prev, id]);
  };

  const handleBulkAction = async (action: 'approve' | 'reject') => {
    if (selectedItems.length === 0) return;
    try {
      await bulkDecide(selectedItems, { action });
      setSelectedItems([]);
    } catch (err) {
      // Error handled by hook
    }
  };

  const handleSingleDecision = async (item: IngestionReviewItem, action: 'approve' | 'reject') => {
    try {
      await decideReviewItem(item.id, { action });
    } catch (err) {
      // Error handled by hook
    }
  };

  const handleIngest = async (e: React.FormEvent) => {
    e.preventDefault();
    setIngestLoading(true);
    try {
      if (ingestType === 'csv' && ingestForm.file) {
        await ingestCSV(ingestForm.file, ingestForm.name || 'CSV Import');
      } else if (ingestType === 'file' && ingestForm.file) {
        await ingestFile(ingestForm.file, ingestForm.name);
      } else if (ingestType === 'web_crawl' && ingestForm.url) {
        await ingestWebCrawl(ingestForm.url, ingestForm.maxPages, ingestForm.name);
      }
      setShowIngestModal(false);
      setIngestForm({ name: '', file: null, url: '', maxPages: 100 });
    } catch (err) {
      // Error handled by hook
    } finally {
      setIngestLoading(false);
    }
  };

  const getRiskBadge = (risk: 'low' | 'medium' | 'high') => {
    const styles = {
      low: 'bg-green-100 text-green-800',
      medium: 'bg-yellow-100 text-yellow-800',
      high: 'bg-red-100 text-red-800',
    };
    const icons = {
      low: CheckCircle,
      medium: AlertTriangle,
      high: XCircle,
    };
    const Icon = icons[risk];
    return (
      <span className={clsx('badge flex items-center gap-1', styles[risk])}>
        <Icon className="w-3 h-3" />
        {risk.charAt(0).toUpperCase() + risk.slice(1)} Risk
      </span>
    );
  };

  const getSourceIcon = (type: IngestionSourceType) => {
    switch (type) {
      case 'csv': return <FileText className="w-4 h-4" />;
      case 'file': return <Upload className="w-4 h-4" />;
      case 'web_crawl': return <Globe className="w-4 h-4" />;
    }
  };

  if (!chatbotId) {
    return (
      <div className="text-center p-8 text-gray-500">
        <Upload className="w-12 h-12 mx-auto mb-4 text-gray-300" />
        <p>Select a workspace to review ingestion items</p>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Ingestion Review</h2>
          <p className="text-gray-500 mt-1">Review and approve ingested content</p>
        </div>
        <button onClick={() => setShowIngestModal(true)} className="btn-primary">
          <Upload className="w-4 h-4 mr-2" />
          Ingest Content
        </button>
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-200 mb-6">
        <nav className="flex gap-8" aria-label="Ingestion sections">
          {[
            { id: 'ingest', label: 'Ingest', icon: Upload },
            { id: 'review', label: 'Pending Review', icon: AlertTriangle, count: reviewItems.filter(i => i.status === 'pending_review').length },
            { id: 'jobs', label: 'Jobs', icon: FileText },
          ].map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as typeof activeTab)}
              className={clsx(
                'flex items-center gap-2 pb-4 border-b-2 font-medium text-sm transition-colors',
                activeTab === tab.id
                  ? 'border-primary-600 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              )}
            >
              <tab.icon className="w-4 h-4" />
              {tab.label}
              {tab.count !== undefined && (
                <span className={clsx('badge', tab.count > 0 ? 'bg-red-100 text-red-800' : 'bg-gray-100 text-gray-600')}>
                  {tab.count}
                </span>
              )}
            </button>
          ))}
        </nav>
      </div>

      {/* Ingest Tab */}
      {activeTab === 'ingest' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* CSV Import */}
          <div className="card p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <FileText className="w-5 h-5 text-blue-600" />
              CSV Import
            </h3>
            <p className="text-gray-500 text-sm mb-4">Upload a CSV file with FAQ data (question, answer, category, tags, priority)</p>
            <button
              onClick={() => { setIngestType('csv'); setShowIngestModal(true); }}
              className="btn-secondary w-full"
            >
              <Upload className="w-4 h-4 mr-2" />
              Upload CSV
            </button>
          </div>

          {/* File Upload */}
          <div className="card p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <Upload className="w-5 h-5 text-green-600" />
              File Upload
            </h3>
            <p className="text-gray-500 text-sm mb-4">Upload documents (PDF, TXT, MD, DOCX) for automatic FAQ extraction</p>
            <button
              onClick={() => { setIngestType('file'); setShowIngestModal(true); }}
              className="btn-secondary w-full"
            >
              <Upload className="w-4 h-4 mr-2" />
              Upload File
            </button>
          </div>

          {/* Web Crawl */}
          <div className="card p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <Globe className="w-5 h-5 text-purple-600" />
              Web Crawl
            </h3>
            <p className="text-gray-500 text-sm mb-4">Crawl a website to extract FAQ content from pages</p>
            <button
              onClick={() => { setIngestType('web_crawl'); setShowIngestModal(true); }}
              className="btn-secondary w-full"
            >
              <Globe className="w-4 h-4 mr-2" />
              Start Crawl
            </button>
          </div>
        </div>
      )}

      {/* Review Tab */}
      {activeTab === 'review' && (
        <div className="flex-1 flex flex-col">
          {/* Filters */}
          <div className="flex flex-col sm:flex-row gap-4 mb-4 p-4 bg-gray-50 rounded-lg">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search questions, answers..."
                className="input pl-10"
              />
            </div>
            <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)} className="input">
              <option value="all">All Statuses</option>
              <option value="pending_review">Pending Review</option>
              <option value="approved">Approved</option>
              <option value="rejected">Rejected</option>
            </select>
            <select value={riskFilter} onChange={(e) => setRiskFilter(e.target.value)} className="input">
              <option value="all">All Risk Levels</option>
              <option value="high">High Risk</option>
              <option value="medium">Medium Risk</option>
              <option value="low">Low Risk</option>
            </select>
          </div>

          {/* Bulk Actions */}
          {selectedItems.length > 0 && (
            <div className="mb-4 p-3 bg-primary-50 border border-primary-200 rounded-lg flex items-center justify-between">
              <span className="text-sm font-medium text-primary-800">
                {selectedItems.length} item(s) selected
              </span>
              <div className="flex gap-2">
                <button onClick={() => handleBulkAction('approve')} className="btn-primary text-sm">
                  <CheckCircle className="w-3 h-3 mr-1" />
                  Approve All
                </button>
                <button onClick={() => handleBulkAction('reject')} className="btn-danger text-sm">
                  <XCircle className="w-3 h-3 mr-1" />
                  Reject All
                </button>
                <button onClick={() => setSelectedItems([])} className="btn-secondary text-sm">
                  Clear
                </button>
              </div>
            </div>
          )}

          {/* Items List */}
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

            {!isLoading && filteredItems.length === 0 && (
              <div className="flex flex-col items-center justify-center h-64 text-gray-500">
                <AlertTriangle className="w-12 h-12 mb-4 opacity-50" />
                <p className="text-lg">No review items found</p>
                <p className="text-sm">Ingest content to generate review items</p>
              </div>
            )}

            <div className="divide-y divide-gray-200">
              {filteredItems.map(item => (
                <div key={item.id} className="p-4 hover:bg-gray-50 transition-colors">
                  <div className="flex items-start gap-4">
                    <input
                      type="checkbox"
                      checked={selectedItems.includes(item.id)}
                      onChange={() => handleSelectItem(item.id)}
                      className="mt-1 w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
                    />
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-2">
                        {getSourceIcon(item.source_type)}
                        <span className="text-sm font-medium text-gray-500 capitalize">{item.source_type.replace('_', ' ')}</span>
                        {getRiskBadge(item.risk_level)}
                        <span className={clsx('badge', item.status === 'pending_review' ? 'badge-warning' : item.status === 'approved' ? 'badge-success' : 'badge-danger')}>
                          {item.status.replace('_', ' ')}
                        </span>
                      </div>

                      <h4 className="font-medium text-gray-900 mb-1">{item.question}</h4>
                      <p className="text-gray-600 text-sm mb-2 line-clamp-2">{item.answer}</p>

                      {item.risk_details && (
                        <div className="mb-2 p-2 bg-red-50 border border-red-200 rounded text-sm text-red-700">
                          <strong>Risk Details:</strong> {item.risk_details}
                        </div>
                      )}

                      <div className="flex items-center gap-2 text-xs text-gray-500">
                        <span>Source: {item.source_reference}</span>
                        {item.suggested_category && <span>• Category: {item.suggested_category}</span>}
                        {item.suggested_tags?.length && (
                          <span>• Tags: {item.suggested_tags.join(', ')}</span>
                        )}
                      </div>
                    </div>

                    <div className="flex items-center gap-2">
                      {item.status === 'pending_review' && (
                        <>
                          <button
                            onClick={() => handleSingleDecision(item, 'approve')}
                            className="btn-success text-sm"
                            title="Approve"
                          >
                            <CheckCircle className="w-4 h-4" />
                          </button>
                          <button
                            onClick={() => handleSingleDecision(item, 'reject')}
                            className="btn-danger text-sm"
                            title="Reject"
                          >
                            <XCircle className="w-4 h-4" />
                          </button>
                        </>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Jobs Tab */}
      {activeTab === 'jobs' && (
        <div className="flex-1 overflow-y-auto">
          {isLoading ? (
            <div className="flex items-center justify-center h-64">
              <Loader2 className="w-8 h-8 text-primary-600 animate-spin" />
            </div>
          ) : (
            <div className="divide-y divide-gray-200">
              {jobs.length === 0 ? (
                <div className="p-8 text-center text-gray-500">
                  <FileText className="w-12 h-12 mx-auto mb-4 text-gray-300" />
                  <p>No ingestion jobs yet</p>
                </div>
              ) : (
                jobs.map(job => (
                  <div key={job.id} className="p-4 hover:bg-gray-50">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-4">
                        {getSourceIcon(job.source_type)}
                        <div>
                          <h4 className="font-medium text-gray-900">{job.name}</h4>
                          <p className="text-sm text-gray-500">
                            {job.total_items} items • {job.successful_items} successful • {job.failed_items} failed
                          </p>
                        </div>
                      </div>
                      <div className="flex items-center gap-4">
                        <span className={clsx('badge',
                          job.status === 'completed' ? 'badge-success' :
                          job.status === 'failed' ? 'badge-danger' :
                          job.status === 'processing' ? 'badge-primary' :
                          job.status === 'pending_review' ? 'badge-warning' : 'badge')}>
                          {job.status.replace('_', ' ')}
                        </span>
                        <span className="text-sm text-gray-500">
                          {new Date(job.created_at).toLocaleString()}
                        </span>
                      </div>
                    </div>
                  </div>
                ))
              )}
            </div>
          )}
        </div>
      )}

      {/* Ingest Modal */}
      {showIngestModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
          <div className="bg-white rounded-xl shadow-xl max-w-md w-full max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between p-4 border-b border-gray-200">
              <h3 className="text-lg font-semibold text-gray-900">
                {ingestType === 'csv' ? 'Upload CSV' : ingestType === 'file' ? 'Upload File' : 'Web Crawl'}
              </h3>
              <button
                onClick={() => { setShowIngestModal(false); setIngestForm({ name: '', file: null, url: '', maxPages: 100 }); }}
                className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <form onSubmit={handleIngest} className="p-4 space-y-4">
              <div>
                <label className="label">Name</label>
                <input
                  type="text"
                  value={ingestForm.name}
                  onChange={(e) => setIngestForm(prev => ({ ...prev, name: e.target.value }))}
                  className="input"
                  placeholder={ingestType === 'web_crawl' ? 'Web Crawl: example.com' : 'Import name'}
                />
              </div>

              {ingestType === 'csv' && (
                <div>
                  <label className="label">CSV File *</label>
                  <input
                    type="file"
                    accept=".csv"
                    onChange={(e) => setIngestForm(prev => ({ ...prev, file: e.target.files?.[0] || null }))}
                    className="input"
                    required
                  />
                  <p className="text-xs text-gray-500 mt-1">Columns: question, answer, category, tags (comma-separated), priority</p>
                </div>
              )}

              {ingestType === 'file' && (
                <div>
                  <label className="label">File *</label>
                  <input
                    type="file"
                    accept=".pdf,.txt,.md,.docx"
                    onChange={(e) => setIngestForm(prev => ({ ...prev, file: e.target.files?.[0] || null }))}
                    className="input"
                    required
                  />
                  <p className="text-xs text-gray-500 mt-1">Supported: PDF, TXT, MD, DOCX</p>
                </div>
              )}

              {ingestType === 'web_crawl' && (
                <>
                  <div>
                    <label className="label">Start URL *</label>
                    <input
                      type="url"
                      value={ingestForm.url}
                      onChange={(e) => setIngestForm(prev => ({ ...prev, url: e.target.value }))}
                      className="input"
                      placeholder="https://example.com"
                      required
                    />
                  </div>
                  <div>
                    <label className="label">Max Pages</label>
                    <input
                      type="number"
                      value={ingestForm.maxPages}
                      onChange={(e) => setIngestForm(prev => ({ ...prev, maxPages: parseInt(e.target.value) || 100 }))}
                      className="input"
                      min={1}
                      max={1000}
                    />
                  </div>
                </>
              )}

              <div className="flex justify-end gap-3 pt-4 border-t border-gray-200">
                <button
                  type="button"
                  onClick={() => { setShowIngestModal(false); setIngestForm({ name: '', file: null, url: '', maxPages: 100 }); }}
                  className="btn-secondary"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={ingestLoading ||
                    (ingestType !== 'web_crawl' && !ingestForm.file) ||
                    (ingestType === 'web_crawl' && !ingestForm.url)}
                  className="btn-primary"
                >
                  {ingestLoading ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin mr-2" />
                      Processing...
                    </>
                  ) : (
                    'Start Ingestion'
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};