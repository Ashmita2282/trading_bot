"""
Order placement orchestration: takes validated CLI input, calls the client,
and formats results for display. Kept separate from cli.py so this logic
is reusable (e.g., from tests or a future UI) without argparse involved.
"""
from binance.exceptions import BinanceAPIException, BinanceRequestException

from .client import BinanceFuturesTestnetClient
from .logging_config import get_logger

logger = get_logger(__name__)


def print_order_summary(order_args: dict) -> None:
    print("\n=== Order Request Summary ===")
    print(f"Symbol:   {order_args['symbol']}")
    print(f"Side:     {order_args['side']}")
    print(f"Type:     {order_args['order_type']}")
    print(f"Quantity: {order_args['quantity']}")
    if order_args["order_type"] == "LIMIT":
        print(f"Price:    {order_args['price']}")
    print("==============================\n")


def print_order_response(response: dict) -> None:
    print("=== Order Response ===")
    print(f"Order ID:     {response.get('orderId')}")
    print(f"Status:       {response.get('status')}")
    print(f"Executed Qty: {response.get('executedQty')}")
    avg_price = response.get("avgPrice")
    if avg_price is not None:
        print(f"Avg Price:    {avg_price}")
    print("=======================\n")


def execute_order(order_args: dict, client: BinanceFuturesTestnetClient = None) -> bool:
    """
    Places the order and prints a clear success/failure message.
    Returns True on success, False on failure (never raises to the caller).
    """
    print_order_summary(order_args)

    try:
        client = client or BinanceFuturesTestnetClient()
        response = client.place_order(
            symbol=order_args["symbol"],
            side=order_args["side"],
            order_type=order_args["order_type"],
            quantity=order_args["quantity"],
            price=order_args["price"],
        )
        print_order_response(response)
        print("✅ Order placed successfully.")
        return True

    except (BinanceAPIException, BinanceRequestException) as exc:
        logger.error("Order failed (API error): %s", exc)
        print(f"❌ Order failed: Binance API error - {exc}")
        return False

    except RuntimeError as exc:
        # Missing credentials, config issues, etc.
        logger.error("Order failed (config error): %s", exc)
        print(f"❌ Order failed: {exc}")
        return False

    except Exception as exc:
        logger.error("Order failed (unexpected/network error): %s", exc)
        print(f"❌ Order failed: unexpected error - {exc}")
        return False
