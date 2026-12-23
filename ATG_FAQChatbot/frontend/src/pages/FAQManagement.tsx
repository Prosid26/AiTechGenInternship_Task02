/**
 * FAQ Management page.
 */
import React from 'react';
import { useParams } from 'react-router-dom';
import { useWorkspaces } from '../hooks/useWorkspaces';
import { FAQList } from '../components/FAQList';
import { ArrowLeft } from 'lucide-react';
import { Link } from 'react-router-dom';

export const FAQManagement: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const { currentWorkspace, fetchWorkspace } = useWorkspaces();

  React.useEffect(() => {
    if (id) {
      fetchWorkspace(parseInt(id));
    }
  }, [id, fetchWorkspace]);

  if (!currentWorkspace) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" />
      </div>
    );
  }

  return (
    <div className="h-full">
      {/* Header */}
      <div className="flex items-center gap-4 mb-6">
        <Link
          to={`/workspaces/${currentWorkspace.id}`}
          className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
        >
          <ArrowLeft className="w-5 h-5" />
        </Link>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">FAQs</h1>
          <p className="text-gray-500">{currentWorkspace.name}</p>
        </div>
      </div>

      <FAQList workspaceId={currentWorkspace.id} />
    </div>
  );
};