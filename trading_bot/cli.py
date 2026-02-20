"""
cli.py
~~~~~~
Typer-powered CLI for the Binance Futures Testnet trading bot.

Usage examples
--------------
# MARKET BUY
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# LIMIT SELL
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 99999

# STOP-LIMIT BUY (bonus feature)
python cli.py --symbol BTCUSDT --side BUY --type STOP --quantity 0.001 \\
    --price 50000 --stop-price 49000
"""

from __future__ import annotations

import os
import sys
from typing import Optional

import typer
from dotenv import load_dotenv
from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from bot.client import BinanceAPIError, BinanceClient
from bot.logging_config import get_logger, setup_logging
from bot.orders import (
    place_limit_order,
    place_market_order,
    place_stop_limit_order,
)

# ──────────────────────────────────────────────
# Initialisation
# ──────────────────────────────────────────────
load_dotenv()
setup_logging()
logger = get_logger(__name__)
console = Console()
app = typer.Typer(
    add_completion=False,
    help="Binance Futures Testnet trading bot — MARKET, LIMIT, and STOP orders.",
)

# ──────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────

SIDE_COLOURS = {"BUY": "green", "SELL": "red"}
TYPE_LABELS = {
    "MARKET": "🔵 MARKET",
    "LIMIT": "🟡 LIMIT",
    "STOP": "🔴 STOP-LIMIT",
}


def _load_credentials() -> tuple[str, str]:
    """
    Load API key / secret from environment variables or ``.env`` file.

    Returns:
        Tuple of (api_key, api_secret).

    Raises:
        SystemExit: If credentials are missing.
    """
    api_key = os.getenv("BINANCE_API_KEY", "")
    api_secret = os.getenv("BINANCE_API_SECRET", "")
    if not api_key or not api_secret:
        console.print(
            Panel(
                "[bold red]Missing API credentials.[/bold red]\n\n"
                "Please set [yellow]BINANCE_API_KEY[/yellow] and "
                "[yellow]BINANCE_API_SECRET[/yellow] in your "
                "[cyan].env[/cyan] file or shell environment.",
                title="⛔ Configuration Error",
                border_style="red",
            )
        )
        logger.error("Missing BINANCE_API_KEY or BINANCE_API_SECRET.")
        raise typer.Exit(code=1)
    return api_key, api_secret


def _print_order_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
    stop_price: Optional[float],
) -> None:
    """Print a rich panel summarising the order before placement."""
    colour = SIDE_COLOURS.get(side.upper(), "white")
    type_label = TYPE_LABELS.get(order_type.upper(), order_type)

    lines = [
        f"  Symbol   : [bold cyan]{symbol}[/bold cyan]",
        f"  Side     : [bold {colour}]{side}[/bold {colour}]",
        f"  Type     : {type_label}",
        f"  Quantity : [bold]{quantity}[/bold]",
    ]
    if price is not None:
        lines.append(f"  Price    : [bold yellow]{price}[/bold yellow] USDT")
    if stop_price is not None:
        lines.append(
            f"  Stop     : [bold magenta]{stop_price}[/bold magenta] USDT"
        )

    console.print(
        Panel(
            "\n".join(lines),
            title="📋 Order Summary",
            border_style="blue",
        )
    )


def _print_order_response(response: dict) -> None:
    """Print a rich table with the Binance order response details."""
    table = Table(
        title="✅ Order Accepted",
        box=box.ROUNDED,
        border_style="green",
        highlight=True,
    )
    table.add_column("Field", style="bold cyan", no_wrap=True)
    table.add_column("Value", style="bold white")

    fields = [
        ("Order ID", str(response.get("orderId", "N/A"))),
        ("Symbol", response.get("symbol", "N/A")),
        ("Side", response.get("side", "N/A")),
        ("Type", response.get("type", "N/A")),
        ("Status", response.get("status", "N/A")),
        ("Orig Qty", response.get("origQty", "N/A")),
        ("Executed Qty", response.get("executedQty", "N/A")),
        ("Avg Price", response.get("avgPrice", "N/A")),
        ("Client Order ID", response.get("clientOrderId", "N/A")),
    ]
    for field, value in fields:
        table.add_row(field, value)

    console.print(table)


# ──────────────────────────────────────────────
# Main CLI command
# ──────────────────────────────────────────────

@app.command()
def trade(
    symbol: str = typer.Option(
        ...,
        "--symbol",
        "-s",
        help="Trading pair symbol, e.g. BTCUSDT.",
        show_default=False,
    ),
    side: str = typer.Option(
        ...,
        "--side",
        help="Order side: BUY or SELL.",
        show_default=False,
    ),
    order_type: str = typer.Option(
        ...,
        "--type",
        "-t",
        help="Order type: MARKET, LIMIT, or STOP.",
        show_default=False,
    ),
    quantity: float = typer.Option(
        ...,
        "--quantity",
        "-q",
        help="Order quantity (positive number).",
        show_default=False,
    ),
    price: Optional[float] = typer.Option(
        None,
        "--price",
        "-p",
        help="Limit price (required for LIMIT and STOP orders).",
    ),
    stop_price: Optional[float] = typer.Option(
        None,
        "--stop-price",
        help="Stop trigger price (required for STOP orders).",
    ),
) -> None:
    """
    Place a futures order on the Binance Testnet.

    Supported order types: MARKET, LIMIT, STOP (Stop-Limit).
    """
    logger.info(
        "CLI invoked | symbol=%s side=%s type=%s qty=%s price=%s stop_price=%s",
        symbol, side, order_type, quantity, price, stop_price,
    )

    # ── 1. Load credentials ──────────────────────────────────────────
    api_key, api_secret = _load_credentials()

    # ── 2. Preview ───────────────────────────────────────────────────
    _print_order_summary(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )

    # ── 3. Confirm ───────────────────────────────────────────────────
    confirmed = typer.confirm("Proceed with this order?", default=True)
    if not confirmed:
        console.print("[yellow]Order cancelled by user.[/yellow]")
        logger.info("Order cancelled by user at confirmation prompt.")
        raise typer.Exit(code=0)

    # ── 4. Place order ───────────────────────────────────────────────
    try:
        client = BinanceClient(api_key=api_key, api_secret=api_secret)
        ot = order_type.strip().upper()

        with console.status("[bold green]Sending order to Binance…[/bold green]"):
            if ot == "MARKET":
                response = place_market_order(
                    client=client,
                    symbol=symbol,
                    side=side,
                    quantity=quantity,
                )
            elif ot == "LIMIT":
                response = place_limit_order(
                    client=client,
                    symbol=symbol,
                    side=side,
                    quantity=quantity,
                    price=price,  # type: ignore[arg-type]
                )
            elif ot == "STOP":
                response = place_stop_limit_order(
                    client=client,
                    symbol=symbol,
                    side=side,
                    quantity=quantity,
                    price=price,          # type: ignore[arg-type]
                    stop_price=stop_price,  # type: ignore[arg-type]
                )
            else:
                raise ValueError(
                    f"Unsupported order type '{order_type}'. "
                    "Use MARKET, LIMIT, or STOP."
                )

    except ValueError as exc:
        console.print(
            Panel(
                f"[bold red]{exc}[/bold red]",
                title="⚠️  Validation Error",
                border_style="yellow",
            )
        )
        logger.error("Validation error: %s", exc)
        raise typer.Exit(code=1)

    except BinanceAPIError as exc:
        console.print(
            Panel(
                f"[bold red]Binance rejected the order.[/bold red]\n\n"
                f"Code : {exc.code}\n"
                f"Msg  : {exc.msg}",
                title="❌ API Error",
                border_style="red",
            )
        )
        logger.error("BinanceAPIError code=%s msg=%s", exc.code, exc.msg)
        raise typer.Exit(code=1)

    except Exception as exc:  # noqa: BLE001
        console.print(
            Panel(
                f"[bold red]Unexpected error:[/bold red] {exc}",
                title="💥 Unexpected Error",
                border_style="red",
            )
        )
        logger.exception("Unexpected exception while placing order.")
        raise typer.Exit(code=1)

    # ── 5. Display result ────────────────────────────────────────────
    _print_order_response(response)
    console.print(
        "\n[bold green]✔ Order placed successfully![/bold green]"
    )


# ──────────────────────────────────────────────
# Entry point
# ──────────────────────────────────────────────

if __name__ == "__main__":
    app()
