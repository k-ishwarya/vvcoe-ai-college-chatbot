import { useState, useEffect } from 'react';
import { adminAPI } from '../services/api';
import toast from 'react-hot-toast';
import { Settings2, Database, Bot, Globe } from 'lucide-react';

export default function AdminSettings() {
  const [settings, setSettings] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    adminAPI.settings()
      .then(res => setSettings(res.data))
      .catch(err => toast.error('Failed to load settings'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="p-8 text-gray-500">Loading settings...</div>;

  return (
    <div className="p-6 lg:p-8 max-w-4xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">System Settings</h1>
        <p className="text-gray-500 mt-1">View current configuration and system health.</p>
      </div>

      <div className="space-y-6">
        {/* System Status */}
        <div className="card p-6">
          <div className="flex items-center gap-3 mb-4">
            <Settings2 className="w-5 h-5 text-gray-700" />
            <h2 className="text-lg font-semibold text-gray-900">Health Overview</h2>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="p-4 bg-gray-50 rounded-lg border border-gray-200">
              <div className="flex justify-between mb-1">
                <span className="text-sm text-gray-600 font-medium">Gemini API Status</span>
                <span className={`badge ${settings?.api_status === 'connected' ? 'badge-green' : 'badge-red'}`}>
                  {settings?.api_status}
                </span>
              </div>
              <p className="text-xs text-gray-500 mt-2">Model: <span className="font-mono">{settings?.gemini_model}</span></p>
            </div>
            <div className="p-4 bg-gray-50 rounded-lg border border-gray-200">
              <div className="flex justify-between mb-1">
                <span className="text-sm text-gray-600 font-medium">Vector Database</span>
                <span className={`badge ${settings?.vector_db_status === 'ready' ? 'badge-green' : 'badge-red'}`}>
                  {settings?.vector_db_status}
                </span>
              </div>
              <p className="text-xs text-gray-500 mt-2">FAISS Indexed Vectors: <span className="font-mono">{settings?.vector_total}</span></p>
            </div>
          </div>
        </div>

        {/* Crawler Config */}
        <div className="card p-6">
          <div className="flex items-center gap-3 mb-4">
            <Globe className="w-5 h-5 text-blue-600" />
            <h2 className="text-lg font-semibold text-gray-900">Crawler Configuration</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Base URL</label>
              <input type="text" className="input bg-gray-50" readOnly value={settings?.crawl_base_url || ''} />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Max Pages to Crawl</label>
              <input type="number" className="input bg-gray-50" readOnly value={settings?.crawl_max_pages || ''} />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Crawl Depth Limit</label>
              <input type="number" className="input bg-gray-50" readOnly value={settings?.crawl_max_depth || ''} />
            </div>
          </div>
          <p className="text-xs text-gray-400 mt-3 italic">These values are configured via server environment variables (.env).</p>
        </div>

        {/* RAG Config */}
        <div className="card p-6">
          <div className="flex items-center gap-3 mb-4">
            <Bot className="w-5 h-5 text-purple-600" />
            <h2 className="text-lg font-semibold text-gray-900">RAG Pipeline Config</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Top K Results</label>
              <input type="number" className="input bg-gray-50" readOnly value={settings?.rag_top_k || ''} />
              <p className="text-xs text-gray-500 mt-1">Number of chunks to send to Gemini</p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Similarity Threshold</label>
              <input type="number" step="0.1" className="input bg-gray-50" readOnly value={settings?.rag_similarity_threshold || ''} />
              <p className="text-xs text-gray-500 mt-1">Minimum relevance score for FAISS matches</p>
            </div>
          </div>
          <p className="text-xs text-gray-400 mt-3 italic">These values are configured via server environment variables (.env).</p>
        </div>
        
        {/* Upload Config */}
        <div className="card p-6">
          <div className="flex items-center gap-3 mb-4">
            <Database className="w-5 h-5 text-orange-600" />
            <h2 className="text-lg font-semibold text-gray-900">Storage Config</h2>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Max Document Upload Size (MB)</label>
            <input type="number" className="input bg-gray-50 w-full sm:w-1/2" readOnly value={settings?.max_upload_size_mb || ''} />
          </div>
        </div>

      </div>
    </div>
  );
}
