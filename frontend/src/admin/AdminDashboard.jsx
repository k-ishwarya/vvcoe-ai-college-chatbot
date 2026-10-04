import { useState, useEffect } from 'react';
import {
  Users, MessageSquare, BookOpen, Globe, BarChart2,
  HelpCircle, Clock, TrendingUp, AlertCircle, CheckCircle
} from 'lucide-react';
import { adminAPI } from '../services/api';

function StatCard({ icon: Icon, label, value, color, subtitle }) {
  return (
    <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-5 flex items-start gap-4">
      <div className={`w-12 h-12 rounded-xl flex items-center justify-center flex-shrink-0 ${color}`}>
        <Icon className="w-6 h-6 text-white" />
      </div>
      <div>
        <p className="text-2xl font-bold text-gray-900">{value ?? '—'}</p>
        <p className="text-sm font-medium text-gray-700">{label}</p>
        {subtitle && <p className="text-xs text-gray-400 mt-0.5">{subtitle}</p>}
      </div>
    </div>
  );
}

export default function AdminDashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    adminAPI.dashboard()
      .then(res => setData(res.data))
      .catch(err => console.error('Dashboard load failed', err))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="p-8">
        <div className="h-8 bg-gray-200 rounded w-48 mb-6 animate-pulse"></div>
        <div className="grid grid-cols-3 gap-4 mb-8">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="h-24 bg-gray-200 rounded-xl animate-pulse"></div>
          ))}
        </div>
      </div>
    );
  }

  const stats = data?.stats || {};
  const lastCrawl = data?.last_crawl || {};
  const indexStatus = data?.index_status || {};

  return (
    <div className="p-6 lg:p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Admin Dashboard</h1>
        <p className="text-gray-500 mt-1">VVCOE AI Chatbot — Control Center</p>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
        <StatCard icon={Users} label="Total Users" value={stats.total_users} color="bg-blue-500" />
        <StatCard icon={MessageSquare} label="Conversations" value={stats.total_conversations} color="bg-purple-500" />
        <StatCard icon={BarChart2} label="Total Questions" value={stats.total_questions} color="bg-green-500" />
        <StatCard icon={BookOpen} label="Knowledge Docs" value={stats.total_documents} color="bg-orange-500" />
        <StatCard icon={HelpCircle} label="Unanswered" value={stats.unanswered_questions} color="bg-red-500" subtitle="Needs attention" />
        <StatCard
          icon={Globe}
          label="Last Crawl"
          value={lastCrawl.status === 'never' ? 'Not started' : lastCrawl.status}
          color="bg-teal-500"
          subtitle={lastCrawl.completed_at ? new Date(lastCrawl.completed_at).toLocaleDateString() : 'Never'}
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* System Status */}
        <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-5">
          <h3 className="font-semibold text-gray-800 mb-4 flex items-center gap-2">
            <CheckCircle className="w-4 h-4 text-green-500" />
            System Status
          </h3>
          <div className="space-y-3">
            <div className="flex items-center justify-between py-2 border-b border-gray-50">
              <span className="text-sm text-gray-600">Vector Database</span>
              <span className={`badge ${indexStatus.ready ? 'badge-green' : 'badge-red'}`}>
                {indexStatus.ready ? `Ready (${indexStatus.total_vectors} vectors)` : 'Not Ready'}
              </span>
            </div>
            <div className="flex items-center justify-between py-2 border-b border-gray-50">
              <span className="text-sm text-gray-600">Knowledge Base</span>
              <span className="badge badge-blue">{stats.total_documents || 0} Documents</span>
            </div>
            <div className="flex items-center justify-between py-2">
              <span className="text-sm text-gray-600">Last Crawler Run</span>
              <span className="text-sm text-gray-500">
                {lastCrawl.pages_processed ? `${lastCrawl.pages_processed} pages` : 'Not crawled'}
              </span>
            </div>
          </div>
        </div>

        {/* Recent Questions */}
        <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-5">
          <h3 className="font-semibold text-gray-800 mb-4 flex items-center gap-2">
            <Clock className="w-4 h-4 text-blue-500" />
            Recent Questions
          </h3>
          <div className="space-y-2">
            {(data?.recent_questions || []).slice(0, 5).map((q, i) => (
              <div key={i} className="text-sm text-gray-600 py-1.5 border-b border-gray-50 last:border-0 truncate">
                {q.question}
              </div>
            ))}
            {(!data?.recent_questions || data.recent_questions.length === 0) && (
              <p className="text-sm text-gray-400 text-center py-4">No questions yet</p>
            )}
          </div>
        </div>

        {/* Recent Users */}
        <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-5">
          <h3 className="font-semibold text-gray-800 mb-4 flex items-center gap-2">
            <TrendingUp className="w-4 h-4 text-purple-500" />
            Recent Users
          </h3>
          <div className="space-y-2">
            {(data?.recent_users || []).map((u, i) => (
              <div key={i} className="flex items-center gap-3 py-1.5">
                <div className="w-7 h-7 bg-primary-100 rounded-full flex items-center justify-center text-primary-700 text-xs font-bold">
                  {u.name[0]}
                </div>
                <div>
                  <p className="text-sm font-medium text-gray-700">{u.name}</p>
                  <p className="text-xs text-gray-400">{u.email}</p>
                </div>
              </div>
            ))}
            {(!data?.recent_users || data.recent_users.length === 0) && (
              <p className="text-sm text-gray-400 text-center py-4">No users yet</p>
            )}
          </div>
        </div>

        {/* Knowledge Sources */}
        <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-5">
          <h3 className="font-semibold text-gray-800 mb-4 flex items-center gap-2">
            <BookOpen className="w-4 h-4 text-orange-500" />
            Knowledge Sources
          </h3>
          <div className="space-y-2">
            {Object.entries(stats.knowledge_sources || {}).map(([type, count]) => (
              <div key={type} className="flex items-center justify-between py-1.5">
                <span className="text-sm text-gray-600 capitalize">{type}</span>
                <span className="badge badge-blue">{count}</span>
              </div>
            ))}
            {Object.keys(stats.knowledge_sources || {}).length === 0 && (
              <p className="text-sm text-gray-400 text-center py-4">No knowledge sources yet. Start the crawler!</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
