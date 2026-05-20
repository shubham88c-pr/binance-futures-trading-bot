"""
cli.py — Command Line Interface.

Yahan se user bot chalata hai.
Ye file sirf:
  1. Input leta hai
  2. Validate karta hai
  3. Order layer ko call karta hai
  4. Output dikhata hai
"""

import argparse
import os
import sys

from dotenv import load_dotenv

from bot.client import BinanceClient, BinanceAPIError, NetworkError
from bot.logging_config import setup_logger
from bot.orders import (
    place_order,
    format_order_summary,
    format_order_response,
)
from bot.validators import validate_all_inputs

# .env file se API keys load karo
load_dotenv()

logger = setup_logger()


def build_parser() -> argparse.ArgumentParser:
    """CLI arguments define karo."""

    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""
Examples:
  Market Buy:
    python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  Limit Sell:
    python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 70000
        """,
    )

    parser.add_argument(
        "--symbol",
        required=True,
        help="Trading pair. Example: BTCUSDT, ETHUSDT",
    )

    parser.add_argument(
        "--side",
        required=True,
        help="BUY ya SELL",
    )

    parser.add_argument(
        "--type",
        required=True,
        dest="order_type",
        help="Order type: MARKET ya LIMIT",
    )

    parser.add_argument(
        "--quantity",
        required=True,
        help="Kitna kharidna/bechna hai. Example: 0.01",
    )

    parser.add_argument(
        "--price",
        required=False,
        default=None,
        help="LIMIT order ke liye price. Example: 65000",
    )

    return parser


def get_client() -> BinanceClient:
    """
    .env file ya environment se API keys uthao.
    Agar nahi mile toh clearly batao.
    """

    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        print("\n[ERROR] API keys nahi mili!")
        print("   .env file banao aur usme likho:")
        print("   BINANCE_API_KEY=your_key_here")
        print("   BINANCE_API_SECRET=your_secret_here\n")

        logger.error("API keys missing in environment/.env file.")

        sys.exit(1)

    return BinanceClient(
        api_key=api_key,
        api_secret=api_secret,
    )


def main():
    """Bot ka main entry point."""

    parser = build_parser()
    args = parser.parse_args()

    logger.info("=" * 50)
    logger.info("Trading Bot started")

    # Step 1: Inputs validate karo
    try:
        validated = validate_all_inputs(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )

    except ValueError as e:
        print(f"\n[ERROR] Input Error: {e}\n")

        logger.error(f"Validation failed: {e}")

        sys.exit(1)

    # Step 2: Order summary dikhao
    print(format_order_summary(validated))

    # Step 3: User confirmation
    confirm = input("\nOrder place karna hai? (yes/no): ").strip().lower()

    if confirm not in ("yes", "y"):
        print("[CANCELLED] Order cancelled by user.")

        logger.info("Order cancelled by user before placement.")

        sys.exit(0)

    # Step 4: Binance client banao
    client = get_client()

    # Step 5: Order place karo
    try:
        response = place_order(client, validated)

        print(format_order_response(response))

    except BinanceAPIError as e:
        error_str = str(e)

        print(f"\n[ERROR] Binance API Error: {error_str}\n")

        logger.error(f"Binance API Error: {error_str}")

        # Smart error hints
        if (
            "-4024" in error_str
            or "lower than" in error_str
            or "higher than" in error_str
        ):
            print("   >> LIMIT price Binance ke allowed range se bahar hai.")

            print("\n   Example:")

            print("   SELL LIMIT current market se UPAR hona chahiye.")

            print("   BUY LIMIT current market se NEECHE hona chahiye.")

        elif "-1121" in error_str:
            print("   >> Symbol galat hai. Example: BTCUSDT")

        elif "-2019" in error_str:
            print("   >> Testnet balance kam hai.")

        elif "-1022" in error_str or "-1100" in error_str:
            print("   >> API keys galat hain. .env file check karo.")

        else:
            print("   Possible reasons:")
            print("   - Wrong API keys")
            print("   - Insufficient balance")
            print("   - Invalid symbol or quantity")

        sys.exit(1)

    except NetworkError as e:
        print(f"\n[ERROR] Network Error: {e}\n")

        logger.error(f"Network Error: {e}")

        sys.exit(1)

    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}\n")

        logger.exception(f"Unexpected error: {e}")

        sys.exit(1)

    logger.info("Trading Bot finished successfully")
    logger.info("=" * 50)


if __name__ == "__main__":
    main()
