import { useState } from 'react';
import { adminAPI } from '../services/api';
import toast from 'react-hot-toast';
import { UploadCloud, File, AlertCircle } from 'lucide-react';

export default function AdminDocuments() {
  const [file, setFile] = useState(null);
  const [title, setTitle] = useState('');
  const [category, setCategory] = useState('');
  const [sourceUrl, setSourceUrl] = useState('');
  const [loading, setLoading] = useState(false);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      if (!title) {
        // Auto-fill title from filename without extension
        setTitle(e.target.files[0].name.replace(/\.[^/.]+$/, ""));
      }
    }
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file || !title) {
      toast.error('Please select a file and provide a title');
      return;
    }

    const formData = new FormData();
    formData.append('file', file);
    formData.append('title', title);
    formData.append('category', category || 'general');
    formData.append('source_url', sourceUrl);

    setLoading(true);
    try {
      await adminAPI.uploadDocument(formData);
      toast.success('Document uploaded and indexing started');
      setFile(null);
      setTitle('');
      setCategory('');
      setSourceUrl('');
      // Reset file input
      document.getElementById('file-upload').value = '';
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Upload failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-6 lg:p-8 max-w-4xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Upload Documents</h1>
        <p className="text-gray-500 mt-1">Upload PDF, DOCX, TXT, or CSV files to the knowledge base.</p>
      </div>

      <div className="card p-6 md:p-8">
        <form onSubmit={handleUpload} className="space-y-6">
          {/* File Drop/Select Area */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Select File</label>
            <div className="border-2 border-dashed border-gray-300 rounded-xl p-8 text-center hover:bg-gray-50 transition-colors">
              <input
                id="file-upload"
                type="file"
                className="hidden"
                accept=".pdf,.docx,.txt,.csv"
                onChange={handleFileChange}
              />
              <label htmlFor="file-upload" className="cursor-pointer flex flex-col items-center">
                {file ? (
                  <>
                    <File className="w-12 h-12 text-primary-500 mb-3" />
                    <span className="text-sm font-medium text-gray-900">{file.name}</span>
                    <span className="text-xs text-gray-500 mt-1">
                      {(file.size / 1024 / 1024).toFixed(2)} MB
                    </span>
                  </>
                ) : (
                  <>
                    <UploadCloud className="w-12 h-12 text-gray-400 mb-3" />
                    <span className="text-sm font-medium text-primary-600">Click to browse files</span>
                    <span className="text-xs text-gray-500 mt-1">PDF, DOCX, TXT, CSV up to 10MB</span>
                  </>
                )}
              </label>
            </div>
          </div>

          {/* Metadata Fields */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Document Title *</label>
              <input
                type="text"
                required
                className="input"
                placeholder="E.g., 2026 Admission Guidelines"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Category</label>
              <input
                type="text"
                className="input"
                placeholder="E.g., admissions"
                value={category}
                onChange={(e) => setCategory(e.target.value)}
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Source URL (Optional)</label>
            <input
              type="url"
              className="input"
              placeholder="Where can users find this document online?"
              value={sourceUrl}
              onChange={(e) => setSourceUrl(e.target.value)}
            />
          </div>

          <div className="bg-blue-50 text-blue-800 p-4 rounded-lg flex items-start gap-3 text-sm">
            <AlertCircle className="w-5 h-5 flex-shrink-0" />
            <p>
              Uploaded documents will be automatically processed, chunked, and embedded into the 
              vector database. This may take a few seconds depending on the file size.
            </p>
          </div>

          <div className="flex justify-end pt-4 border-t border-gray-100">
            <button
              type="submit"
              disabled={loading || !file || !title}
              className="btn-primary px-8"
            >
              {loading ? 'Uploading & Indexing...' : 'Upload Document'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
