"""
Thin wrapper around python-binance's Client, pinned to Binance Futures
Testnet (USDT-M). Keeping this isolated means the CLI/orders layer never
touches the SDK directly, and swapping SDKs or going to REST-only later
only requires changes here.
"""
import os

from binance import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from .logging_config import get_logger

logger = get_logger(__name__)

FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceFuturesTestnetClient:
    """Wraps binance.Client for USDT-M Futures Testnet order placement."""

    def __init__(self, api_key: str = None, api_secret: str = None):
        api_key = api_key or os.getenv("BINANCE_API_KEY")
        api_secret = api_secret or os.getenv("BINANCE_API_SECRET")

        if not api_key or not api_secret:
            raise RuntimeError(
                "Missing API credentials. Set BINANCE_API_KEY and "
                "BINANCE_API_SECRET as environment variables (or pass them "
                "explicitly)."
            )

        # python-binance exposes futures endpoints on the same Client;
        # pointing FUTURES_URL at the testnet routes all futures_* calls there.
        self.client = Client(api_key, api_secret)
        self.client.FUTURES_URL = FUTURES_TESTNET_BASE_URL + "/fapi"
        logger.info("Initialized Binance Futures Testnet client (base_url=%s)",
                    FUTURES_TESTNET_BASE_URL)

    def place_order(self, symbol: str, side: str, order_type: str,
                     quantity: float, price: float = None) -> dict:
        """
        Place a MARKET or LIMIT order on USDT-M Futures Testnet.

        Raises BinanceAPIException / BinanceRequestException on API-level
        failures, and generic Exception on unexpected/network errors -
        callers are expected to catch and handle these.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }
        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"  # Good-Til-Cancelled, standard default

        logger.info("Submitting order request: %s", params)

        try:
            response = self.client.futures_create_order(**params)
            logger.info("Order response: %s", response)
            return response
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("Binance API error while placing order: %s", exc)
            raise
        except Exception as exc:  # network issues, timeouts, etc.
            logger.error("Unexpected/network error while placing order: %s", exc)
            raise
