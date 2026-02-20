/**
 * api/trading.ts
 * Typed wrappers around the FastAPI backend endpoints.
 */
import client from './client'

// ── Types ─────────────────────────────────────────────────────────────────────

export interface OrderPayload {
    symbol: string
    side: 'BUY' | 'SELL'
    type: 'MARKET' | 'LIMIT' | 'STOP'
    quantity: number
    price?: number
    stop_price?: number
}

export interface BinanceOrderData {
    orderId: number | string
    clientOrderId: string
    symbol: string
    side: string
    type: string
    status: string
    origQty: string
    executedQty: string
    avgPrice: string
    price: string
    [key: string]: unknown
}

export interface OrderResult {
    success: boolean
    data: BinanceOrderData
}

// ── API calls ─────────────────────────────────────────────────────────────────

/** Place a futures order on the Binance Testnet. */
export const placeOrder = async (payload: OrderPayload): Promise<OrderResult> => {
    const res = await client.post<OrderResult>('/order', payload)
    return res.data
}

/** Fetch the last *lines* entries from bot.log. */
export const fetchLogs = async (lines = 150): Promise<string[]> => {
    const res = await client.get<{ logs: string[] }>('/logs', { params: { lines } })
    return res.data.logs
}

/** Fetch the list of supported trading symbols. */
export const fetchSymbols = async (): Promise<string[]> => {
    const res = await client.get<{ symbols: string[] }>('/symbols')
    return res.data.symbols
}

/** Ping the backend health endpoint. */
export const checkHealth = async (): Promise<boolean> => {
    try {
        await client.get('/health')
        return true
    } catch {
        return false
    }
}
