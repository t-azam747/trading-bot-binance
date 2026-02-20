"""
bot/validators.py
~~~~~~~~~~~~~~~~~
Input validation for all order parameters.

All functions raise :class:`ValueError` with a human-readable message on
invalid input so the CLI can catch and display a friendly error.
"""

from __future__ import annotations

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP"}
PRICE_REQUIRED_TYPES = {"LIMIT", "STOP"}
STOP_PRICE_REQUIRED_TYPES = {"STOP"}


def validate_symbol(symbol: str) -> str:
    """
    Validate the trading symbol.

    Args:
        symbol: Trading pair symbol (e.g. ``"BTCUSDT"``).

    Returns:
        Upper-cased, stripped symbol string.

    Raises:
        ValueError: If the symbol is empty or not a string.
    """
    if not isinstance(symbol, str) or not symbol.strip():
        raise ValueError(
            "Symbol must be a non-empty string (e.g. 'BTCUSDT')."
        )
    return symbol.strip().upper()


def validate_side(side: str) -> str:
    """
    Validate the order side.

    Args:
        side: Order direction — must be ``"BUY"`` or ``"SELL"``.

    Returns:
        Upper-cased side string.

    Raises:
        ValueError: If the side is not ``"BUY"`` or ``"SELL"``.
    """
    normalised = side.strip().upper()
    if normalised not in VALID_SIDES:
        raise ValueError(
            f"Side must be one of {sorted(VALID_SIDES)}; got '{side}'."
        )
    return normalised


def validate_order_type(order_type: str) -> str:
    """
    Validate the order type.

    Args:
        order_type: Order type — ``"MARKET"``, ``"LIMIT"``, or ``"STOP"``.

    Returns:
        Upper-cased order type string.

    Raises:
        ValueError: If the order type is not supported.
    """
    normalised = order_type.strip().upper()
    if normalised not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Order type must be one of {sorted(VALID_ORDER_TYPES)}; "
            f"got '{order_type}'."
        )
    return normalised


def validate_quantity(quantity: float | str) -> float:
    """
    Validate the order quantity.

    Args:
        quantity: Order size as a positive float (or numeric string).

    Returns:
        Validated quantity as a :class:`float`.

    Raises:
        ValueError: If the quantity is not a positive number.
    """
    try:
        qty = float(quantity)
    except (TypeError, ValueError):
        raise ValueError(
            f"Quantity must be a positive number; got '{quantity}'."
        )
    if qty <= 0:
        raise ValueError(
            f"Quantity must be greater than zero; got {qty}."
        )
    return qty


def validate_price(
    price: float | str | None, order_type: str
) -> float | None:
    """
    Validate the limit / stop-limit price.

    Args:
        price: Price value (required for LIMIT and STOP order types).
        order_type: The normalised order type string.

    Returns:
        Validated price as a :class:`float`, or ``None`` for MARKET orders.

    Raises:
        ValueError: If the price is missing for LIMIT/STOP, or is not positive.
    """
    if order_type in PRICE_REQUIRED_TYPES:
        if price is None:
            raise ValueError(
                f"--price is required for {order_type} orders."
            )
        try:
            p = float(price)
        except (TypeError, ValueError):
            raise ValueError(
                f"Price must be a positive number; got '{price}'."
            )
        if p <= 0:
            raise ValueError(
                f"Price must be greater than zero; got {p}."
            )
        return p
    return None


def validate_stop_price(
    stop_price: float | str | None, order_type: str
) -> float | None:
    """
    Validate the stop trigger price (STOP orders only).

    Args:
        stop_price: Stop-trigger price value (required for STOP orders).
        order_type: The normalised order type string.

    Returns:
        Validated stop price as a :class:`float`, or ``None`` for other types.

    Raises:
        ValueError: If the stop price is missing or not positive for STOP orders.
    """
    if order_type in STOP_PRICE_REQUIRED_TYPES:
        if stop_price is None:
            raise ValueError(
                "--stop-price is required for STOP orders."
            )
        try:
            sp = float(stop_price)
        except (TypeError, ValueError):
            raise ValueError(
                f"Stop price must be a positive number; got '{stop_price}'."
            )
        if sp <= 0:
            raise ValueError(
                f"Stop price must be greater than zero; got {sp}."
            )
        return sp
    return None


def validate_all(
    *,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float | str,
    price: float | str | None = None,
    stop_price: float | str | None = None,
) -> dict:
    """
    Run all validators and return a clean, normalised parameter dict.

    Args:
        symbol: Trading pair symbol.
        side: Order side (``"BUY"`` or ``"SELL"``).
        order_type: Order type (``"MARKET"``, ``"LIMIT"``, or ``"STOP"``).
        quantity: Order quantity (positive float).
        price: Limit / stop-limit price (required for LIMIT and STOP).
        stop_price: Stop trigger price (required for STOP).

    Returns:
        A dict with keys ``symbol``, ``side``, ``order_type``, ``quantity``,
        ``price``, ``stop_price`` — all validated and normalised.

    Raises:
        ValueError: On any validation failure.
    """
    norm_type = validate_order_type(order_type)
    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": norm_type,
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, norm_type),
        "stop_price": validate_stop_price(stop_price, norm_type),
    }
