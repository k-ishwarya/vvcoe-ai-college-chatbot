import HomePage from './pages/HomePage';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { AuthProvider } from './hooks/useAuth';
import { ProtectedRoute } from './components/ProtectedRoute';

// Public Pages
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import ChatPage from './pages/ChatPage';

// Admin Layout
import AdminLayout from './layouts/AdminLayout';

// Admin Pages
import AdminDashboard from './admin/AdminDashboard';
import AdminUsers from './admin/AdminUsers';
import AdminKnowledge from './admin/AdminKnowledge';
import AdminCrawler from './admin/AdminCrawler';
import AdminDocuments from './admin/AdminDocuments';
import AdminAnalytics from './admin/AdminAnalytics';
import AdminUnanswered from './admin/AdminUnanswered';
import AdminActivity from './admin/AdminActivity';
import AdminSettings from './admin/AdminSettings';

function App() {
  return (
    <AuthProvider>
      <Router>
        <Toaster position="top-right" />
        <Routes>
          {/* Public / Auth */}
          <Route path="/" element={<HomePage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          {/* User Chat */}
          <Route path="/chat" element={
            <ProtectedRoute>
              <ChatPage />
            </ProtectedRoute>
          } />
          <Route path="/chat/:conversationId" element={
            <ProtectedRoute>
              <ChatPage />
            </ProtectedRoute>
          } />

          {/* Admin Dashboard (Protected & Admin Only) */}
          <Route path="/admin" element={
            <ProtectedRoute adminOnly={true}>
              <AdminLayout>
                <AdminDashboard />
              </AdminLayout>
            </ProtectedRoute>
          } />
          <Route path="/admin/users" element={
            <ProtectedRoute adminOnly={true}>
              <AdminLayout>
                <AdminUsers />
              </AdminLayout>
            </ProtectedRoute>
          } />
          <Route path="/admin/knowledge" element={
            <ProtectedRoute adminOnly={true}>
              <AdminLayout>
                <AdminKnowledge />
              </AdminLayout>
            </ProtectedRoute>
          } />
          <Route path="/admin/crawler" element={
            <ProtectedRoute adminOnly={true}>
              <AdminLayout>
                <AdminCrawler />
              </AdminLayout>
            </ProtectedRoute>
          } />
          <Route path="/admin/documents" element={
            <ProtectedRoute adminOnly={true}>
              <AdminLayout>
                <AdminDocuments />
              </AdminLayout>
            </ProtectedRoute>
          } />
          <Route path="/admin/analytics" element={
            <ProtectedRoute adminOnly={true}>
              <AdminLayout>
                <AdminAnalytics />
              </AdminLayout>
            </ProtectedRoute>
          } />
          <Route path="/admin/unanswered" element={
            <ProtectedRoute adminOnly={true}>
              <AdminLayout>
                <AdminUnanswered />
              </AdminLayout>
            </ProtectedRoute>
          } />
          <Route path="/admin/activity" element={
            <ProtectedRoute adminOnly={true}>
              <AdminLayout>
                <AdminActivity />
              </AdminLayout>
            </ProtectedRoute>
          } />
          <Route path="/admin/settings" element={
            <ProtectedRoute adminOnly={true}>
              <AdminLayout>
                <AdminSettings />
              </AdminLayout>
            </ProtectedRoute>
          } />

          {/* Fallback */}
          <Route path="*" element={<Navigate to="/chat" replace />} />
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;
