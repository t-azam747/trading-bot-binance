import React, { useEffect, useState } from 'react'
import { TrendingUp } from 'lucide-react'
import { checkHealth } from '../api/trading'

export const Header: React.FC = () => {
  const [online, setOnline] = useState<boolean | null>(null)

  useEffect(() => {
    const ping = async () => setOnline(await checkHealth())
    ping()
    const id = setInterval(ping, 10_000)
    return () => clearInterval(id)
  }, [])

  const statusColor =
    online === null ? 'text-slate-500' : online ? 'text-buy' : 'text-sell'
  const dotColor =
    online === null
      ? 'bg-slate-500 animate-pulse'
      : online
      ? 'bg-buy animate-pulse-slow'
      : 'bg-sell'
  const statusLabel =
    online === null ? 'Checking…' : online ? 'Backend Online' : 'Backend Offline'

  return (
    <header className="flex items-center justify-between px-6 py-4 border-b border-white/5 bg-surface-800/80 backdrop-blur-sm shrink-0">
      {/* Logo */}
      <div className="flex items-center gap-3">
        <div className="w-9 h-9 rounded-xl bg-brand-dim border border-brand/25 flex items-center justify-center">
          <TrendingUp className="w-4 h-4 text-brand" />
        </div>
        <div>
          <h1 className="text-white font-semibold text-base leading-none">
            Binance Futures Bot
          </h1>
          <p className="text-[11px] text-slate-600 mt-0.5 font-mono">REST API v1.0</p>
        </div>
      </div>

      {/* Right badges */}
      <div className="flex items-center gap-3">
        <span className="px-2.5 py-1 rounded-full bg-amber-500/10 border border-amber-500/30 text-amber-400 text-[11px] font-mono font-medium tracking-widest">
          TESTNET
        </span>
        <div className="flex items-center gap-1.5">
          <span className={`w-2 h-2 rounded-full ${dotColor}`} />
          <span className={`text-xs font-mono ${statusColor}`}>{statusLabel}</span>
        </div>
      </div>
    </header>
  )
}
