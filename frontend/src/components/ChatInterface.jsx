import { useState, useRef, useEffect, useCallback } from 'react'
import axios from 'axios'
import VoiceRecorder from './VoiceRecorder'

const SESSION_ID = 'session-' + Date.now()

// Speak response using Web Speech API
function speak(text) {
  if (!('speechSynthesis' in window)) return
  window.speechSynthesis.cancel()
  const utterance = new SpeechSynthesisUtterance(text)
  utterance.lang = 'en-US'
  utterance.rate = 1.0
  utterance.pitch = 1.0
  window.speechSynthesis.speak(utterance)
}

function DecisionBadge({ decision }) {
  const styles = {
    APPROVED: 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30',
    DENIED:   'bg-red-500/20 text-red-300 border border-red-500/30',
    ESCALATED:'bg-amber-500/20 text-amber-300 border border-amber-500/30',
    PARTIAL:  'bg-blue-500/20 text-blue-300 border border-blue-500/30',
    ERROR:    'bg-slate-500/20 text-slate-300 border border-slate-500/30',
  }
  const icons = {
    APPROVED: '✅', DENIED: '❌', ESCALATED: '⚠️', PARTIAL: '⚠️', ERROR: '❗'
  }
  const style = styles[decision] || styles.ERROR
  const icon = icons[decision] || '❓'
  return (
    <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${style}`}>
      {icon} {decision}
    </span>
  )
}

function Message({ msg }) {
  const isUser = msg.role === 'user'
  return (
    <div className={`flex slide-in ${isUser ? 'justify-end' : 'justify-start'}`}>
      {!isUser && (
        <div className="w-8 h-8 rounded-full bg-brand-600 flex items-center justify-center text-sm mr-2 mt-1 flex-shrink-0">
          🤖
        </div>
      )}
      <div className={`max-w-[80%] ${isUser ? 'items-end' : 'items-start'} flex flex-col gap-1`}>
        <div className={`
          px-4 py-3 rounded-2xl text-sm leading-relaxed whitespace-pre-wrap
          ${isUser
            ? 'bg-brand-600 text-white rounded-br-sm'
            : 'bg-slate-700/80 text-slate-100 rounded-bl-sm border border-slate-600/50'
          }
        `}>
          {msg.content}
        </div>
        <div className="flex items-center gap-2 px-1">
          {msg.decision && <DecisionBadge decision={msg.decision} />}
          <span className="text-xs text-slate-500">{msg.timestamp}</span>
        </div>
      </div>
      {isUser && (
        <div className="w-8 h-8 rounded-full bg-slate-600 flex items-center justify-center text-sm ml-2 mt-1 flex-shrink-0">
          👤
        </div>
      )}
    </div>
  )
}

function TypingIndicator() {
  return (
    <div className="flex justify-start slide-in">
      <div className="w-8 h-8 rounded-full bg-brand-600 flex items-center justify-center text-sm mr-2 flex-shrink-0">
        🤖
      </div>
      <div className="bg-slate-700/80 border border-slate-600/50 px-4 py-3 rounded-2xl rounded-bl-sm">
        <span className="flex gap-1 items-center h-4">
          {[0,1,2].map(i => (
            <span
              key={i}
              className="w-2 h-2 bg-slate-400 rounded-full pulse-dot"
              style={{ animationDelay: `${i * 0.2}s` }}
            />
          ))}
        </span>
      </div>
    </div>
  )
}

export default function ChatInterface() {
  const [messages, setMessages] = useState([
    {
      id: 1,
      role: 'assistant',
      content: "Hello! I'm the ShopNest Refund Agent. I can help you process a refund request.\n\nPlease tell me your name or order number and describe your issue.",
      timestamp: new Date().toLocaleTimeString(),
    }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [voiceEnabled, setVoiceEnabled] = useState(false)
  const bottomRef = useRef(null)
  const inputRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const sendMessage = useCallback(async (text) => {
    const trimmed = text.trim()
    if (!trimmed || loading) return

    const userMsg = {
      id: Date.now(),
      role: 'user',
      content: trimmed,
      timestamp: new Date().toLocaleTimeString(),
    }

    setMessages(prev => [...prev, userMsg])
    setInput('')
    setLoading(true)

    try {
      const { data } = await axios.post('/api/chat', {
        message: trimmed,
        session_id: SESSION_ID,
      })

      const agentMsg = {
        id: Date.now() + 1,
        role: 'assistant',
        content: data.response,
        decision: data.decision,
        timestamp: new Date().toLocaleTimeString(),
      }

      setMessages(prev => [...prev, agentMsg])

      // Speak response if voice enabled
      if (voiceEnabled) speak(data.response)

    } catch (err) {
      setMessages(prev => [...prev, {
        id: Date.now() + 1,
        role: 'assistant',
        content: '⚠️ Sorry, I encountered an error processing your request. Please try again.',
        timestamp: new Date().toLocaleTimeString(),
      }])
    } finally {
      setLoading(false)
      inputRef.current?.focus()
    }
  }, [loading, voiceEnabled])

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage(input)
    }
  }

  const handleTranscript = useCallback((transcript) => {
    setInput(transcript)
    sendMessage(transcript)
  }, [sendMessage])

  return (
    <div className="flex flex-col h-full bg-slate-800/50 rounded-2xl border border-slate-700/50 overflow-hidden">

      {/* Header */}
      <div className="flex items-center justify-between px-5 py-4 border-b border-slate-700/50 bg-slate-800/80">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-brand-600 flex items-center justify-center text-lg">
            🛒
          </div>
          <div>
            <h2 className="font-semibold text-white text-sm">ShopNest Refund Agent</h2>
            <p className="text-xs text-emerald-400 flex items-center gap-1">
              <span className="w-1.5 h-1.5 bg-emerald-400 rounded-full inline-block" />
              AI Agent Online
            </p>
          </div>
        </div>

        {/* Voice toggle */}
        <button
          onClick={() => setVoiceEnabled(v => !v)}
          title={voiceEnabled ? 'Voice responses on' : 'Voice responses off'}
          className={`text-xs px-3 py-1.5 rounded-lg border transition-all ${
            voiceEnabled
              ? 'bg-brand-600/20 border-brand-500/50 text-brand-300'
              : 'bg-slate-700/50 border-slate-600/50 text-slate-400'
          }`}
        >
          {voiceEnabled ? '🔊 Voice On' : '🔇 Voice Off'}
        </button>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-5 flex flex-col gap-4">
        {messages.map(msg => <Message key={msg.id} msg={msg} />)}
        {loading && <TypingIndicator />}
        <div ref={bottomRef} />
      </div>

      {/* Quick test scenarios */}
      <div className="px-5 pb-2 flex gap-2 flex-wrap">
        {[
          'My name is Priya Sharma, my headphones arrived broken',
          'I am Arjun Mehta, I want to return my shoes',
          'This is Deepa Krishnan, I need a refund for my dinner set',
        ].map((scenario, i) => (
          <button
            key={i}
            onClick={() => sendMessage(scenario)}
            disabled={loading}
            className="text-xs px-3 py-1.5 bg-slate-700/60 hover:bg-slate-600/60 border border-slate-600/40 rounded-lg text-slate-300 transition-all disabled:opacity-40 truncate max-w-[200px]"
          >
            {scenario.split(',')[0]}...
          </button>
        ))}
      </div>

      {/* Input area */}
      <div className="px-4 pb-4">
        <div className="flex items-end gap-2 bg-slate-700/60 border border-slate-600/50 rounded-xl p-2">
          <textarea
            ref={inputRef}
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Describe your refund request... (Enter to send)"
            disabled={loading}
            rows={2}
            className="flex-1 bg-transparent text-sm text-white placeholder-slate-400 resize-none outline-none px-2 py-1 leading-relaxed"
          />
          <div className="flex items-center gap-2 pb-1">
            <VoiceRecorder onTranscript={handleTranscript} disabled={loading} />
            <button
              onClick={() => sendMessage(input)}
              disabled={loading || !input.trim()}
              className="w-10 h-10 rounded-xl bg-brand-600 hover:bg-brand-700 disabled:opacity-40 disabled:cursor-not-allowed flex items-center justify-center transition-all"
            >
              <svg className="w-4 h-4 text-white rotate-90" fill="currentColor" viewBox="0 0 24 24">
                <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
              </svg>
            </button>
          </div>
        </div>
        <p className="text-xs text-slate-500 mt-1.5 text-center">
          Enter to send · Click mic to speak · Shift+Enter for new line
        </p>
      </div>
    </div>
  )
}
