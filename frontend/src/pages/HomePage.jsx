import { useNavigate } from 'react-router-dom';
import { 
  GraduationCap, Sparkles, BookOpen, 
  MessageSquare, Users, Building2, ArrowRight, Globe
} from 'lucide-react';

export default function HomePage() {
  const navigate = useNavigate();

  const QUICK_QUESTIONS = [
    { text: 'What courses are offered at VVCOE?', category: 'Courses' },
    { text: 'How do I apply for B.E / M.E admissions?', category: 'Admissions' },
    { text: 'What placement opportunities are available?', category: 'Placements' },
    { text: 'What sports and hostel facilities exist?', category: 'Campus Life' },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-900 via-blue-950 to-slate-900 text-white flex flex-col font-sans">
      {/* Top Navbar */}
      <header className="border-b border-blue-800/40 bg-slate-900/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3 cursor-pointer" onClick={() => navigate('/')}>
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-600 to-indigo-500 flex items-center justify-center shadow-lg shadow-blue-500/20">
              <GraduationCap className="w-6 h-6 text-white" />
            </div>
            <div>
              <span className="font-bold text-lg text-white tracking-wide">VVCOE AI</span>
              <span className="text-xs text-blue-400 block -mt-1 font-medium">College Assistant</span>
            </div>
          </div>

          <nav className="hidden md:flex items-center gap-8 text-sm font-medium text-slate-300">
            <a href="#features" className="hover:text-white transition-colors">Features</a>
            <a href="#quick-questions" className="hover:text-white transition-colors">Explore FAQ</a>
            <a href="https://www.vvcoe.org" target="_blank" rel="noreferrer" className="hover:text-white transition-colors flex items-center gap-1.5">
              <Globe className="w-4 h-4 text-blue-400" /> Official Website
            </a>
          </nav>

          <div className="flex items-center gap-3">
            <button
              onClick={() => navigate('/login')}
              className="px-4 py-2 rounded-xl text-xs font-semibold text-slate-300 hover:text-white hover:bg-slate-800/70 border border-slate-700/60 transition-all"
            >
              Sign In
            </button>
            <button
              onClick={() => navigate('/chat')}
              className="px-5 py-2.5 rounded-xl text-xs font-bold bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white shadow-lg shadow-blue-600/30 transition-all active:scale-95 flex items-center gap-2"
            >
              <MessageSquare className="w-4 h-4" /> Start Chatting
            </button>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <main className="flex-1">
        <section className="relative overflow-hidden py-20 lg:py-28 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto text-center">
          {/* Background Glow */}
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-96 h-96 bg-blue-600/20 blur-[120px] rounded-full pointer-events-none" />

          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-blue-500/10 border border-blue-500/30 text-blue-300 text-xs font-semibold mb-8 animate-fade-in">
            <Sparkles className="w-4 h-4 text-blue-400" />
            Official V V College of Engineering Knowledge Base
          </div>

          <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-white mb-6 leading-tight max-w-4xl mx-auto">
            Instant AI Assistance for <span className="bg-gradient-to-r from-blue-400 via-indigo-300 to-purple-400 bg-clip-text text-transparent">Students & Faculty</span>
          </h1>

          <p className="text-lg sm:text-xl text-slate-300 max-w-2xl mx-auto mb-10 leading-relaxed font-normal">
            Ask anything about VVCOE courses, admissions, department details, placements, exam guidelines, and campus facilities in natural language.
          </p>

          <div className="flex flex-wrap items-center justify-center gap-4 max-w-md mx-auto">
            <button
              onClick={() => navigate('/chat')}
              className="w-full sm:w-auto px-8 py-4 rounded-xl text-sm font-bold bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 text-white shadow-xl shadow-blue-600/25 transition-all transform hover:-translate-y-0.5 active:translate-y-0 flex items-center justify-center gap-3"
            >
              <MessageSquare className="w-5 h-5" />
              Launch Chat Assistant
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        </section>

        {/* Quick Questions Section */}
        <section id="quick-questions" className="py-12 bg-slate-900/60 border-y border-slate-800/60 px-4 sm:px-6 lg:px-8">
          <div className="max-w-7xl mx-auto">
            <div className="text-center mb-8">
              <h2 className="text-2xl font-bold text-white mb-2">Popular Student Inquiries</h2>
              <p className="text-slate-400 text-sm">Click any question below to test the AI assistant directly</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              {QUICK_QUESTIONS.map((q, idx) => (
                <div
                  key={idx}
                  onClick={() => navigate('/chat')}
                  className="p-5 rounded-2xl bg-slate-800/50 border border-slate-700/50 hover:border-blue-500/50 hover:bg-slate-800 transition-all cursor-pointer group flex flex-col justify-between"
                >
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-wider px-2.5 py-1 rounded-md bg-blue-500/10 text-blue-400 mb-3 inline-block">
                      {q.category}
                    </span>
                    <p className="text-sm font-medium text-slate-200 group-hover:text-white transition-colors">
                      "{q.text}"
                    </p>
                  </div>
                  <div className="mt-4 flex items-center text-xs font-semibold text-blue-400 group-hover:translate-x-1 transition-transform gap-1">
                    Ask AI <ArrowRight className="w-3.5 h-3.5" />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Features Grid */}
        <section id="features" className="py-20 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-white mb-4">Everything You Need To Know About VVCOE</h2>
            <p className="text-slate-400 max-w-xl mx-auto text-sm">
              Powered by advanced Retrieval-Augmented Generation (RAG) indexing official website data and college knowledge base.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="p-8 rounded-2xl bg-slate-800/40 border border-slate-800 hover:border-slate-700 transition-all">
              <div className="w-12 h-12 rounded-xl bg-blue-500/10 text-blue-400 flex items-center justify-center mb-6">
                <BookOpen className="w-6 h-6" />
              </div>
              <h3 className="text-lg font-bold text-white mb-2">Courses & Curriculum</h3>
              <p className="text-slate-400 text-sm leading-relaxed">
                Access accurate information on B.E. (UG) and M.E. (PG) programmes, course structures, and academic departments.
              </p>
            </div>

            <div className="p-8 rounded-2xl bg-slate-800/40 border border-slate-800 hover:border-slate-700 transition-all">
              <div className="w-12 h-12 rounded-xl bg-indigo-500/10 text-indigo-400 flex items-center justify-center mb-6">
                <Users className="w-6 h-6" />
              </div>
              <h3 className="text-lg font-bold text-white mb-2">Faculty & Student Helper</h3>
              <p className="text-slate-400 text-sm leading-relaxed">
                Get quick support for both students and faculty members on academic procedures, guidelines, and circulars.
              </p>
            </div>

            <div className="p-8 rounded-2xl bg-slate-800/40 border border-slate-800 hover:border-slate-700 transition-all">
              <div className="w-12 h-12 rounded-xl bg-purple-500/10 text-purple-400 flex items-center justify-center mb-6">
                <Building2 className="w-6 h-6" />
              </div>
              <h3 className="text-lg font-bold text-white mb-2">Campus Facilities & Placements</h3>
              <p className="text-slate-400 text-sm leading-relaxed">
                Explore training activities, placement history, hostel details, sports facilities, and transport details.
              </p>
            </div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-800/80 bg-slate-950 py-8 px-4 sm:px-6 lg:px-8 text-center text-xs text-slate-500">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row justify-between items-center gap-4">
          <p>© {new Date().getFullYear()} V V College of Engineering (VVCOE). All rights reserved.</p>
          <div className="flex items-center gap-6">
            <a href="https://www.vvcoe.org" target="_blank" rel="noreferrer" className="hover:text-slate-300 transition-colors">VVCOE Official Site</a>
          </div>
        </div>
      </footer>
    </div>
  );
}
