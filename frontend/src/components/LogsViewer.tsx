import React, { useCallback, useEffect, useRef, useState } from 'react'
import { Pause, Play, RefreshCw, Terminal } from 'lucide-react'
import { fetchLogs } from '../api/trading'
import { useUIStore } from '../store/uiStore'

// ── Log-level colour mapping ──────────────────────────────────────────────────
const levelColour = (line: string): string => {
  if (/\[ERROR\s*\]/.test(line)) return 'text-sell'
  if (/\[WARNING\s*\]/.test(line)) return 'text-amber-400'
  if (/\[DEBUG\s*\]/.test(line)) return 'text-slate-600'
  if (/\[INFO\s*\]/.test(line)) return 'text-slate-300'
  return 'text-slate-500'
}

// ── Formatted log line (highlight timestamp, level, module) ──────────────────
const LogLine: React.FC<{ line: string; index: number }> = ({ line, index }) => {
  const match = line.match(/^(\[[\d\-: ]+\])\s+(\[[^\]]+\])\s+(\[[^\]]+\])\s+(.*)$/)
  if (!match) {
    return (
      <div key={index} className={`text-xs font-mono py-0.5 ${levelColour(line)}`}>
        {line}
      </div>
    )
  }
  const [, ts, level, mod, msg] = match
  const lc =
    level.includes('ERROR') ? 'text-sell font-semibold' :
    level.includes('WARNING') ? 'text-amber-400 font-semibold' :
    level.includes('DEBUG') ? 'text-slate-600' :
    'text-brand font-semibold'

  return (
    <div className="text-xs font-mono py-0.5 leading-5">
      <span className="text-slate-700">{ts}</span>{' '}
      <span className={lc}>{level}</span>{' '}
      <span className="text-slate-600">{mod}</span>{' '}
      <span className={levelColour(line)}>{msg}</span>
    </div>
  )
}

// ── Main component ────────────────────────────────────────────────────────────
export const LogsViewer: React.FC = () => {
  const { logs, setLogs } = useUIStore()
  const [autoScroll, setAutoScroll] = useState(true)
  const [live, setLive] = useState(true)
  const [spinning, setSpinning] = useState(false)
  const scrollRef = useRef<HTMLDivElement>(null)
  const intervalRef = useRef<ReturnType<typeof setInterval>>()

  const refresh = useCallback(async () => {
    setSpinning(true)
    try {
      setLogs(await fetchLogs(150))
    } catch {
      /* ignore — backend may not be running yet */
    } finally {
      setSpinning(false)
    }
  }, [setLogs])

  // Initial load
  useEffect(() => { refresh() }, [refresh])

  // Auto-refresh every 3 s
  useEffect(() => {
    if (live) intervalRef.current = setInterval(refresh, 3_000)
    return () => clearInterval(intervalRef.current)
  }, [live, refresh])

  // Auto-scroll
  useEffect(() => {
    if (autoScroll && scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [logs, autoScroll])

  return (
    <div className="flex flex-col h-full min-h-[260px] max-h-[420px]">
      {/* Toolbar */}
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <Terminal className="w-4 h-4 text-slate-500" />
          <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-widest">
            bot.log
          </span>
          <span className="text-[11px] text-slate-700 font-mono">{logs.length} lines</span>
        </div>
        <div className="flex items-center gap-2">
          {/* Auto-scroll toggle */}
          <button
            onClick={() => setAutoScroll((v) => !v)}
            title="Toggle auto-scroll"
            className={`text-[11px] px-2 py-1 rounded-md border transition-colors
              ${autoScroll
                ? 'border-brand/30 text-brand bg-brand-dim'
                : 'border-white/10 text-slate-500 hover:text-slate-300'}`}
          >
            Scroll
          </button>
          {/* Live toggle */}
          <button
            onClick={() => setLive((v) => !v)}
            className={`flex items-center gap-1 px-2.5 py-1 rounded-md border text-[11px] transition-colors
              ${live
                ? 'border-buy/30 text-buy bg-buy-dim'
                : 'border-white/10 text-slate-500 hover:text-slate-300'}`}
          >
            {live ? <Pause className="w-3 h-3" /> : <Play className="w-3 h-3" />}
            {live ? 'Live' : 'Paused'}
          </button>
          {/* Manual refresh */}
          <button
            onClick={refresh}
            disabled={spinning}
            className="p-1.5 rounded-md border border-white/10 text-slate-500 hover:text-slate-300 transition-colors"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${spinning ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {/* Terminal body */}
      <div
        ref={scrollRef}
        className="flex-1 overflow-y-auto bg-black/40 border border-white/5 rounded-xl p-4"
      >
        {logs.length === 0 ? (
          <p className="text-slate-700 text-xs font-mono">
            No logs yet — start the backend and place an order.
          </p>
        ) : (
          logs.map((line, i) => <LogLine key={i} line={line} index={i} />)
        )}
      </div>
    </div>
  )
}
