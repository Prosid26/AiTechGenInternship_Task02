/**
 * FAQ list component with CRUD operations.
 */
import React, { useState, useEffect } from 'react';
import { useFAQs } from '../hooks/useFAQs';
import { useWorkspaces } from '../hooks/useWorkspaces';
import { Plus, Edit, Trash2, Search, Filter, ChevronDown, Tags, Hash, Loader2 } from 'lucide-react';
import { clsx } from 'clsx';
import type { FAQ, FAQCreate } from '../types';

interface FAQListProps {
  workspaceId?: number;
}

export const FAQList: React.FC<FAQListProps> = ({ workspaceId: propWorkspaceId }) => {
  const { currentWorkspace } = useWorkspaces();
  const workspaceId = propWorkspaceId ?? currentWorkspace?.id ?? null;

  const { faqs, isLoading, error, fetchFAQs, createFAQ, updateFAQ, deleteFAQ } = useFAQs(workspaceId);

  const [showModal, setShowModal] = useState(false);
  const [editingFAQ, setEditingFAQ] = useState<FAQ | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState<string>('all');
  const [formData, setFormData] = useState<FAQCreate>({
    question: '',
    answer: '',
    category: '',
    tags: [],
    priority: 0,
    is_published: true,
  });
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Fetch FAQs on mount and when workspace changes
  useEffect(() => {
    if (workspaceId) {
      fetchFAQs();
    }
  }, [workspaceId, fetchFAQs]);

  // Get unique categories
  const categories = Array.from(new Set(faqs.map((f) => f.category).filter(Boolean))) as string[];

  // Filter FAQs
  const filteredFAQs = faqs.filter((faq) => {
    const matchesSearch =
      faq.question.toLowerCase().includes(searchQuery.toLowerCase()) ||
      faq.answer.toLowerCase().includes(searchQuery.toLowerCase()) ||
      faq.tags?.some((tag) => tag.toLowerCase().includes(searchQuery.toLowerCase()));

    const matchesCategory = selectedCategory === 'all' || faq.category === selectedCategory;

    return matchesSearch && matchesCategory;
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!workspaceId) return;

    setIsSubmitting(true);
    try {
      if (editingFAQ) {
        await updateFAQ(editingFAQ.id, formData);
      } else {
        await createFAQ(formData);
      }
      closeModal();
    } catch (err) {
      // Error handled by hook
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleEdit = (faq: FAQ) => {
    setEditingFAQ(faq);
    setFormData({
      question: faq.question,
      answer: faq.answer,
      category: faq.category || '',
      tags: faq.tags || [],
      priority: faq.priority,
      is_published: faq.is_published,
    });
    setShowModal(true);
  };

  const handleDelete = async (id: number) => {
    if (!workspaceId) return;
    if (!confirm('Are you sure you want to delete this FAQ?')) return;

    try {
      await deleteFAQ(id);
    } catch (err) {
      // Error handled by hook
    }
  };

  const openCreateModal = () => {
    setEditingFAQ(null);
    setFormData({
      question: '',
      answer: '',
      category: '',
      tags: [],
      priority: 0,
      is_published: true,
    });
    setShowModal(true);
  };

  const closeModal = () => {
    setShowModal(false);
    setEditingFAQ(null);
    setFormData({
      question: '',
      answer: '',
      category: '',
      tags: [],
      priority: 0,
      is_published: true,
    });
  };

  const handleTagInput = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && e.currentTarget.value.trim()) {
      e.preventDefault();
      const newTag = e.currentTarget.value.trim();
      setFormData((prev) => ({
        ...prev,
        tags: [...(prev.tags ?? []), newTag],
      }));
      e.currentTarget.value = '';
    }
  };

  const removeTag = (tag: string) => {
    setFormData((prev) => ({
      ...prev,
      tags: (prev.tags ?? []).filter((t) => t !== tag),
    }));
  };

  if (!workspaceId) {
    return (
      <div className="text-center p-8 text-gray-500">
        <Hash className="w-12 h-12 mx-auto mb-4 text-gray-300" />
        <p>Select a workspace to manage FAQs</p>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">FAQs</h2>
          <p className="text-gray-500 mt-1">Manage your frequently asked questions</p>
        </div>
        <button onClick={openCreateModal} className="btn-primary">
          <Plus className="w-4 h-4 mr-2" />
          Add FAQ
        </button>
      </div>

      {/* Search and Filter */}
      <div className="flex flex-col sm:flex-row gap-4 mb-6">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search FAQs..."
            className="input pl-10"
          />
        </div>
        <div className="relative">
          <Filter className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
          <select
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
            className="input pl-10 pr-8 appearance-none"
          >
            <option value="all">All Categories</option>
            {categories.map((cat) => (
              <option key={cat} value={cat}>{cat}</option>
            ))}
          </select>
          <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400 pointer-events-none" />
        </div>
      </div>

      {/* FAQ List */}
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

        {!isLoading && filteredFAQs.length === 0 && (
          <div className="flex flex-col items-center justify-center h-64 text-gray-500">
            <Hash className="w-12 h-12 mb-4 opacity-50" />
            <p className="text-lg">No FAQs found</p>
            <p className="text-sm">Create your first FAQ to get started</p>
          </div>
        )}

        <div className="divide-y divide-gray-200">
          {filteredFAQs.map((faq) => (
            <div key={faq.id} className="p-4 hover:bg-gray-50 transition-colors">
              <div className="flex items-start gap-4">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <h3 className="font-medium text-gray-900 truncate">{faq.question}</h3>
                    {faq.category && (
                      <span className="badge-primary whitespace-nowrap">{faq.category}</span>
                    )}
                    {faq.is_published ? (
                      <span className="badge-success">Published</span>
                    ) : (
                      <span className="badge-warning">Draft</span>
                    )}
                  </div>

                  <p className="text-gray-600 text-sm line-clamp-2 mb-2">{faq.answer}</p>

                  <div className="flex items-center gap-2 flex-wrap">
                    {faq.tags && faq.tags.length > 0 && (
                      <>
                        <Tags className="w-3 h-3 text-gray-400" />
                        {faq.tags.map((tag) => (
                          <span key={tag} className="badge bg-gray-100 text-gray-600">
                            {tag}
                          </span>
                        ))}
                      </>
                    )}
                    <span className="text-xs text-gray-500">Priority: {faq.priority}</span>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  <button
                    onClick={() => handleEdit(faq)}
                    className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
                    title="Edit"
                  >
                    <Edit className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => handleDelete(faq.id)}
                    className="p-2 text-gray-500 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                    title="Delete"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
          <div className="bg-white rounded-xl shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between p-4 border-b border-gray-200">
              <h3 className="text-lg font-semibold text-gray-900">
                {editingFAQ ? 'Edit FAQ' : 'Create FAQ'}
              </h3>
              <button
                onClick={closeModal}
                className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <form onSubmit={handleSubmit} className="p-4 space-y-4">
              <div>
                <label className="label">Question *</label>
                <textarea
                  value={formData.question}
                  onChange={(e) => setFormData((prev) => ({ ...prev, question: e.target.value }))}
                  className="input"
                  rows={3}
                  required
                  placeholder="What is your question?"
                />
              </div>

              <div>
                <label className="label">Answer *</label>
                <textarea
                  value={formData.answer}
                  onChange={(e) => setFormData((prev) => ({ ...prev, answer: e.target.value }))}
                  className="input"
                  rows={4}
                  required
                  placeholder="Provide the answer..."
                />
              </div>

              <div>
                <label className="label">Category</label>
                <input
                  type="text"
                  value={formData.category}
                  onChange={(e) => setFormData((prev) => ({ ...prev, category: e.target.value }))}
                  className="input"
                  placeholder="e.g., General, Billing, Technical"
                  list="categories"
                />
                <datalist id="categories">
                  {categories.map((cat) => (
                    <option key={cat} value={cat} />
                  ))}
                </datalist>
              </div>

              <div>
                <label className="label">Tags</label>
                <div className="flex flex-wrap gap-2">
                  {(formData.tags ?? []).map((tag, index) => (
                    <span key={index} className="badge-primary flex items-center gap-1">
                      {tag}
                      <button
                        type="button"
                        onClick={() => removeTag(tag)}
                        className="hover:bg-primary-200 rounded-full p-0.5"
                      >
                        <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                      </button>
                    </span>
                  ))}
                  <input
                    type="text"
                    onKeyDown={handleTagInput}
                    className="input flex-1 min-w-[150px]"
                    placeholder="Add tag (press Enter)"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Priority</label>
                  <input
                    type="number"
                    value={formData.priority}
                    onChange={(e) => setFormData((prev) => ({ ...prev, priority: parseInt(e.target.value) || 0 }))}
                    className="input"
                    min={0}
                    max={100}
                  />
                </div>
                <div className="flex items-end">
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={formData.is_published}
                      onChange={(e) => setFormData((prev) => ({ ...prev, is_published: e.target.checked }))}
                      className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
                    />
                    <span className="text-sm text-gray-700">Published</span>
                  </label>
                </div>
              </div>

              <div className="flex justify-end gap-3 pt-4 border-t border-gray-200">
                <button
                  type="button"
                  onClick={closeModal}
                  className="btn-secondary"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="btn-primary"
                >
                  {isSubmitting ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin mr-2" />
                      Saving...
                    </>
                  ) : (
                    editingFAQ ? 'Update' : 'Create'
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