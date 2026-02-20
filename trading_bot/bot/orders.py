"""
bot/orders.py
~~~~~~~~~~~~~
High-level order placement functions.

Each function:
  1. Validates its inputs.
  2. Builds the Binance Futures API payload.
  3. Delegates to :class:`~bot.client.BinanceClient`.
  4. Logs the outcome.
  5. Returns the raw Binance response dict.
"""

from __future__ import annotations

from typing import Any

from .client import BinanceClient
from .logging_config import get_logger
from .validators import validate_all

logger = get_logger(__name__)


def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float | str,
) -> dict[str, Any]:
    """
    Place a MARKET order on Binance Futures Testnet.

    A market order executes immediately at the best available price.

    Args:
        client: Authenticated :class:`BinanceClient` instance.
        symbol: Trading pair (e.g. ``"BTCUSDT"``).
        side: ``"BUY"`` or ``"SELL"``.
        quantity: Number of contracts / coins.

    Returns:
        Binance order response dict.

    Raises:
        ValueError: On invalid input parameters.
        ~bot.client.BinanceAPIError: On Binance-level rejection.
        requests.RequestException: On network-level failures.

    Example::

        response = place_market_order(client, "BTCUSDT", "BUY", 0.001)
    """
    params = validate_all(
        symbol=symbol,
        side=side,
        order_type="MARKET",
        quantity=quantity,
    )

    payload: dict[str, Any] = {
        "symbol": params["symbol"],
        "side": params["side"],
        "type": "MARKET",
        "quantity": params["quantity"],
    }

    logger.info(
        "MARKET order | %s %s qty=%.6f",
        params["side"],
        params["symbol"],
        params["quantity"],
    )

    response = client.new_order(payload)
    logger.info(
        "MARKET order accepted | orderId=%s status=%s executedQty=%s",
        response.get("orderId"),
        response.get("status"),
        response.get("executedQty"),
    )
    return response


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float | str,
    price: float | str,
) -> dict[str, Any]:
    """
    Place a LIMIT order on Binance Futures Testnet.

    A limit order rests in the order book until filled at *price* or better.
    Uses ``timeInForce=GTC`` (Good-Till-Cancelled) by default.

    Args:
        client: Authenticated :class:`BinanceClient` instance.
        symbol: Trading pair (e.g. ``"BTCUSDT"``).
        side: ``"BUY"`` or ``"SELL"``.
        quantity: Number of contracts / coins.
        price: Limit price per unit.

    Returns:
        Binance order response dict.

    Raises:
        ValueError: On invalid input parameters.
        ~bot.client.BinanceAPIError: On Binance-level rejection.
        requests.RequestException: On network-level failures.

    Example::

        response = place_limit_order(client, "BTCUSDT", "SELL", 0.001, 99999)
    """
    params = validate_all(
        symbol=symbol,
        side=side,
        order_type="LIMIT",
        quantity=quantity,
        price=price,
    )

    payload: dict[str, Any] = {
        "symbol": params["symbol"],
        "side": params["side"],
        "type": "LIMIT",
        "timeInForce": "GTC",
        "quantity": params["quantity"],
        "price": params["price"],
    }

    logger.info(
        "LIMIT order | %s %s qty=%.6f @ price=%.4f",
        params["side"],
        params["symbol"],
        params["quantity"],
        params["price"],
    )

    response = client.new_order(payload)
    logger.info(
        "LIMIT order accepted | orderId=%s status=%s executedQty=%s",
        response.get("orderId"),
        response.get("status"),
        response.get("executedQty"),
    )
    return response


def place_stop_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float | str,
    price: float | str,
    stop_price: float | str,
) -> dict[str, Any]:
    """
    Place a STOP (Stop-Limit) order on Binance Futures Testnet.

    The order is triggered when the market reaches *stop_price*, then a
    limit order is placed at *price*.  Uses ``timeInForce=GTC``.

    Args:
        client: Authenticated :class:`BinanceClient` instance.
        symbol: Trading pair (e.g. ``"BTCUSDT"``).
        side: ``"BUY"`` or ``"SELL"``.
        quantity: Number of contracts / coins.
        price: Limit price to use after the stop is triggered.
        stop_price: Price that triggers the stop.

    Returns:
        Binance order response dict.

    Raises:
        ValueError: On invalid input parameters.
        ~bot.client.BinanceAPIError: On Binance-level rejection.
        requests.RequestException: On network-level failures.

    Example::

        response = place_stop_limit_order(
            client, "BTCUSDT", "BUY", 0.001, price=50000, stop_price=49000
        )
    """
    params = validate_all(
        symbol=symbol,
        side=side,
        order_type="STOP",
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )

    payload: dict[str, Any] = {
        "symbol": params["symbol"],
        "side": params["side"],
        "type": "STOP",
        "timeInForce": "GTC",
        "quantity": params["quantity"],
        "price": params["price"],
        "stopPrice": params["stop_price"],
    }

    logger.info(
        "STOP-LIMIT order | %s %s qty=%.6f stopPrice=%.4f limitPrice=%.4f",
        params["side"],
        params["symbol"],
        params["quantity"],
        params["stop_price"],
        params["price"],
    )

    response = client.new_order(payload)
    logger.info(
        "STOP-LIMIT order accepted | orderId=%s status=%s executedQty=%s",
        response.get("orderId"),
        response.get("status"),
        response.get("executedQty"),
    )
    return response
