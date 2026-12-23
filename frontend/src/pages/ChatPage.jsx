import { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Send, Plus, Trash2, Search, GraduationCap, User,
  LogOut, Copy, Check, ExternalLink, MessageSquare,
  ChevronRight, Bot, Sparkles, Menu, X
} from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { useAuth } from '../hooks/useAuth';
import { chatAPI } from '../services/api';
import toast from 'react-hot-toast';

const SUGGESTED_QUESTIONS = [
  'What courses are offered at VVCOE?',
  'What is the admission process?',
  'What hostel facilities are available?',
  'What are the placement opportunities?',
  'Tell me about the departments',
  'How can I contact the college?',
];

function TypingIndicator() {
  return (
    <div className="flex items-end gap-3 animate-fade-in">
      <div className="w-8 h-8 rounded-full bg-primary-600 flex items-center justify-center flex-shrink-0">
        <Bot className="w-4 h-4 text-white" />
      </div>
      <div className="bg-white border border-gray-100 rounded-2xl rounded-bl-none px-4 py-3 shadow-sm">
        <div className="flex gap-1.5 items-center h-5">
          <div className="typing-dot w-2 h-2 bg-primary-400 rounded-full"></div>
          <div className="typing-dot w-2 h-2 bg-primary-400 rounded-full"></div>
          <div className="typing-dot w-2 h-2 bg-primary-400 rounded-full"></div>
        </div>
      </div>
    </div>
  );
}

function MessageBubble({ message }) {
  const isAI = message.sender === 'ai';
  const [copied, setCopied] = useState(false);

  const copyText = () => {
    navigator.clipboard.writeText(message.message);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className={`flex items-end gap-3 animate-fade-in ${isAI ? '' : 'flex-row-reverse'}`}>
      {/* Avatar */}
      <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
        isAI ? 'bg-primary-600' : 'bg-gray-700'
      }`}>
        {isAI ? <Bot className="w-4 h-4 text-white" /> : <User className="w-4 h-4 text-white" />}
      </div>

      {/* Bubble */}
      <div className={`max-w-[75%] group relative ${isAI ? '' : ''}`}>
        <div className={`px-4 py-3 shadow-sm ${
          isAI
            ? 'bg-white border border-gray-100 rounded-2xl rounded-bl-none text-gray-800'
            : 'bg-primary-600 rounded-2xl rounded-br-none text-white'
        }`}>
          {isAI ? (
            <div className="chat-prose text-sm leading-relaxed">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {message.message}
              </ReactMarkdown>
            </div>
          ) : (
            <p className="text-sm leading-relaxed">{message.message}</p>
          )}
        </div>

        {/* Sources */}
        {isAI && message.sources && message.sources.length > 0 && (
          <div className="mt-2 flex flex-wrap gap-1.5">
            {message.sources
              .filter((source) => typeof source?.url === 'string' && /^https?:\/\//i.test(source.url))
              .map((source, i) => (
              <a
                key={i}
                href={source.url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1 text-xs text-primary-600 bg-primary-50 hover:bg-primary-100 border border-primary-200 rounded-full px-2.5 py-1 transition-colors"
              >
                <ExternalLink className="w-3 h-3" />
                {source.title || 'Source'}
              </a>
            ))}
          </div>
        )}

        {/* Copy button for AI messages */}
        {isAI && (
          <button
            onClick={copyText}
            className="absolute -right-8 top-2 opacity-0 group-hover:opacity-100 transition-opacity p-1 hover:bg-gray-100 rounded"
            title="Copy response"
          >
            {copied ? <Check className="w-3.5 h-3.5 text-green-500" /> : <Copy className="w-3.5 h-3.5 text-gray-400" />}
          </button>
        )}
      </div>
    </div>
  );
}

export default function ChatPage() {
  const { conversationId } = useParams();
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [conversations, setConversations] = useState([]);
  const [messages, setMessages] = useState([]);
  const [currentConvId, setCurrentConvId] = useState(conversationId ? parseInt(conversationId) : null);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [typing, setTyping] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    loadHistory();
  }, []);

  useEffect(() => {
    if (conversationId) {
      loadConversation(parseInt(conversationId));
    } else {
      setMessages([]);
      setCurrentConvId(null);
    }
  }, [conversationId]);

  useEffect(() => {
    scrollToBottom();
  }, [messages, typing]);

  const loadHistory = async () => {
    try {
      const res = await chatAPI.history();
      setConversations(res.data);
    } catch (err) {
      console.error('Failed to load history');
    }
  };

  const loadConversation = async (id) => {
    try {
      const res = await chatAPI.getConversation(id);
      setMessages(res.data.messages);
      setCurrentConvId(id);
    } catch (err) {
      toast.error('Failed to load conversation');
      navigate('/chat');
    }
  };

  const sendMessage = async (text = null) => {
    const question = (text || input).trim();
    if (!question || loading) return;

    setInput('');
    setLoading(true);

    // Optimistically add user message
    const tempUserMsg = {
      id: Date.now(),
      sender: 'user',
      message: question,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUserMsg]);
    setTyping(true);

    try {
      const res = await chatAPI.send({
        question,
        conversation_id: currentConvId,
      });

      const { answer, sources, conversation_id, message_id } = res.data;

      // Add AI response
      const aiMsg = {
        id: message_id,
        sender: 'ai',
        message: answer,
        sources: sources,
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, aiMsg]);
      setCurrentConvId(conversation_id);

      // Update URL and sidebar
      if (!currentConvId) {
        navigate(`/chat/${conversation_id}`, { replace: true });
      }
      loadHistory();
    } catch (err) {
      toast.error('Failed to get response. Please try again.');
      setMessages((prev) => prev.filter((m) => m.id !== tempUserMsg.id));
    } finally {
      setTyping(false);
      setLoading(false);
      inputRef.current?.focus();
    }
  };

  const startNewChat = () => {
    navigate('/chat');
    setMessages([]);
    setCurrentConvId(null);
    inputRef.current?.focus();
  };

  const deleteConversation = async (id, e) => {
    e.stopPropagation();
    try {
      await chatAPI.deleteConversation(id);
      if (id === currentConvId) {
        navigate('/chat');
        setMessages([]);
        setCurrentConvId(null);
      }
      setConversations((prev) => prev.filter((c) => c.id !== id));
      toast.success('Conversation deleted');
    } catch {
      toast.error('Failed to delete');
    }
  };

  const filteredConversations = conversations.filter((c) =>
    c.title.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="h-screen flex bg-gray-50 overflow-hidden">
      {/* Sidebar */}
      <div className={`${sidebarOpen ? 'w-72' : 'w-0'} flex-shrink-0 transition-all duration-300 overflow-hidden`}>
        <div className="h-full w-72 bg-primary-900 flex flex-col">
          {/* Header */}
          <div className="p-4 border-b border-primary-800">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 bg-white/10 rounded-xl flex items-center justify-center">
                <GraduationCap className="w-5 h-5 text-white" />
              </div>
              <div>
                <h1 className="text-white font-bold text-sm leading-tight">VVCOE AI</h1>
                <p className="text-primary-300 text-xs">College Assistant</p>
              </div>
            </div>
            <button
              onClick={startNewChat}
              className="w-full flex items-center justify-center gap-2 bg-primary-700 hover:bg-primary-600 text-white rounded-xl py-2.5 px-4 text-sm font-medium transition-colors"
            >
              <Plus className="w-4 h-4" />
              New Chat
            </button>
          </div>

          {/* Search */}
          <div className="px-3 py-2">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-primary-400" />
              <input
                type="text"
                placeholder="Search conversations..."
                className="w-full bg-primary-800/50 text-white placeholder-primary-400 rounded-lg py-2 pl-8 pr-3 text-xs focus:outline-none focus:ring-1 focus:ring-primary-500"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
            </div>
          </div>

          {/* Conversations */}
          <div className="flex-1 overflow-y-auto py-2 px-3 space-y-1">
            {filteredConversations.length === 0 && (
              <p className="text-primary-400 text-xs text-center py-8">No conversations yet</p>
            )}
            {filteredConversations.map((conv) => (
              <div
                key={conv.id}
                onClick={() => navigate(`/chat/${conv.id}`)}
                className={`group flex items-center justify-between px-3 py-2.5 rounded-lg cursor-pointer transition-all ${
                  conv.id === currentConvId
                    ? 'bg-primary-700 text-white'
                    : 'text-primary-200 hover:bg-primary-800'
                }`}
              >
                <div className="flex items-center gap-2 overflow-hidden">
                  <MessageSquare className="w-3.5 h-3.5 flex-shrink-0" />
                  <span className="text-xs truncate">{conv.title}</span>
                </div>
                <button
                  onClick={(e) => deleteConversation(conv.id, e)}
                  className="opacity-0 group-hover:opacity-100 p-1 hover:text-red-400 transition-all flex-shrink-0"
                >
                  <Trash2 className="w-3 h-3" />
                </button>
              </div>
            ))}
          </div>

          {/* User Profile */}
          <div className="p-3 border-t border-primary-800">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-full bg-primary-600 flex items-center justify-center text-white text-xs font-bold">
                {user?.name?.[0]?.toUpperCase()}
              </div>
              <div className="flex-1 overflow-hidden">
                <p className="text-white text-xs font-medium truncate">{user?.name}</p>
                <p className="text-primary-400 text-xs truncate">{user?.email}</p>
              </div>
              <div className="flex gap-1">
                {user?.role === 'admin' && (
                  <button
                    onClick={() => navigate('/admin')}
                    className="p-1.5 text-primary-400 hover:text-white transition-colors"
                    title="Admin Dashboard"
                  >
                    <Sparkles className="w-4 h-4" />
                  </button>
                )}
                <button
                  onClick={() => { logout(); navigate('/login'); }}
                  className="p-1.5 text-primary-400 hover:text-red-400 transition-colors"
                  title="Logout"
                >
                  <LogOut className="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Bar */}
        <header className="h-14 bg-white border-b border-gray-200 flex items-center px-4 gap-3 flex-shrink-0">
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          >
            {sidebarOpen ? <X className="w-5 h-5 text-gray-500" /> : <Menu className="w-5 h-5 text-gray-500" />}
          </button>
          <div className="flex items-center gap-2">
            <GraduationCap className="w-5 h-5 text-primary-600" />
            <h2 className="font-semibold text-gray-800 text-sm">
              {currentConvId
                ? conversations.find((c) => c.id === currentConvId)?.title || 'Conversation'
                : 'New Chat'}
            </h2>
          </div>
        </header>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 md:p-6">
          {messages.length === 0 ? (
            /* Welcome Screen */
            <div className="max-w-2xl mx-auto text-center py-16 animate-fade-in">
              <div className="inline-flex items-center justify-center w-20 h-20 bg-primary-50 rounded-2xl mb-6">
                <GraduationCap className="w-10 h-10 text-primary-600" />
              </div>
              <h2 className="text-2xl font-bold text-gray-900 mb-3">VVCOE AI Assistant</h2>
              <p className="text-gray-500 mb-8 max-w-md mx-auto">
                Ask me anything about V V College of Engineering — admissions, courses, departments, facilities, placements, and more.
              </p>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-left">
                {SUGGESTED_QUESTIONS.map((q, i) => (
                  <button
                    key={i}
                    onClick={() => sendMessage(q)}
                    className="p-4 bg-white border border-gray-200 hover:border-primary-300 hover:bg-primary-50 rounded-xl text-sm text-gray-700 text-left transition-all group flex items-center justify-between"
                  >
                    <span>{q}</span>
                    <ChevronRight className="w-4 h-4 text-gray-400 group-hover:text-primary-500 flex-shrink-0" />
                  </button>
                ))}
              </div>
            </div>
          ) : (
            /* Message List */
            <div className="max-w-3xl mx-auto space-y-6">
              {messages.map((msg) => (
                <MessageBubble key={msg.id} message={msg} />
              ))}
              {typing && <TypingIndicator />}
              <div ref={messagesEndRef} />
            </div>
          )}
        </div>

        {/* Input Area */}
        <div className="border-t border-gray-200 bg-white p-4">
          <div className="max-w-3xl mx-auto">
            {/* Quick Action Chips */}
            <div className="flex items-center gap-2 overflow-x-auto pb-2.5 mb-1 scrollbar-none text-xs">
              {[
                { label: '📚 Courses Offered', query: 'What courses are offered at VVCOE?' },
                { label: '💻 CSE Department', query: 'Tell me about the Computer Science and Engineering department' },
                { label: '🎓 Admissions', query: 'How do I apply for admissions at VVCOE?' },
                { label: '🏆 Placements', query: 'What placement opportunities and companies visit VVCOE?' },
                { label: '🚌 Facilities', query: 'What sports, hostel, and campus facilities are available?' }
              ].map((chip, idx) => (
                <button
                  key={idx}
                  onClick={() => sendMessage(chip.query)}
                  disabled={loading}
                  className="px-3 py-1.5 rounded-full bg-slate-100 hover:bg-blue-50 text-slate-700 hover:text-blue-700 border border-slate-200 hover:border-blue-300 font-medium transition-all whitespace-nowrap active:scale-95 disabled:opacity-50"
                >
                  {chip.label}
                </button>
              ))}
            </div>
            <div className="flex items-end gap-3 bg-gray-50 border border-gray-200 rounded-2xl px-4 py-3 focus-within:border-primary-400 focus-within:ring-1 focus-within:ring-primary-400 transition-all">
              <textarea
                ref={inputRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    sendMessage();
                  }
                }}
                placeholder="Ask about VVCOE courses, admissions, facilities..."
                rows={1}
                className="flex-1 bg-transparent resize-none text-sm text-gray-800 placeholder-gray-400 focus:outline-none max-h-32 leading-relaxed"
                style={{ minHeight: '24px' }}
              />
              <button
                onClick={() => sendMessage()}
                disabled={!input.trim() || loading}
                className="p-2 bg-primary-600 hover:bg-primary-700 disabled:bg-gray-300 text-white rounded-xl transition-all disabled:cursor-not-allowed active:scale-95 flex-shrink-0"
              >
                <Send className="w-4 h-4" />
              </button>
            </div>
            <p className="text-xs text-gray-400 text-center mt-2">
              Powered by Gemini AI · VVCOE Official Knowledge Base
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
