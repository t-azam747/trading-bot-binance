/**
 * api/client.ts
 * Axios instance with interceptors for logging & error parsing.
 */
import axios, { AxiosError } from 'axios'

const BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

const client = axios.create({
    baseURL: BASE_URL,
    timeout: 30_000,
    headers: { 'Content-Type': 'application/json' },
})

// ── Request logger ────────────────────────────────────────────────────────────
client.interceptors.request.use(
    (config) => {
        console.log(`[API →] ${config.method?.toUpperCase()} ${config.url}`, config.data ?? '')
        return config
    },
    (err) => {
        console.error('[API request error]', err)
        return Promise.reject(err)
    }
)

// ── Response logger + error shaper ───────────────────────────────────────────
client.interceptors.response.use(
    (res) => {
        console.log(`[API ←] ${res.status} ${res.config.url}`, res.data)
        return res
    },
    (err: AxiosError<{ detail: string | { code: number; msg: string } }>) => {
        const detail = err.response?.data?.detail
        let message: string

        if (typeof detail === 'string') {
            message = detail
        } else if (detail && typeof detail === 'object' && 'msg' in detail) {
            message = `${detail.msg} (code: ${detail.code})`
        } else {
            message = err.message ?? 'Unknown error'
        }

        const shaped = new Error(message) as Error & { status?: number; detail?: unknown }
        shaped.status = err.response?.status
        shaped.detail = detail

        console.error('[API error]', shaped)
        return Promise.reject(shaped)
    }
)

export default client
