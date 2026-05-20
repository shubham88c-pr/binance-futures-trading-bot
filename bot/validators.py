"""
validators.py — User ne jo input diya usse check karta hai.
Agar kuch galat ho toh seedha error deta hai.
"""

# Valid values jo hum accept karte hain
VALID_SIDES = ["BUY", "SELL"]
VALID_ORDER_TYPES = ["MARKET", "LIMIT"]


def validate_symbol(symbol: str) -> str:
    """Symbol uppercase karo aur check karo."""
    symbol = symbol.strip().upper()

    if not symbol:
        raise ValueError("Symbol empty nahi hona chahiye. Example: BTCUSDT")

    if len(symbol) < 5:
        raise ValueError(f"Symbol '{symbol}' bahut chhota lagta hai. Example: BTCUSDT")

    return symbol


def validate_side(side: str) -> str:
    """Side BUY ya SELL hona chahiye."""
    side = side.strip().upper()

    if side not in VALID_SIDES:
        raise ValueError(
            f"Side '{side}' invalid hai. " f"Sirf {VALID_SIDES} allowed hain."
        )

    return side


def validate_order_type(order_type: str) -> str:
    """Order type MARKET ya LIMIT hona chahiye."""
    order_type = order_type.strip().upper()

    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Order type '{order_type}' invalid hai. "
            f"Sirf {VALID_ORDER_TYPES} allowed hain."
        )

    return order_type


def validate_quantity(quantity: str) -> float:
    """Quantity positive number honi chahiye."""

    try:
        qty = float(quantity)

    except ValueError:
        raise ValueError(
            f"Quantity '{quantity}' valid number nahi hai. " f"Example: 0.01"
        )

    if qty <= 0:
        raise ValueError(f"Quantity '{qty}' zero ya negative nahi ho sakti.")

    return qty


def validate_price(price: str) -> float:
    """Price positive number hona chahiye."""

    try:
        p = float(price)

    except ValueError:
        raise ValueError(f"Price '{price}' valid number nahi hai. " f"Example: 30000.5")

    if p <= 0:
        raise ValueError(f"Price '{p}' zero ya negative nahi ho sakti.")

    return p


def validate_all_inputs(
    symbol,
    side,
    order_type,
    quantity,
    price=None,
):
    """
    Ek hi function mein sab kuch validate karo.

    Returns:
        Cleaned values as dict
    """

    result = {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validate_order_type(order_type),
        "quantity": validate_quantity(quantity),
        "price": None,
    }

    # LIMIT order ke liye price required hai
    if result["order_type"] == "LIMIT":

        if price is None:
            raise ValueError("LIMIT order ke liye --price dena zaroori hai.")

        result["price"] = validate_price(price)

    return result
