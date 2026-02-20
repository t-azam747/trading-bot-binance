"""
server.py
~~~~~~~~~
FastAPI REST server that exposes the trading bot as HTTP endpoints.

Endpoints:
  GET  /health          Liveness probe
  GET  /symbols         List of supported USDT-M Futures symbols
  POST /order           Place MARKET, LIMIT, or STOP order
  GET  /logs?lines=100  Tail bot.log

Run:
  uvicorn server:app --reload --port 8000
"""

from __future__ import annotations

import os
from typing import Optional

import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from bot.client import BinanceAPIError, BinanceClient
from bot.logging_config import LOG_FILE, get_logger
from bot.orders import (
    place_limit_order,
    place_market_order,
    place_stop_limit_order,
)

load_dotenv()
logger = get_logger(__name__)

# ── App ──────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="Binance Futures Bot API",
    description="REST wrapper for the Binance Futures Testnet trading bot.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Symbols ───────────────────────────────────────────────────────────────────

SYMBOLS = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT",
    "ADAUSDT", "DOGEUSDT", "AVAXUSDT", "DOTUSDT", "LTCUSDT",
    "LINKUSDT", "MATICUSDT", "UNIUSDT", "ATOMUSDT", "FILUSDT",
    "NEARUSDT", "APTUSDT", "ARBUSDT", "OPUSDT", "INJUSDT",
    "SUIUSDT", "SEIUSDT", "TIAUSDT", "ORDIUSDT", "WLDUSDT",
]

# ── Schemas ───────────────────────────────────────────────────────────────────


class OrderRequest(BaseModel):
    """Request body for POST /order."""

    symbol: str = Field(..., example="BTCUSDT")
    side: str = Field(..., example="BUY")
    type: str = Field(..., example="MARKET")
    quantity: float = Field(..., gt=0, example=0.001)
    price: Optional[float] = Field(None, gt=0, example=99999.0)
    stop_price: Optional[float] = Field(None, gt=0, example=49000.0)


# ── Helpers ───────────────────────────────────────────────────────────────────


def _get_client() -> BinanceClient:
    """Load credentials from env and return a BinanceClient."""
    api_key = os.getenv("BINANCE_API_KEY", "")
    api_secret = os.getenv("BINANCE_API_SECRET", "")
    if not api_key or not api_secret:
        raise HTTPException(
            status_code=500,
            detail="Server missing BINANCE_API_KEY / BINANCE_API_SECRET.",
        )
    return BinanceClient(api_key=api_key, api_secret=api_secret)


# ── Routes ────────────────────────────────────────────────────────────────────


@app.get("/health", tags=["Meta"])
def health():
    """Liveness probe."""
    return {"status": "ok"}


@app.get("/symbols", tags=["Meta"])
def get_symbols():
    """Return supported trading symbols."""
    return {"symbols": SYMBOLS}


@app.post("/order", tags=["Trading"])
def place_order(req: OrderRequest):
    """
    Place a futures order on Binance Testnet.

    - **MARKET**: no price required
    - **LIMIT**: price required
    - **STOP**: price + stop_price required
    """
    logger.info(
        "API /order | %s %s %s qty=%s price=%s stop=%s",
        req.side, req.symbol, req.type, req.quantity, req.price, req.stop_price,
    )
    try:
        client = _get_client()
        ot = req.type.strip().upper()

        if ot == "MARKET":
            resp = place_market_order(client, req.symbol, req.side, req.quantity)
        elif ot == "LIMIT":
            resp = place_limit_order(client, req.symbol, req.side, req.quantity, req.price)
        elif ot == "STOP":
            resp = place_stop_limit_order(
                client, req.symbol, req.side, req.quantity, req.price, req.stop_price
            )
        else:
            raise HTTPException(
                status_code=422,
                detail=f"Unsupported order type '{req.type}'. Use MARKET, LIMIT, or STOP.",
            )

        return {"success": True, "data": resp}

    except ValueError as exc:
        logger.warning("Validation error: %s", exc)
        raise HTTPException(status_code=422, detail=str(exc))
    except BinanceAPIError as exc:
        logger.error("BinanceAPIError code=%s msg=%s", exc.code, exc.msg)
        raise HTTPException(status_code=400, detail={"code": exc.code, "msg": exc.msg})
    except requests.HTTPError as exc:
        # Surface real HTTP errors from Binance (e.g. 401 Unauthorized)
        status = exc.response.status_code if exc.response is not None else 502
        body = exc.response.text if exc.response is not None else str(exc)
        logger.error("HTTP %d from Binance: %s", status, body)
        raise HTTPException(status_code=status, detail=f"Binance returned HTTP {status}: {body}")
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Unexpected error in POST /order")
        raise HTTPException(status_code=500, detail=f"Internal error: {exc}")


@app.get("/logs", tags=["Meta"])
def get_logs(lines: int = Query(100, ge=1, le=1000)):
    """Return the last *lines* entries from bot.log."""
    try:
        with open(LOG_FILE, encoding="utf-8") as fh:
            content = fh.readlines()
        return {"logs": [l.rstrip() for l in content[-lines:]]}
    except FileNotFoundError:
        return {"logs": []}
    except Exception as exc:
        logger.error("Error reading log file: %s", exc)
        return {"logs": [f"[ERROR] Could not read logs: {exc}"]}
