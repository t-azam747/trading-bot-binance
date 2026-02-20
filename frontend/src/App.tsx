import React from 'react'
import { Header } from './components/Header'
import { OrderForm } from './components/OrderForm'
import { OrderSummary } from './components/OrderSummary'
import { ResponseBox } from './components/ResponseBox'
import { LogsViewer } from './components/LogsViewer'

const App: React.FC = () => {
  return (
    <div className="min-h-screen bg-surface-900 text-white flex flex-col">
      <Header />

      {/* ── Main grid ── */}
      <main className="flex-1 grid grid-cols-1 lg:grid-cols-2 gap-0 overflow-hidden">

        {/* ── Left: Order Form ── */}
        <section className="flex flex-col gap-4 p-6 border-r border-white/5 overflow-y-auto">
          <div>
            <h2 className="text-xs font-semibold text-slate-500 uppercase tracking-widest mb-4">
              Place Order
            </h2>
            <OrderForm />
          </div>

          <div>
            <h2 className="text-xs font-semibold text-slate-500 uppercase tracking-widest mb-3">
              Last Payload
            </h2>
            <OrderSummary />
          </div>
        </section>

        {/* ── Right: Response + Logs ── */}
        <section className="flex flex-col p-6 gap-5 overflow-hidden">
          <div>
            <h2 className="text-xs font-semibold text-slate-500 uppercase tracking-widest mb-3">
              Order Response
            </h2>
            <ResponseBox />
          </div>

          <div className="flex-1 flex flex-col min-h-0">
            <h2 className="text-xs font-semibold text-slate-500 uppercase tracking-widest mb-3">
              Live Logs
            </h2>
            <div className="flex-1 min-h-0">
              <LogsViewer />
            </div>
          </div>
        </section>
      </main>
    </div>
  )
}

export default App
