export default function LogPanel({ log }) {
  const typeStyles = {
    crew_start:       'border-l-brand-500 bg-brand-500/5',
    crew_complete:    'border-l-emerald-500 bg-emerald-500/5',
    crew_error:       'border-l-red-500 bg-red-500/5',
    agent_start:      'border-l-violet-500 bg-violet-500/5',
    request_start:    'border-l-sky-500 bg-sky-500/5',
    request_complete: 'border-l-emerald-500 bg-emerald-500/5',
    error:            'border-l-red-500 bg-red-500/5',
    connected:        'border-l-emerald-500 bg-emerald-500/5',
  }

  const typeLabels = {
    crew_start:       'CREW',
    crew_complete:    'CREW',
    crew_error:       'ERROR',
    agent_start:      'AGENT',
    request_start:    'REQUEST',
    request_complete: 'COMPLETE',
    error:            'ERROR',
    connected:        'SYSTEM',
  }

  const labelColors = {
    crew_start:       'text-brand-400',
    crew_complete:    'text-emerald-400',
    crew_error:       'text-red-400',
    agent_start:      'text-violet-400',
    request_start:    'text-sky-400',
    request_complete: 'text-emerald-400',
    error:            'text-red-400',
    connected:        'text-emerald-400',
  }

  const style = typeStyles[log.type] || 'border-l-slate-500 bg-slate-500/5'
  const label = typeLabels[log.type] || log.type.toUpperCase()
  const labelColor = labelColors[log.type] || 'text-slate-400'

  return (
    <div className={`border-l-2 pl-3 py-2 pr-2 rounded-r-lg slide-in ${style}`}>
      <div className="flex items-start justify-between gap-2">
        <div className="flex items-center gap-2 flex-wrap">
          <span className={`text-xs font-bold font-mono ${labelColor}`}>
            [{label}]
          </span>
          <span className="text-xs text-slate-200 leading-relaxed">
            {log.message}
          </span>
        </div>
        <span className="text-xs text-slate-500 whitespace-nowrap flex-shrink-0">
          {log.timestamp}
        </span>
      </div>

      {/* Show extra data if present */}
      {log.data && Object.keys(log.data).length > 0 && (
        <pre className="mt-1.5 text-xs text-slate-400 font-mono bg-slate-900/50 rounded p-2 overflow-x-auto">
          {JSON.stringify(log.data, null, 2)}
        </pre>
      )}
    </div>
  )
}
