"""
bot/client.py
~~~~~~~~~~~~~
Binance Futures Testnet REST client.

Uses HMAC-SHA256 request signing (all signed endpoints require
``apiKey`` header + ``signature`` query/body parameter).

Base URL: https://testnet.binancefuture.com
"""

from __future__ import annotations

import hashlib
import hmac
import time
from typing import Any
from urllib.parse import urlencode

import requests

from .logging_config import get_logger

BASE_URL = "https://testnet.binancefuture.com"
RECV_WINDOW = 5000  # milliseconds

logger = get_logger(__name__)


class BinanceAPIError(Exception):
    """Raised when Binance returns a non-zero error code in the response body."""

    def __init__(self, code: int, msg: str) -> None:
        self.code = code
        self.msg = msg
        super().__init__(f"Binance API error {code}: {msg}")


class BinanceClient:
    """
    Thin wrapper around the Binance Futures Testnet REST API.

    Args:
        api_key: Binance Testnet API key.
        api_secret: Binance Testnet API secret.
        timeout: Request timeout in seconds (default: 10).
    """

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        timeout: int = 10,
    ) -> None:
        if not api_key or not api_secret:
            raise ValueError(
                "Both api_key and api_secret must be non-empty strings."
            )
        self._api_key = api_key
        self._api_secret = api_secret.encode()
        self._timeout = timeout
        self._session = requests.Session()
        self._session.headers.update(
            {
                "X-MBX-APIKEY": self._api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )
        logger.info("BinanceClient initialised (base_url=%s)", BASE_URL)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _sign(self, query_string: str) -> str:
        """
        Generate an HMAC-SHA256 signature for the given query string.

        Args:
            query_string: URL-encoded parameter string to sign.

        Returns:
            Hex-digest signature string.
        """
        return hmac.new(
            self._api_secret,
            query_string.encode(),
            hashlib.sha256,
        ).hexdigest()

    @staticmethod
    def _timestamp() -> int:
        """Return the current UTC timestamp in milliseconds."""
        return int(time.time() * 1000)

    def _request(
        self,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
        signed: bool = False,
    ) -> dict:
        """
        Execute an HTTP request against the Binance Futures Testnet.

        Args:
            method: HTTP method (``"GET"`` or ``"POST"``).
            endpoint: API path (e.g. ``"/fapi/v1/order"``).
            params: Request parameters as a dict.
            signed: Whether to attach a timestamp + HMAC signature.

        Returns:
            Parsed JSON response as a dict.

        Raises:
            BinanceAPIError: On Binance-level errors (non-zero ``code``).
            requests.HTTPError: On 4xx / 5xx HTTP responses.
            requests.ConnectionError: On network connectivity failures.
            requests.Timeout: When the request exceeds the timeout.
        """
        url = BASE_URL + endpoint
        params = params or {}

        if signed:
            params["timestamp"] = self._timestamp()
            params["recvWindow"] = RECV_WINDOW
            query_string = urlencode(params)
            params["signature"] = self._sign(query_string)

        logger.debug(
            "→ %s %s | params=%s",
            method.upper(),
            url,
            {k: v for k, v in params.items() if k != "signature"},
        )

        try:
            if method.upper() == "GET":
                response = self._session.get(
                    url, params=params, timeout=self._timeout
                )
            else:
                response = self._session.post(
                    url, data=params, timeout=self._timeout
                )

            logger.debug(
                "← %s %s | status=%d | body=%.500s",
                method.upper(),
                url,
                response.status_code,
                response.text,
            )

            response.raise_for_status()

        except requests.ConnectionError as exc:
            logger.error("Network connectivity failure: %s", exc)
            raise
        except requests.Timeout as exc:
            logger.error("Request timed out after %ds: %s", self._timeout, exc)
            raise
        except requests.HTTPError as exc:
            logger.error(
                "HTTP error %d for %s: %s",
                response.status_code,
                url,
                response.text,
            )
            raise

        data: dict = response.json()

        # Binance encodes errors as {"code": <negative int>, "msg": "..."}
        if isinstance(data, dict) and data.get("code", 0) < 0:
            raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

        return data

    # ------------------------------------------------------------------
    # Public API methods
    # ------------------------------------------------------------------

    def get_server_time(self) -> int:
        """
        Fetch the Binance server time.

        Returns:
            Server timestamp in milliseconds.
        """
        data = self._request("GET", "/fapi/v1/time")
        return data["serverTime"]

    def get_exchange_info(self) -> dict:
        """
        Fetch exchange info including trading rules and symbol metadata.

        Returns:
            Full exchange info dict from Binance.
        """
        return self._request("GET", "/fapi/v1/exchangeInfo")

    def new_order(self, params: dict[str, Any]) -> dict:
        """
        Place a new futures order on the Testnet.

        Args:
            params: Order parameters as required by the Binance Futures API.
                    Common keys: ``symbol``, ``side``, ``type``, ``quantity``,
                    ``price``, ``stopPrice``, ``timeInForce``.

        Returns:
            Order response dict from Binance (contains ``orderId``, ``status``,
            ``executedQty``, ``avgPrice``, etc.).

        Raises:
            BinanceAPIError: If Binance rejects the order.
        """
        logger.info(
            "Placing order | symbol=%s side=%s type=%s qty=%s",
            params.get("symbol"),
            params.get("side"),
            params.get("type"),
            params.get("quantity"),
        )
        return self._request("POST", "/fapi/v1/order", params=params, signed=True)
