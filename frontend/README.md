# Binance Futures Bot — Frontend

A **React 18 + Vite + TypeScript + TailwindCSS** trading dashboard for the Binance Futures Testnet bot.

---

## 🚀 Quick Start

### 1. Install dependencies

```bash
cd frontend
npm install
```

### 2. Configure backend URL

```bash
cp .env.example .env
# .env already defaults to http://localhost:8000
```

### 3. Start the backend server

```bash
# In trading_bot/ directory:
pip install -r requirements.txt
uvicorn server:app --reload --port 8000
```

### 4. Start the frontend dev server

```bash
# In frontend/ directory:
npm run dev
# Open http://localhost:3000
```

---

## 🏗️ Build for Production

```bash
npm run build    # outputs to frontend/dist/
npm run preview  # preview the production build
```

---

## 🌐 Environment Variables

| Variable | Default | Description |
|---|---|---|
| `VITE_API_URL` | `http://localhost:8000` | FastAPI backend base URL |

---

## 📁 Project Structure

```
frontend/
├── index.html
├── vite.config.ts
├── tailwind.config.js
├── src/
│   ├── main.tsx              Entry point
│   ├── App.tsx               Two-column layout
│   ├── styles/globals.css    Tailwind + custom utilities
│   ├── api/
│   │   ├── client.ts         Axios with interceptors
│   │   └── trading.ts        placeOrder, fetchLogs, fetchSymbols, checkHealth
│   ├── store/uiStore.ts      Zustand state (loading, response, logs)
│   └── components/
│       ├── Header.tsx         Logo + health indicator
│       ├── OrderForm.tsx      RHF + Zod form
│       ├── OrderSummary.tsx   Last payload preview
│       ├── ResponseBox.tsx    Order response / error display
│       └── LogsViewer.tsx     Terminal-style log viewer
```

---

## 📌 API Endpoints Used

| Method | Path | Description |
|--------|------|-------------|
| `GET`  | `/health` | Liveness probe |
| `GET`  | `/symbols` | List of trading pairs |
| `POST` | `/order` | Place MARKET / LIMIT / STOP order |
| `GET`  | `/logs?lines=150` | Tail bot.log |

---

## 💡 Example Order Flows

### MARKET BUY
Fill in: Symbol=`BTCUSDT`, Side=`BUY`, Type=`MARKET`, Quantity=`0.001` → Place Order

### LIMIT SELL
Fill in: Symbol=`ETHUSDT`, Side=`SELL`, Type=`LIMIT`, Quantity=`0.01`, Price=`3500` → Place Order

### STOP-LIMIT BUY
Fill in: Symbol=`BTCUSDT`, Side=`BUY`, Type=`STOP`, Quantity=`0.001`, Limit Price=`50000`, Stop Trigger=`49000` → Place Order

---

## 🎨 Design

- **Theme**: Dark trading terminal (`#070b14` base)
- **Buy color**: `#00d4a4` (teal-green)
- **Sell color**: `#ff4466` (vivid red)
- **Accent**: `#4f77ff` (indigo)
- **Fonts**: Inter (UI) + JetBrains Mono (prices, logs)
