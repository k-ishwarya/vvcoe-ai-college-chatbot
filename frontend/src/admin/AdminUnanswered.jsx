import { useState, useEffect } from 'react';
import { adminAPI } from '../services/api';
import toast from 'react-hot-toast';
import { Check, Clock, Database, HelpCircle } from 'lucide-react';

export default function AdminUnanswered() {
  const [questions, setQuestions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('UNRESOLVED');

  useEffect(() => {
    loadQuestions();
  }, [filter]);

  const loadQuestions = async () => {
    try {
      const res = await adminAPI.unanswered(filter ? { status_filter: filter } : {});
      setQuestions(res.data.items);
    } catch (err) {
      toast.error('Failed to load unanswered questions');
    } finally {
      setLoading(false);
    }
  };

  const updateStatus = async (id, status) => {
    try {
      await adminAPI.updateUnanswered(id, { status });
      toast.success('Status updated');
      loadQuestions();
    } catch (err) {
      toast.error('Failed to update status');
    }
  };

  return (
    <div className="p-6 lg:p-8">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-6 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Unanswered Questions</h1>
          <p className="text-gray-500 mt-1">Questions the AI could not answer. Use this to improve knowledge.</p>
        </div>
        <select
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          className="input w-full sm:w-auto"
        >
          <option value="">All Statuses</option>
          <option value="UNRESOLVED">Unresolved</option>
          <option value="REVIEWED">Reviewed (Will not answer)</option>
          <option value="ADDED_TO_KNOWLEDGE">Added to Knowledge</option>
        </select>
      </div>

      <div className="space-y-4">
        {loading ? (
          <div className="text-center py-8 text-gray-500">Loading questions...</div>
        ) : questions.length === 0 ? (
          <div className="card p-12 text-center">
            <HelpCircle className="w-12 h-12 text-gray-300 mx-auto mb-3" />
            <h3 className="text-lg font-medium text-gray-900">No questions found</h3>
            <p className="text-gray-500">The AI is currently answering everything perfectly!</p>
          </div>
        ) : (
          questions.map((q) => (
            <div key={q.id} className="card p-5">
              <div className="flex flex-col md:flex-row justify-between gap-4">
                <div className="flex-1">
                  <h3 className="text-lg font-medium text-gray-900 mb-1">{q.question}</h3>
                  <div className="flex items-center gap-3 text-sm text-gray-500">
                    <span className="flex items-center gap-1"><Clock className="w-3.5 h-3.5" /> {new Date(q.created_at).toLocaleString()}</span>
                    <span>•</span>
                    <span>Asked by: {q.user_name}</span>
                  </div>
                </div>
                
                <div className="flex items-start gap-2">
                  {q.status === 'UNRESOLVED' && (
                    <>
                      <button
                        onClick={() => updateStatus(q.id, 'ADDED_TO_KNOWLEDGE')}
                        className="btn-primary text-xs py-1.5 px-3 flex items-center gap-1"
                      >
                        <Database className="w-3.5 h-3.5" /> Added to KB
                      </button>
                      <button
                        onClick={() => updateStatus(q.id, 'REVIEWED')}
                        className="btn-secondary text-xs py-1.5 px-3 flex items-center gap-1"
                      >
                        <Check className="w-3.5 h-3.5" /> Mark Reviewed
                      </button>
                    </>
                  )}
                  {q.status !== 'UNRESOLVED' && (
                    <span className={`badge ${q.status === 'ADDED_TO_KNOWLEDGE' ? 'badge-green' : 'badge-gray'}`}>
                      {q.status.replace(/_/g, ' ')}
                    </span>
                  )}
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
