import { useState, useEffect } from 'react';
import { adminAPI } from '../services/api';
import { Activity, Clock, Shield } from 'lucide-react';
import toast from 'react-hot-toast';

export default function AdminActivity() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    adminAPI.activityLogs()
      .then(res => setLogs(res.data.items))
      .catch(err => toast.error('Failed to load activity logs'))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="p-6 lg:p-8 max-w-5xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Activity Logs</h1>
        <p className="text-gray-500 mt-1">Track administrator actions and system changes.</p>
      </div>

      <div className="card">
        <div className="p-5 border-b border-gray-100 flex items-center gap-3">
          <Activity className="w-5 h-5 text-gray-500" />
          <h2 className="text-lg font-semibold text-gray-900">Audit Trail</h2>
        </div>

        <div className="divide-y divide-gray-100">
          {loading ? (
            <div className="p-8 text-center text-gray-500">Loading logs...</div>
          ) : logs.length === 0 ? (
            <div className="p-8 text-center text-gray-500">No activity recorded yet.</div>
          ) : (
            logs.map((log) => (
              <div key={log.id} className="p-4 hover:bg-gray-50/50 transition-colors flex gap-4">
                <div className="mt-1">
                  <div className="w-8 h-8 rounded-full bg-gray-100 flex items-center justify-center">
                    <Shield className="w-4 h-4 text-gray-500" />
                  </div>
                </div>
                <div className="flex-1">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1 mb-1">
                    <p className="text-sm font-medium text-gray-900">
                      {log.admin_name} <span className="text-gray-500 font-normal">performed</span> {log.action.replace(/_/g, ' ')}
                    </p>
                    <div className="flex items-center gap-1.5 text-xs text-gray-500">
                      <Clock className="w-3.5 h-3.5" />
                      {new Date(log.created_at).toLocaleString()}
                    </div>
                  </div>
                  {log.description && (
                    <p className="text-sm text-gray-600 bg-white border border-gray-100 p-2.5 rounded-lg mt-2 font-mono">
                      {log.description}
                    </p>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
