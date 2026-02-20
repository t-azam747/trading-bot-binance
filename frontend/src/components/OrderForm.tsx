import React, { useEffect, useRef, useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Loader2, TrendingDown, TrendingUp } from 'lucide-react'
import { fetchSymbols, placeOrder, type OrderPayload } from '../api/trading'
import { useUIStore } from '../store/uiStore'

// ── Validation schema ─────────────────────────────────────────────────────────
const schema = z
  .object({
    symbol: z.string().min(1, 'Symbol is required'),
    side: z.enum(['BUY', 'SELL']),
    type: z.enum(['MARKET', 'LIMIT', 'STOP']),
    quantity: z
      .number({ invalid_type_error: 'Enter a positive number' })
      .positive('Quantity must be > 0'),
    price: z.number().positive('Price must be > 0').nullable().optional(),
    stop_price: z.number().positive('Stop price must be > 0').nullable().optional(),
  })
  .superRefine((data, ctx) => {
    if ((data.type === 'LIMIT' || data.type === 'STOP') && !data.price) {
      ctx.addIssue({ code: 'custom', path: ['price'], message: 'Required for this order type' })
    }
    if (data.type === 'STOP' && !data.stop_price) {
      ctx.addIssue({ code: 'custom', path: ['stop_price'], message: 'Required for STOP orders' })
    }
  })

type FormValues = z.infer<typeof schema>

// ── Field label ───────────────────────────────────────────────────────────────
const Label: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <label className="block text-[11px] font-semibold text-slate-500 uppercase tracking-widest mb-1.5">
    {children}
  </label>
)

// ── Error message ─────────────────────────────────────────────────────────────
const Err: React.FC<{ msg?: string }> = ({ msg }) =>
  msg ? <p className="text-sell text-xs mt-1.5">{msg}</p> : null

// ── Main component ────────────────────────────────────────────────────────────
export const OrderForm: React.FC = () => {
  const [symbols, setSymbols] = useState<string[]>([])
  const [search, setSearch] = useState('')
  const [dropOpen, setDropOpen] = useState(false)
  const dropRef = useRef<HTMLDivElement>(null)

  const { loading, setLoading, setOrderResponse, setLastOrderPayload } = useUIStore()

  const {
    register,
    handleSubmit,
    watch,
    setValue,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { symbol: 'BTCUSDT', side: 'BUY', type: 'MARKET' },
  })

  const side = watch('side')
  const type = watch('type')
  const symbol = watch('symbol')

  // Load symbols on mount
  useEffect(() => {
    fetchSymbols()
      .then(setSymbols)
      .catch(() => setSymbols(['BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'SOLUSDT', 'XRPUSDT']))
  }, [])

  // Close dropdown on outside click
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (dropRef.current && !dropRef.current.contains(e.target as Node)) {
        setDropOpen(false)
        setSearch('')
      }
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  const filtered = symbols.filter((s) => s.toLowerCase().includes(search.toLowerCase()))

  const onSubmit = async (data: FormValues) => {
    const payload: OrderPayload = {
      symbol: data.symbol,
      side: data.side,
      type: data.type,
      quantity: data.quantity,
      ...(data.price != null ? { price: data.price } : {}),
      ...(data.stop_price != null ? { stop_price: data.stop_price } : {}),
    }
    setLastOrderPayload(payload)
    setLoading(true)
    setOrderResponse(null)
    try {
      const result = await placeOrder(payload)
      setOrderResponse({ success: true, data: result.data })
    } catch (err: unknown) {
      const e = err as Error
      setOrderResponse({ success: false, error: e.message })
    } finally {
      setLoading(false)
    }
  }

  const isBuy = side === 'BUY'

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col gap-5">

      {/* Symbol */}
      <div ref={dropRef} className="relative">
        <Label>Symbol</Label>
        <input
          type="text"
          className="input-base"
          placeholder="Search symbol…"
          value={dropOpen ? search : symbol}
          onFocus={() => { setDropOpen(true); setSearch('') }}
          onChange={(e) => setSearch(e.target.value)}
        />
        {dropOpen && filtered.length > 0 && (
          <div className="absolute z-50 top-full mt-1 left-0 right-0 bg-surface-700 border border-white/10 rounded-xl shadow-card overflow-y-auto max-h-48">
            {filtered.map((s) => (
              <button
                key={s}
                type="button"
                onMouseDown={() => { setValue('symbol', s); setDropOpen(false); setSearch('') }}
                className={`w-full text-left px-4 py-2.5 text-sm font-mono transition-colors
                  ${s === symbol ? 'text-brand bg-brand-dim' : 'text-slate-300 hover:bg-white/5'}`}
              >
                {s}
              </button>
            ))}
          </div>
        )}
        <Err msg={errors.symbol?.message} />
      </div>

      {/* Side */}
      <div>
        <Label>Side</Label>
        <div className="grid grid-cols-2 gap-2">
          {(['BUY', 'SELL'] as const).map((s) => (
            <button
              key={s}
              type="button"
              onClick={() => setValue('side', s)}
              className={`py-3 rounded-xl font-semibold text-sm flex items-center justify-center gap-2 transition-all duration-200
                ${side === s
                  ? s === 'BUY'
                    ? 'bg-buy text-surface-900 glow-buy'
                    : 'bg-sell text-white glow-sell'
                  : 'bg-surface-700 text-slate-500 border border-white/8 hover:border-white/15 hover:text-slate-300'
                }`}
            >
              {s === 'BUY' ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
              {s}
            </button>
          ))}
        </div>
      </div>

      {/* Order Type */}
      <div>
        <Label>Order Type</Label>
        <div className="grid grid-cols-3 gap-1 p-1 bg-surface-700 rounded-xl border border-white/5">
          {(['MARKET', 'LIMIT', 'STOP'] as const).map((t) => (
            <button
              key={t}
              type="button"
              onClick={() => setValue('type', t)}
              className={`py-2.5 rounded-lg text-sm font-medium transition-all duration-200
                ${type === t
                  ? 'bg-brand/15 text-brand border border-brand/25'
                  : 'text-slate-500 hover:text-slate-300'}`}
            >
              {t}
            </button>
          ))}
        </div>
      </div>

      {/* Quantity */}
      <div>
        <Label>Quantity</Label>
        <input
          type="number"
          step="any"
          placeholder="0.001"
          className="input-base"
          {...register('quantity', { valueAsNumber: true })}
        />
        <Err msg={errors.quantity?.message} />
      </div>

      {/* Limit / Stop-Limit Price */}
      {(type === 'LIMIT' || type === 'STOP') && (
        <div className="animate-fade-in">
          <Label>Limit Price (USDT)</Label>
          <input
            type="number"
            step="any"
            placeholder="99999.00"
            className="input-base"
            {...register('price', { valueAsNumber: true })}
          />
          <Err msg={errors.price?.message} />
        </div>
      )}

      {/* Stop Trigger Price */}
      {type === 'STOP' && (
        <div className="animate-fade-in">
          <Label>Stop Trigger Price (USDT)</Label>
          <input
            type="number"
            step="any"
            placeholder="49000.00"
            className="input-base"
            {...register('stop_price', { valueAsNumber: true })}
          />
          <Err msg={errors.stop_price?.message} />
        </div>
      )}

      {/* Submit */}
      <button
        type="submit"
        disabled={loading}
        className={`w-full py-4 rounded-xl font-semibold text-sm flex items-center justify-center gap-2
          transition-all duration-300 mt-1
          ${isBuy
            ? 'bg-buy hover:bg-buy/90 text-surface-900 glow-buy disabled:opacity-50 disabled:glow-none'
            : 'bg-sell hover:bg-sell/90 text-white glow-sell disabled:opacity-50 disabled:glow-none'
          } disabled:cursor-not-allowed`}
      >
        {loading
          ? <><Loader2 className="w-4 h-4 animate-spin" />Placing Order…</>
          : <>{isBuy ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
              Place {side} Order</>}
      </button>
    </form>
  )
}
