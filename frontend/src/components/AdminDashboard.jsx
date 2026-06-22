import { useWebSocket } from '../hooks/useWebSocket'
import LogPanel from './LogPanel'
import { useRef, useEffect, useState } from 'react'
import axios from 'axios'

function StatCard({ label, value, color }) {
  return (
    <div className="bg-slate-800/80 border border-slate-700/50 rounded-xl p-4 flex flex-col gap-1">
      <span className="text-xs text-slate-400">{label}</span>
      <span className={`text-2xl font-bold ${color}`}>{value}</span>
    </div>
  )
}

export default function AdminDashboard() {
  const { logs, connected, clearLogs } = useWebSocket()
  const bottomRef = useRef(null)
  const [refunds, setRefunds] = useState([])
  const [loadingRefunds, setLoadingRefunds] = useState(true)

  // Auto scroll logs
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [logs])

  // Fetch refund stats
  useEffect(() => {
    const fetchRefunds = async () => {
      try {
        const { data } = await axios.get('/api/refunds')
        setRefunds(data)
      } catch (e) {
        console.error('Failed to fetch refunds:', e)
      } finally {
        setLoadingRefunds(false)
      }
    }
    fetchRefunds()
    // Refresh every 10 seconds
    const interval = setInterval(fetchRefunds, 10000)
    return () => clearInterval(interval)
  }, [])

  // Compute stats
  const stats = {
    total:     refunds.length,
    approved:  refunds.filter(r => r.status === 'approved').length,
    denied:    refunds.filter(r => r.status === 'denied').length,
    escalated: refunds.filter(r => r.status === 'escalated').length,
    pending:   refunds.filter(r => r.status === 'pending').length,
  }

  return (
    <div className="flex flex-col h-full gap-4">

      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-bold text-white">Admin Dashboard</h2>
          <p className="text-xs text-slate-400">Real-time agent reasoning logs</p>
        </div>
        <div className="flex items-center gap-3">
          <span className={`flex items-center gap-1.5 text-xs px-3 py-1.5 rounded-lg border ${
            connected
              ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400'
              : 'bg-red-500/10 border-red-500/30 text-red-400'
          }`}>
            <span className={`w-1.5 h-1.5 rounded-full ${connected ? 'bg-emerald-400 pulse-dot' : 'bg-red-400'}`} />
            {connected ? 'WS Connected' : 'Disconnected'}
          </span>
          <button
            onClick={clearLogs}
            className="text-xs px-3 py-1.5 bg-slate-700/60 hover:bg-slate-600/60 border border-slate-600/40 rounded-lg text-slate-300 transition-all"
          >
            Clear Logs
          </button>
        </div>
      </div>

      {/* Stats row */}
      <div className="grid grid-cols-4 gap-3">
        <StatCard label="Total Requests"  value={stats.total}     color="text-white" />
        <StatCard label="Approved"        value={stats.approved}  color="text-emerald-400" />
        <StatCard label="Denied"          value={stats.denied}    color="text-red-400" />
        <StatCard label="Escalated"       value={stats.escalated} color="text-amber-400" />
      </div>

      {/* Main panel — logs + refund table side by side */}
      <div className="flex gap-4 flex-1 min-h-0">

        {/* Live logs */}
        <div className="flex-1 flex flex-col bg-slate-800/50 rounded-2xl border border-slate-700/50 overflow-hidden">
          <div className="px-4 py-3 border-b border-slate-700/50 flex items-center justify-between">
            <h3 className="text-sm font-semibold text-white flex items-center gap-2">
              <span className="w-2 h-2 bg-violet-400 rounded-full pulse-dot" />
              Agent Reasoning Logs
            </h3>
            <span className="text-xs text-slate-500">{logs.length} events</span>
          </div>

          <div className="flex-1 overflow-y-auto p-3 flex flex-col gap-2">
            {logs.length === 0 ? (
              <div className="flex flex-col items-center justify-center h-full text-slate-500 gap-2">
                <span className="text-3xl">📋</span>
                <p className="text-sm">Waiting for agent activity...</p>
                <p className="text-xs">Send a chat message to see logs appear here</p>
              </div>
            ) : (
              logs.map(log => <LogPanel key={log.id} log={log} />)
            )}
            <div ref={bottomRef} />
          </div>
        </div>

        {/* Refund requests table */}
        <div className="w-80 flex flex-col bg-slate-800/50 rounded-2xl border border-slate-700/50 overflow-hidden">
          <div className="px-4 py-3 border-b border-slate-700/50">
            <h3 className="text-sm font-semibold text-white">Refund Requests</h3>
            <p className="text-xs text-slate-400">Auto-refreshes every 10s</p>
          </div>

          <div className="flex-1 overflow-y-auto">
            {loadingRefunds ? (
              <div className="flex items-center justify-center h-20 text-slate-500 text-sm">
                Loading...
              </div>
            ) : refunds.length === 0 ? (
              <div className="flex items-center justify-center h-20 text-slate-500 text-sm">
                No refund requests yet
              </div>
            ) : (
              refunds.map(r => (
                <div
                  key={r.id}
                  className="px-4 py-3 border-b border-slate-700/30 hover:bg-slate-700/20 transition-all"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <p className="text-xs font-medium text-white truncate">{r.customer_name}</p>
                      <p className="text-xs text-slate-400 truncate">{r.product_name}</p>
                      <p className="text-xs text-slate-500 font-mono">{r.order_number}</p>
                    </div>
                    <StatusBadge status={r.status} />
                  </div>
                  <div className="flex items-center justify-between mt-1.5">
                    <span className="text-xs text-slate-400">₹{r.amount}</span>
                    {r.refund_amount !== null && r.refund_amount > 0 && (
                      <span className="text-xs text-emerald-400">↩ ₹{r.refund_amount}</span>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

function StatusBadge({ status }) {
  const styles = {
    pending:   'bg-slate-600/40 text-slate-300',
    approved:  'bg-emerald-500/20 text-emerald-300',
    denied:    'bg-red-500/20 text-red-300',
    escalated: 'bg-amber-500/20 text-amber-300',
  }
  const icons = {
    pending: '⏳', approved: '✅', denied: '❌', escalated: '⚠️'
  }
  return (
    <span className={`text-xs px-2 py-0.5 rounded-full whitespace-nowrap ${styles[status] || styles.pending}`}>
      {icons[status] || '❓'} {status}
    </span>
  )
}
