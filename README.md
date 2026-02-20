<div align="center">

# 🤖 Binance Futures Trading Bot

**A production-grade Python + React trading bot for the Binance Futures Testnet.**  
Place MARKET, LIMIT, and STOP-LIMIT orders via a sleek web dashboard or the command line.

[![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.129-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)](https://typescriptlang.org)
[![TailwindCSS](https://img.shields.io/badge/Tailwind-3-38BDF8?logo=tailwindcss&logoColor=white)](https://tailwindcss.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> ⚠️ **Testnet only** — This bot connects exclusively to `testnet.binancefuture.com`. No real money is involved.

</div>

---

## 📖 What Is This?

This project is a **full-stack Binance Futures trading bot** built for the **USDT-M Futures Testnet**. It lets you:

- Place real-time futures orders directly from a beautiful web dashboard
- Use the command line for scripting and quick trades
- Stream live bot logs in the browser — just like a terminal
- Extend cleanly thanks to a well-structured Python backend

It was built as a learning and prototyping tool for futures trading automation — no gambling with real funds.

---

## ✨ Features

### 🐍 Python Backend
- **MARKET orders** — instant execution at the best price
- **LIMIT orders** — set your price, wait for a fill
- **STOP-LIMIT orders** *(bonus)* — trigger-based entry/exit strategy
- HMAC-SHA256 signed requests to the Binance REST API
- Structured, timestamped logging (file + console) with log rotation
- Full input validation with friendly error messages
- CLI powered by **Typer** with rich terminal output

### 🌐 FastAPI REST Server
- `POST /order` — place any order type
- `GET /logs` — stream `bot.log` to the browser
- `GET /symbols` — list of 25 supported USDT-M Futures pairs
- `GET /health` — liveness probe
- Interactive API docs at `/docs` (Swagger UI)

### 🖥️ React Frontend Dashboard
- Dark, professional trading terminal UI
- Searchable symbol dropdown (BTCUSDT, ETHUSDT, and 23 more)
- BUY / SELL toggle with glow effects
- MARKET / LIMIT / STOP order type switcher
- Live form validation (React Hook Form + Zod)
- Order response panel — stat cards + collapsible raw JSON
- Live log viewer — color-coded by log level, auto-scrolling, pause/resume
- Backend health indicator in the header

---

## 🗂️ Project Structure

```
trading-bot-binance/
├── .env                         ← Your API keys (never commit this)
├── .env.example                 ← Template for .env
│
├── trading_bot/                 ← Python backend
│   ├── bot/
│   │   ├── client.py            ← Binance REST client (HMAC-signed)
│   │   ├── orders.py            ← MARKET / LIMIT / STOP logic
│   │   ├── validators.py        ← Input validation
│   │   └── logging_config.py   ← File + console logging
│   ├── server.py                ← FastAPI REST server
│   ├── cli.py                   ← Typer CLI
│   └── requirements.txt
│
└── frontend/                    ← React + Vite + TypeScript
    └── src/
        ├── components/          ← Header, OrderForm, ResponseBox, LogsViewer
        ├── api/                 ← Axios client + trading functions
        └── store/               ← Zustand state management
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+ (tested on 3.12)
- Node.js 18+ and npm
- A free [Binance Testnet](https://testnet.binancefuture.com) account (sign in with GitHub)

---

### Step 1 — Clone the repo

```bash
git clone https://github.com/your-username/trading-bot-binance.git
cd trading-bot-binance
```

### Step 2 — Get Testnet API Keys

1. Go to **[testnet.binancefuture.com](https://testnet.binancefuture.com)**
2. Sign in with **GitHub**
3. Navigate to **API Key → Generate**
4. Copy your **API Key** and **Secret Key**

### Step 3 — Configure credentials

```bash
cp .env.example .env
# Open .env and paste your keys:
#   BINANCE_API_KEY=your_key_here
#   BINANCE_API_SECRET=your_secret_here
```

### Step 4 — Start the backend

```bash
cd trading_bot
pip install -r requirements.txt
uvicorn server:app --reload --port 8000
```

> API docs available at **[http://localhost:8000/docs](http://localhost:8000/docs)**

### Step 5 — Start the frontend

```bash
cd frontend
npm install
npm run dev
# Open http://localhost:3000
```

---

## ⌨️ CLI Usage

You can also place orders directly from the terminal:

```bash
cd trading_bot

# Market BUY
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# Limit SELL
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500

# Stop-Limit BUY
python cli.py --symbol BTCUSDT --side BUY --type STOP \
  --quantity 0.001 --price 50000 --stop-price 49000
```

---

## 📄 Log Output Example

```
[2026-02-20 22:26:00] [INFO    ] [bot.client] BinanceClient initialised
[2026-02-20 22:26:01] [INFO    ] [bot.orders] MARKET order | BUY BTCUSDT qty=0.001000
[2026-02-20 22:26:02] [DEBUG   ] [bot.client] → POST /fapi/v1/order | params={...}
[2026-02-20 22:26:02] [DEBUG   ] [bot.client] ← POST | status=200
[2026-02-20 22:26:02] [INFO    ] [bot.orders] MARKET order accepted | orderId=123456 status=FILLED
```

Logs are written to `trading_bot/bot.log` (5 MB rotating, 3 backups).

---

## 🛡️ Error Handling

| Scenario | Behaviour |
|---|---|
| Missing API keys | Clear message in CLI and UI |
| Bad input (wrong side, qty ≤ 0) | Validation error before any API call |
| Binance 401 Unauthorized | Shows real HTTP error from Binance |
| Binance API error (negative code) | Code + message surfaced to UI |
| Network failure / timeout | Logged as ERROR, friendly message shown |

---

## 📦 Tech Stack

| Layer | Technology |
|---|---|
| Trading API | Binance Futures Testnet REST |
| Backend | Python 3.12, FastAPI, Uvicorn |
| CLI | Typer + Rich |
| HTTP Client | `requests` with HMAC-SHA256 signing |
| Frontend | React 18, Vite, TypeScript |
| Styling | TailwindCSS |
| State | Zustand |
| Forms | React Hook Form + Zod |
| API calls | Axios |

---

## 🤝 Contributing

Pull requests are welcome! Please open an issue first to discuss what you'd like to change.

---

## 📝 License

MIT © 2026
