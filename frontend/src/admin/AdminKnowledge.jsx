import { useState, useEffect } from 'react';
import { adminAPI } from '../services/api';
import toast from 'react-hot-toast';
import { Search, Plus, Trash2, Link as LinkIcon, FileText, Database , Globe } from 'lucide-react';

export default function AdminKnowledge() {
  const [docs, setDocs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ title: '', category: '', content: '', source_url: '' });

  useEffect(() => {
    loadDocs();
  }, [search]);

  const loadDocs = async () => {
    try {
      const res = await adminAPI.knowledge({ search });
      setDocs(res.data.items);
    } catch (err) {
      toast.error('Failed to load knowledge base');
    } finally {
      setLoading(false);
    }
  };

  const handleAdd = async (e) => {
    e.preventDefault();
    try {
      await adminAPI.createKnowledge({ ...form, document_type: 'manual' });
      toast.success('Knowledge added. Indexing started.');
      setShowModal(false);
      setForm({ title: '', category: '', content: '', source_url: '' });
      loadDocs();
    } catch (err) {
      toast.error('Failed to add knowledge');
    }
  };

  const deleteDoc = async (id) => {
    if (!window.confirm('Delete this knowledge document?')) return;
    try {
      await adminAPI.deleteKnowledge(id);
      toast.success('Document deleted');
      loadDocs();
    } catch (err) {
      toast.error('Failed to delete document');
    }
  };

  return (
    <div className="p-6 lg:p-8">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-6 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Knowledge Base</h1>
          <p className="text-gray-500 mt-1">Manage what the AI knows.</p>
        </div>
        <div className="flex items-center gap-3 w-full sm:w-auto">
          <div className="relative flex-1 sm:w-64">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              type="text"
              placeholder="Search knowledge..."
              className="input pl-9"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <button onClick={() => setShowModal(true)} className="btn-primary whitespace-nowrap flex items-center gap-2">
            <Plus className="w-4 h-4" /> Add Manual
          </button>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden shadow-sm">
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-gray-50 border-b border-gray-200 text-gray-600 font-medium">
              <tr>
                <th className="px-6 py-4">Title</th>
                <th className="px-6 py-4">Category</th>
                <th className="px-6 py-4">Type</th>
                <th className="px-6 py-4">Status</th>
                <th className="px-6 py-4">Chunks</th>
                <th className="px-6 py-4">Added</th>
                <th className="px-6 py-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {loading ? (
                <tr><td colSpan="7" className="px-6 py-8 text-center text-gray-500">Loading...</td></tr>
              ) : docs.length === 0 ? (
                <tr><td colSpan="7" className="px-6 py-8 text-center text-gray-500">No knowledge documents found.</td></tr>
              ) : (
                docs.map((doc) => (
                  <tr key={doc.id} className="hover:bg-gray-50/50">
                    <td className="px-6 py-4 font-medium text-gray-900 max-w-xs truncate" title={doc.title}>
                      {doc.title}
                    </td>
                    <td className="px-6 py-4 text-gray-600 capitalize">{doc.category || 'General'}</td>
                    <td className="px-6 py-4">
                      <span className="flex items-center gap-1 text-gray-600">
                        {doc.document_type === 'website' ? <Globe className="w-3.5 h-3.5" /> : 
                         doc.document_type === 'manual' ? <Database className="w-3.5 h-3.5" /> : 
                         <FileText className="w-3.5 h-3.5" />}
                        {doc.document_type}
                      </span>
                    </td>
                    <td className="px-6 py-4">
                      <span className={`badge ${doc.status === 'active' ? 'badge-green' : doc.status === 'processing' ? 'badge-yellow' : 'badge-red'}`}>
                        {doc.status}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-gray-600">{doc.chunk_count}</td>
                    <td className="px-6 py-4 text-gray-500 whitespace-nowrap">
                      {new Date(doc.created_at).toLocaleDateString()}
                    </td>
                    <td className="px-6 py-4 text-right">
                      <div className="flex items-center justify-end gap-2">
                        {doc.source_url && (
                          <a href={doc.source_url} target="_blank" rel="noreferrer" className="p-1.5 text-gray-400 hover:text-blue-600 rounded">
                            <LinkIcon className="w-4 h-4" />
                          </a>
                        )}
                        <button onClick={() => deleteDoc(doc.id)} className="p-1.5 text-gray-400 hover:text-red-600 rounded">
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Add Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-xl shadow-xl w-full max-w-2xl max-h-[90vh] flex flex-col">
            <div className="p-5 border-b border-gray-100 flex justify-between items-center">
              <h2 className="text-xl font-bold">Add Manual Knowledge</h2>
              <button onClick={() => setShowModal(false)} className="text-gray-400 hover:text-gray-600">✕</button>
            </div>
            <form onSubmit={handleAdd} className="p-5 overflow-y-auto space-y-4 flex-1">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Title</label>
                <input required type="text" className="input" value={form.title} onChange={e => setForm({...form, title: e.target.value})} placeholder="E.g., CSE Department HOD Details" />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Category</label>
                  <input type="text" className="input" value={form.category} onChange={e => setForm({...form, category: e.target.value})} placeholder="departments" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Source URL (Optional)</label>
                  <input type="url" className="input" value={form.source_url} onChange={e => setForm({...form, source_url: e.target.value})} placeholder="https://..." />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Content</label>
                <textarea required rows={8} className="input resize-y" value={form.content} onChange={e => setForm({...form, content: e.target.value})} placeholder="Enter the factual information here..."></textarea>
              </div>
              <div className="flex justify-end gap-3 pt-4">
                <button type="button" onClick={() => setShowModal(false)} className="btn-secondary">Cancel</button>
                <button type="submit" className="btn-primary">Save & Index</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
