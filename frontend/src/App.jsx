import { useState } from 'react'
import ChatInterface from './components/ChatInterface'
import AdminDashboard from './components/AdminDashboard'

export default function App() {
  const [activeTab, setActiveTab] = useState('chat')

  return (
    <div className="min-h-screen bg-slate-900 flex flex-col">

      {/* Top Nav */}
      <nav className="border-b border-slate-700/50 bg-slate-800/80 backdrop-blur px-6 py-3 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-brand-600 flex items-center justify-center text-base">
            🛒
          </div>
          <div>
            <h1 className="text-sm font-bold text-white">RefundAgent</h1>
            <p className="text-xs text-slate-400">ShopNest AI Customer Support</p>
          </div>
        </div>

        {/* Tabs */}
        <div className="flex items-center gap-1 bg-slate-700/50 rounded-xl p-1">
          {[
            { id: 'chat',  label: '💬 Customer Chat' },
            { id: 'admin', label: '📊 Admin Dashboard' },
          ].map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`
                px-4 py-2 rounded-lg text-xs font-medium transition-all duration-200
                ${activeTab === tab.id
                  ? 'bg-slate-600 text-white shadow-sm'
                  : 'text-slate-400 hover:text-slate-200'
                }
              `}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Status */}
        <div className="flex items-center gap-2 text-xs text-slate-400">
          <span className="w-1.5 h-1.5 bg-emerald-400 rounded-full pulse-dot" />
          Powered by CrewAI + Groq
        </div>
      </nav>

      {/* Main Content */}
      <main className="flex-1 p-6 overflow-hidden">
        {activeTab === 'chat' ? (
          <div className="max-w-3xl mx-auto h-[calc(100vh-120px)]">
            <ChatInterface />
          </div>
        ) : (
          <div className="h-[calc(100vh-120px)]">
            <AdminDashboard />
          </div>
        )}
      </main>
    </div>
  )
}
