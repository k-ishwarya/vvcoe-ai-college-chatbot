import { useState, useEffect } from 'react';
import { adminAPI } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { HelpCircle, Clock } from 'lucide-react';

export default function AdminAnalytics() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    adminAPI.analytics()
      .then(res => setData(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="p-8 text-gray-500">Loading analytics...</div>;

  const chartData = Object.entries(data?.questions_per_day || {}).map(([date, count]) => ({
    date: new Date(date).toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' }),
    questions: count
  }));

  return (
    <div className="p-6 lg:p-8">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Analytics</h1>
        <p className="text-gray-500 mt-1">Usage statistics and chatbot performance.</p>
      </div>

      {/* Chart */}
      <div className="card p-6 mb-8">
        <h2 className="text-lg font-semibold text-gray-900 mb-6">Questions (Last 7 Days)</h2>
        <div className="h-72">
          {chartData.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                <XAxis dataKey="date" axisLine={false} tickLine={false} tick={{ fontSize: 12, fill: '#64748b' }} dy={10} />
                <YAxis axisLine={false} tickLine={false} tick={{ fontSize: 12, fill: '#64748b' }} />
                <Tooltip 
                  cursor={{ fill: '#f8fafc' }}
                  contentStyle={{ borderRadius: '8px', border: '1px solid #e2e8f0', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                />
                <Bar dataKey="questions" fill="#3b82f6" radius={[4, 4, 0, 0]} maxBarSize={50} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-full flex items-center justify-center text-gray-400 text-sm">
              No activity in the last 7 days.
            </div>
          )}
        </div>
      </div>

      {/* Recent Unanswered */}
      <div className="card p-6">
        <div className="flex items-center gap-3 mb-6">
          <div className="w-10 h-10 bg-red-100 rounded-xl flex items-center justify-center">
            <HelpCircle className="w-5 h-5 text-red-600" />
          </div>
          <div>
            <h2 className="text-lg font-semibold text-gray-900">Recent Unanswered Questions</h2>
            <p className="text-sm text-gray-500">Identify gaps in the knowledge base</p>
          </div>
        </div>

        <div className="space-y-4">
          {(data?.unanswered_questions || []).map((q, i) => (
            <div key={i} className="flex gap-4 p-4 bg-gray-50 rounded-lg border border-gray-100">
              <Clock className="w-5 h-5 text-gray-400 mt-0.5" />
              <div>
                <p className="text-gray-900 font-medium">{q.question}</p>
                <div className="flex items-center gap-3 mt-2 text-xs">
                  <span className="text-gray-500">{new Date(q.created_at).toLocaleString()}</span>
                  <span className={`px-2 py-0.5 rounded-full ${
                    q.status === 'UNRESOLVED' ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'
                  }`}>
                    {q.status}
                  </span>
                </div>
              </div>
            </div>
          ))}
          {(!data?.unanswered_questions || data.unanswered_questions.length === 0) && (
            <p className="text-center text-gray-500 py-4">No unanswered questions recorded yet.</p>
          )}
        </div>
      </div>
    </div>
  );
}
