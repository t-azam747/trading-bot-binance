import React from 'react'
import { ClipboardList } from 'lucide-react'
import { useUIStore } from '../store/uiStore'

export const OrderSummary: React.FC = () => {
  const { lastOrderPayload } = useUIStore()

  if (!lastOrderPayload) {
    return (
      <div className="rounded-xl border border-white/5 bg-surface-800/40 p-5 flex flex-col items-center text-center gap-2">
        <ClipboardList className="w-6 h-6 text-slate-700" />
        <p className="text-xs text-slate-600">No order submitted yet</p>
      </div>
    )
  }

  const { symbol, side, type, quantity, price, stop_price } = lastOrderPayload
  const isBuy = side === 'BUY'

  const rows: [string, string][] = [
    ['Symbol', symbol],
    ['Side', side],
    ['Type', type],
    ['Quantity', String(quantity)],
    ...(price != null ? [['Price', `${price} USDT`] as [string, string]] : []),
    ...(stop_price != null ? [['Stop Price', `${stop_price} USDT`] as [string, string]] : []),
  ]

  return (
    <div
      className={`rounded-xl border p-4 animate-fade-in ${
        isBuy ? 'border-buy/20 bg-buy/5' : 'border-sell/20 bg-sell/5'
      }`}
    >
      <div className="flex flex-col gap-2">
        {rows.map(([label, value]) => (
          <div key={label} className="flex justify-between items-center">
            <span className="text-xs text-slate-500">{label}</span>
            <span
              className={`text-xs font-mono font-medium ${
                label === 'Side' ? (isBuy ? 'text-buy' : 'text-sell') : 'text-slate-200'
              }`}
            >
              {value}
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}
