/**
 * store/uiStore.ts
 * Zustand store for shared UI state across all components.
 */
import { create } from 'zustand'
import type { BinanceOrderData, OrderPayload } from '../api/trading'

export interface OrderResponse {
    success: boolean
    data?: Partial<BinanceOrderData>
    error?: string
}

interface UIState {
    loading: boolean
    orderResponse: OrderResponse | null
    logs: string[]
    lastOrderPayload: OrderPayload | null

    setLoading: (v: boolean) => void
    setOrderResponse: (v: OrderResponse | null) => void
    setLogs: (v: string[]) => void
    setLastOrderPayload: (v: OrderPayload | null) => void
    reset: () => void
}

export const useUIStore = create<UIState>((set) => ({
    loading: false,
    orderResponse: null,
    logs: [],
    lastOrderPayload: null,

    setLoading: (loading) => set({ loading }),
    setOrderResponse: (orderResponse) => set({ orderResponse }),
    setLogs: (logs) => set({ logs }),
    setLastOrderPayload: (lastOrderPayload) => set({ lastOrderPayload }),
    reset: () =>
        set({ loading: false, orderResponse: null, logs: [], lastOrderPayload: null }),
}))
