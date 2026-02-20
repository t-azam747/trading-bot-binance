# Binance Futures Testnet Trading Bot

A clean, production-grade **Python CLI trading bot** for the **Binance Futures Testnet (USDT-M)**. Supports **MARKET**, **LIMIT**, and **STOP-LIMIT** orders with structured logging, input validation, and rich terminal output.

> **Bonus implemented:** ❗ Stop-Limit (`STOP`) order support.

---

## 📁 Project Structure

```
trading-bot-binance/
├── .env.example            ← Template for API credentials
└── trading_bot/
    ├── bot/
    │   ├── __init__.py
    │   ├── client.py       ← Binance REST client (HMAC-SHA256 signed)
    │   ├── logging_config.py
    │   ├── orders.py       ← MARKET / LIMIT / STOP order functions
    │   └── validators.py   ← Input validation
    ├── cli.py              ← Typer CLI entry point
    ├── requirements.txt
    └── bot.log             ← Created automatically on first run
```

---

## ⚙️ Setup

### 1. Clone and enter the project

```bash
git clone <repo-url>
cd trading-bot-binance
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r trading_bot/requirements.txt
```

### 4. Add API credentials

```bash
cp .env.example .env
# Edit .env and paste your Testnet keys
```

Your `.env` file should look like:

```env
BINANCE_API_KEY=abcdef1234567890...
BINANCE_API_SECRET=xyz9876543210...
```

---

## 🔑 Getting Binance Testnet API Keys

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with your GitHub account (no KYC required)
3. Navigate to **API Key** → click **Generate**
4. Copy the **API Key** and **Secret Key** into `.env`

> ⚠️ Testnet keys only work with `https://testnet.binancefuture.com` — they are separate from mainnet keys.

---

## 🚀 Running the Bot

All commands are run from inside `trading_bot/`:

```bash
cd trading_bot
```

### Show help

```bash
python cli.py --help
```

---

## 📌 CLI Usage Examples

### MARKET BUY

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### MARKET SELL

```bash
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.01
```

### LIMIT BUY

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 40000
```

### LIMIT SELL

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 99999
```

### STOP-LIMIT BUY *(bonus feature)*

```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --type STOP \
  --quantity 0.001 \
  --price 50000 \
  --stop-price 49000
```

> The order triggers when the market price reaches `--stop-price`, then places a limit order at `--price`.

---

## 📋 CLI Arguments Reference

| Argument        | Required          | Description                                |
|-----------------|-------------------|--------------------------------------------|
| `--symbol`      | Always            | Trading pair, e.g. `BTCUSDT`              |
| `--side`        | Always            | `BUY` or `SELL`                           |
| `--type`        | Always            | `MARKET`, `LIMIT`, or `STOP`              |
| `--quantity`    | Always            | Positive float                             |
| `--price`       | LIMIT / STOP only | Limit price per unit                      |
| `--stop-price`  | STOP only         | Market trigger price                       |

---

## 📄 Log File Example

A `bot.log` file is created automatically next to `cli.py`. Example output:

```
[2026-02-20 21:30:00] [INFO    ] [bot.logging_config] Logging initialised — file: .../bot.log
[2026-02-20 21:30:01] [INFO    ] [bot.client] BinanceClient initialised (base_url=https://testnet.binancefuture.com)
[2026-02-20 21:30:01] [INFO    ] [cli] CLI invoked | symbol=BTCUSDT side=BUY type=MARKET qty=0.001 price=None stop_price=None
[2026-02-20 21:30:01] [INFO    ] [bot.orders] MARKET order | BUY BTCUSDT qty=0.001000
[2026-02-20 21:30:01] [INFO    ] [bot.client] Placing order | symbol=BTCUSDT side=BUY type=MARKET qty=0.001
[2026-02-20 21:30:02] [DEBUG   ] [bot.client] → POST https://testnet.binancefuture.com/fapi/v1/order | params={...}
[2026-02-20 21:30:02] [DEBUG   ] [bot.client] ← POST ... | status=200 | body={"orderId":123456,...}
[2026-02-20 21:30:02] [INFO    ] [bot.orders] MARKET order accepted | orderId=123456 status=FILLED executedQty=0.001
```

---

## 🛡️ Error Handling

| Error type          | Behaviour                                        |
|---------------------|--------------------------------------------------|
| Bad CLI input       | Validation error panel shown, logged as ERROR    |
| Missing `--price`   | Helpful message: "required for LIMIT orders"     |
| Binance API error   | Code + message displayed, logged                 |
| Network failure     | Friendly message + logged, bot does not crash    |
| Unexpected exception| Stack trace in `bot.log`, friendly CLI message   |

---

## 📝 Assumptions

1. **USDT-M Futures only** — The bot targets the USDT-margined Futures Testnet (`/fapi/v1`).
2. **`timeInForce=GTC`** — LIMIT and STOP orders use Good-Till-Cancelled by default.
3. **No position management** — The bot places orders; it does not track open positions or PnL.
4. **Quantity precision** — Binance enforces step-size rules per symbol. If you receive a filter error, adjust quantity to the correct precision (e.g. `0.001` for BTCUSDT).
5. **Environment variables** — Credentials are never hard-coded; they are loaded from `.env` or the shell environment.
