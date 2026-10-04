import { useState, useEffect } from 'react';
import { adminAPI } from '../services/api';
import toast from 'react-hot-toast';
import { Globe, Play, Square, RefreshCw, AlertCircle, Database } from 'lucide-react';

export default function AdminCrawler() {
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchStatus = async () => {
    try {
      const res = await adminAPI.crawlerStatus();
      setStatus(res.data);
    } catch (err) {
      toast.error('Failed to get crawler status');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(() => {
      if (status?.status === 'running') {
        fetchStatus();
      }
    }, 5000);
    return () => clearInterval(interval);
  }, [status?.status]);

  const handleStart = async () => {
    try {
      await adminAPI.startCrawler();
      toast.success('Crawler started');
      fetchStatus();
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to start crawler');
    }
  };

  const handleStop = async () => {
    try {
      await adminAPI.stopCrawler();
      toast.success('Stop signal sent');
      setTimeout(fetchStatus, 2000);
    } catch (err) {
      toast.error('Failed to stop crawler');
    }
  };

  const handleReindex = async () => {
    try {
      await adminAPI.reindex();
      toast.success('Reindexing started in background');
    } catch (err) {
      toast.error('Failed to start reindexing');
    }
  };

  const isRunning = status?.status === 'running';

  return (
    <div className="p-6 lg:p-8">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Website Crawler</h1>
        <p className="text-gray-500 mt-1">Automatically discover and index content from the VVCOE website.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Control Panel */}
        <div className="card p-6">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 bg-blue-100 rounded-xl flex items-center justify-center">
              <Globe className="w-5 h-5 text-blue-600" />
            </div>
            <div>
              <h2 className="text-lg font-semibold text-gray-900">Crawl Control</h2>
              <p className="text-sm text-gray-500">{status?.base_url || 'https://www.vvcoe.org/'}</p>
            </div>
          </div>

          <div className="flex flex-wrap gap-3 mb-6">
            <button
              onClick={handleStart}
              disabled={isRunning || loading}
              className="btn-primary flex items-center gap-2 flex-1 justify-center bg-green-600 hover:bg-green-700 disabled:bg-gray-300"
            >
              <Play className="w-4 h-4" /> Start Crawl
            </button>
            <button
              onClick={handleStop}
              disabled={!isRunning || loading}
              className="btn-danger flex items-center gap-2 flex-1 justify-center disabled:bg-gray-300"
            >
              <Square className="w-4 h-4" /> Stop Crawl
            </button>
          </div>

          <div className="p-4 bg-gray-50 rounded-lg border border-gray-200">
            <div className="flex items-center justify-between mb-4">
              <span className="text-sm font-medium text-gray-700">Current Status</span>
              <span className={`badge ${
                isRunning ? 'badge-blue animate-pulse' :
                status?.status === 'completed' ? 'badge-green' :
                status?.status === 'failed' ? 'badge-red' : 'badge-gray'
              } uppercase`}>
                {status?.status || 'idle'}
              </span>
            </div>
            
            <div className="space-y-3">
              <div className="flex justify-between text-sm">
                <span className="text-gray-500">Pages Discovered</span>
                <span className="font-medium">{status?.pages_discovered || 0}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-500">Pages Processed</span>
                <span className="font-medium text-green-600">{status?.pages_processed || 0}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-500">Pages Skipped (No content)</span>
                <span className="font-medium text-yellow-600">{status?.pages_skipped || 0}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-500">Duplicates Avoided</span>
                <span className="font-medium text-blue-600">{status?.pages_duplicate || 0}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-500">Failed Pages</span>
                <span className="font-medium text-red-600">{status?.pages_failed || 0}</span>
              </div>
            </div>
          </div>
          
          {status?.error_message && (
            <div className="mt-4 p-3 bg-red-50 text-red-700 text-sm rounded-lg flex items-start gap-2">
              <AlertCircle className="w-5 h-5 flex-shrink-0" />
              <p>{status.error_message}</p>
            </div>
          )}
        </div>

        {/* Index Management */}
        <div className="card p-6">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 bg-purple-100 rounded-xl flex items-center justify-center">
              <Database className="w-5 h-5 text-purple-600" />
            </div>
            <div>
              <h2 className="text-lg font-semibold text-gray-900">Vector Database</h2>
              <p className="text-sm text-gray-500">Manage FAISS embeddings</p>
            </div>
          </div>

          <p className="text-sm text-gray-600 mb-6">
            Reindexing will rebuild the entire vector database from the raw text stored in the Knowledge Base. 
            Use this if you update the embedding model or if search results seem degraded.
          </p>

          <button
            onClick={handleReindex}
            className="btn-secondary w-full flex items-center justify-center gap-2"
          >
            <RefreshCw className="w-4 h-4" /> Rebuild Knowledge Index
          </button>
        </div>
      </div>
    </div>
  );
}
