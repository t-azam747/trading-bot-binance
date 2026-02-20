import React, { useState } from 'react'
import {
  Activity,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  XCircle,
} from 'lucide-react'
import { useUIStore } from '../store/uiStore'

const Stat: React.FC<{ label: string; value: string; colour?: string }> = ({
  label,
  value,
  colour = 'text-white',
}) => (
  <div className="bg-black/20 rounded-lg p-3">
    <p className="text-[11px] text-slate-500 mb-1">{label}</p>
    <p className={`text-sm font-mono font-medium truncate ${colour}`}>{value}</p>
  </div>
)

export const ResponseBox: React.FC = () => {
  const { loading, orderResponse } = useUIStore()
  const [showRaw, setShowRaw] = useState(false)

  /* ── Loading ── */
  if (loading) {
    return (
      <div className="rounded-xl border border-brand/20 bg-brand-dim p-8 flex flex-col items-center justify-center min-h-[180px] gap-3 animate-fade-in">
        <Activity className="w-7 h-7 text-brand animate-pulse" />
        <p className="text-slate-400 text-sm">Sending to Binance Testnet…</p>
      </div>
    )
  }

  /* ── Idle ── */
  if (!orderResponse) {
    return (
      <div className="rounded-xl border border-white/5 bg-surface-800/40 p-8 flex flex-col items-center justify-center min-h-[180px] gap-3">
        <div className="w-11 h-11 rounded-full bg-white/5 flex items-center justify-center">
          <Activity className="w-5 h-5 text-slate-600" />
        </div>
        <p className="text-slate-500 text-sm">Place an order to see results here</p>
      </div>
    )
  }

  const { success, data, error } = orderResponse

  /* ── Error ── */
  if (!success) {
    return (
      <div className="rounded-xl border border-sell/30 bg-sell/5 p-5 animate-fade-in">
        <div className="flex items-center gap-2 mb-3">
          <XCircle className="w-5 h-5 text-sell shrink-0" />
          <h3 className="text-sell font-semibold text-sm">Order Failed</h3>
        </div>
        <div className="bg-black/30 rounded-lg p-3 font-mono text-xs text-sell/80 break-all">
          {error}
        </div>
      </div>
    )
  }

  /* ── Success ── */
  const d = (data ?? {}) as Record<string, string>
  const statusColour =
    d.status === 'FILLED'
      ? 'text-buy'
      : d.status === 'NEW'
      ? 'text-amber-400'
      : 'text-slate-300'
  const avgPrice = d.avgPrice ? `$${Number(d.avgPrice).toLocaleString()}` : 'N/A'

  return (
    <div className="rounded-xl border border-buy/30 bg-buy/5 p-5 animate-fade-in">
      <div className="flex items-center gap-2 mb-4">
        <CheckCircle2 className="w-5 h-5 text-buy" />
        <h3 className="text-buy font-semibold text-sm">Order Placed Successfully</h3>
      </div>

      <div className="grid grid-cols-2 gap-2 mb-4">
        <Stat label="Order ID" value={String(d.orderId ?? 'N/A')} />
        <Stat label="Status" value={d.status ?? 'N/A'} colour={statusColour} />
        <Stat label="Executed Qty" value={d.executedQty ?? 'N/A'} />
        <Stat label="Avg Price" value={avgPrice} />
      </div>

      {/* Collapsible raw JSON */}
      <button
        onClick={() => setShowRaw((v) => !v)}
        className="w-full flex items-center justify-between px-3 py-2 rounded-lg
          bg-black/20 text-xs text-slate-400 hover:text-slate-200 transition-colors"
      >
        <span>Raw Response</span>
        {showRaw ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
      </button>
      {showRaw && (
        <pre className="mt-2 p-3 bg-black/30 rounded-lg text-xs font-mono text-slate-300 overflow-auto max-h-52">
          {JSON.stringify(data, null, 2)}
        </pre>
      )}
    </div>
  )
}
