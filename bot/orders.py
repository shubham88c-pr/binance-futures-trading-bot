"""
orders.py — Order place karne ka logic.

Client aur CLI ke beech ka bridge hai ye file.
"""

import time

from bot.client import BinanceClient, BinanceAPIError, NetworkError
from bot.logging_config import setup_logger

logger = setup_logger()


def place_order(client: BinanceClient, validated_inputs: dict) -> dict:
    """
    Validated inputs lekar order place karta hai.

    Args:
        client: BinanceClient object
        validated_inputs: validators.py se aaya hua clean dict

    Returns:
        Binance response dict

    Raises:
        BinanceAPIError, NetworkError — CLI layer mein handle honge
    """

    symbol = validated_inputs["symbol"]
    side = validated_inputs["side"]
    order_type = validated_inputs["order_type"]
    quantity = validated_inputs["quantity"]
    price = validated_inputs.get("price")

    logger.info(
        f"Order placing: {side} {quantity} {symbol} @ {order_type}"
        + (f" price={price}" if price else "")
    )

    # Step 1: Order place karo
    response = client.place_order(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
    )

    # Step 2: MARKET order ka latest status fetch karo
    # Kyuki Binance pehle NEW bhej sakta hai aur kuch milliseconds baad FILLED hota hai
    if order_type == "MARKET":
        try:
            # Binance ko processing ka thoda time do
            time.sleep(1)

            updated_response = client.get_order_status(
                symbol=symbol, order_id=response["orderId"]
            )

            response = updated_response

            logger.info(
                f"Updated MARKET status >> "
                f"{response.get('status')} | "
                f"Executed: {response.get('executedQty')} | "
                f"AvgPrice: {response.get('avgPrice')}"
            )

        except Exception as e:
            logger.warning(f"Could not refresh MARKET order status: {e}")

    # Final success log
    logger.info(
        f"Order SUCCESS >> ID: {response.get('orderId')} | "
        f"Status: {response.get('status')} | "
        f"Executed: {response.get('executedQty')}"
    )

    return response


def format_order_summary(inputs: dict) -> str:
    """Order place karne SE PEHLE summary dikhao."""

    lines = [
        "=" * 45,
        "         ORDER REQUEST SUMMARY",
        "=" * 45,
        f"  Symbol     : {inputs['symbol']}",
        f"  Side       : {inputs['side']}",
        f"  Order Type : {inputs['order_type']}",
        f"  Quantity   : {inputs['quantity']}",
    ]

    if inputs.get("price"):
        lines.append(f"  Price      : {inputs['price']}")

    lines.append("=" * 45)

    return "\n".join(lines)


def format_order_response(response: dict) -> str:
    """Binance ke response ko readable format mein dikhao."""

    # avg_price = response.get("avgPrice") or response.get("price") or "N/A"
    avg_price = response.get("avgPrice")
    if not avg_price or avg_price == "0.00000":
        avg_price = "Not executed yet"

    lines = [
        "=" * 45,
        "         ORDER RESPONSE",
        "=" * 45,
        f"  Order ID   : {response.get('orderId', 'N/A')}",
        f"  Status     : {response.get('status', 'N/A')}",
        f"  Symbol     : {response.get('symbol', 'N/A')}",
        f"  Side       : {response.get('side', 'N/A')}",
        f"  Type       : {response.get('type', 'N/A')}",
        f"  Quantity   : {response.get('origQty', 'N/A')}",
        f"  Executed   : {response.get('executedQty', 'N/A')}",
        f"  Avg Price  : {avg_price}",
        "=" * 45,
        "  [SUCCESS] Order successfully placed!",
        "=" * 45,
    ]

    return "\n".join(lines)
