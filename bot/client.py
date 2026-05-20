"""
client.py — Binance Futures Testnet se baat karne ka layer.

Yahan sirf API calls hain — koi CLI logic nahi.
Agar future mein library change karni ho, sirf yahi file badlo.
"""

import hashlib
import hmac
from urllib.parse import urlencode

import requests

from bot.logging_config import setup_logger

logger = setup_logger()

# Binance Futures Testnet ka base URL
BASE_URL = "https://testnet.binancefuture.com"


class BinanceClient:
    """
    Binance Futures Testnet API wrapper.

    Usage:
        client = BinanceClient(api_key="...", api_secret="...")
        response = client.place_order(symbol="BTCUSDT", side="BUY", ...)
    """

    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret

        self.session = requests.Session()

        # Har request mein API key header automatically jayega
        self.session.headers.update(
            {
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )

    def _get_server_time(self):
        """
        Binance server ka current time fetch karta hai.
        Timestamp sync issue fix karne ke liye.
        """

        url = BASE_URL + "/fapi/v1/time"

        try:
            response = self.session.get(url, timeout=5)
            response.raise_for_status()

            return response.json()["serverTime"]

        except requests.exceptions.RequestException as e:
            logger.error(f"Server time fetch failed: {e}")

            raise NetworkError(f"Binance server time fetch failed: {e}")

    def _sign(self, params: dict) -> dict:
        """
        Binance ke liye HMAC-SHA256 signature banata hai.
        Ye security ke liye hai — bina signature ke order reject ho jayega.
        """

        server_time = self._get_server_time()

        params["recvWindow"] = 10000
        params["timestamp"] = server_time

        # params ko string bana ke sign karo
        query_string = urlencode(params)

        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

        params["signature"] = signature

        return params

    def _post(self, endpoint: str, params: dict) -> dict:
        """
        POST request bhejta hai Binance ko.
        Logging aur error handling bhi yahan hai.
        """

        signed_params = self._sign(params)

        url = BASE_URL + endpoint

        logger.debug(f"[REQ] POST {url}")

        logger.debug(
            f"[REQ] Params: "
            f"{ {k: v for k, v in signed_params.items() if k != 'signature'} }"
        )

        try:
            response = self.session.post(url, data=signed_params, timeout=10)

            try:
                response_json = response.json()

            except ValueError:
                raise BinanceAPIError("Invalid JSON response from Binance.")

            logger.debug(f"[RES] Status {response.status_code}: {response_json}")

            # Binance API error
            if response.status_code != 200:
                error_msg = response_json.get("msg", "Unknown Binance error")

                error_code = response_json.get("code", "N/A")

                raise BinanceAPIError(f"Binance Error [{error_code}]: {error_msg}")

            return response_json

        except requests.exceptions.ConnectionError:
            logger.error("Network error: Binance server tak pahunch nahi paye.")

            raise NetworkError(
                "Internet connection check karo ya testnet URL sahi hai?"
            )

        except requests.exceptions.Timeout:
            logger.error("Request timeout ho gayi.")

            raise NetworkError("Binance server ne jawab nahi diya (timeout).")

        except requests.exceptions.RequestException as e:
            logger.error(f"Unexpected request error: {e}")

            raise NetworkError(f"Request fail ho gayi: {e}")

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float = None,
        time_in_force: str = "GTC",
    ) -> dict:
        """
        Binance Futures par order place karta hai.

        Supported order types:
            - MARKET
            - LIMIT

        Args:
            symbol: Trading pair, e.g. BTCUSDT
            side: BUY ya SELL
            order_type: MARKET ya LIMIT
            quantity: Kitna kharidna/bechna hai
            price: LIMIT order ke liye required
            time_in_force:
                GTC = Good Till Cancelled

        Returns:
            Binance response dict
        """

        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        # LIMIT order ke liye extra params
        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force

        return self._post("/fapi/v1/order", params)

    def get_account_info(self) -> dict:
        """
        Account balance/info fetch karta hai.
        """

        params = {}

        signed_params = self._sign(params)

        url = BASE_URL + "/fapi/v2/account"

        logger.debug("Fetching account info...")

        response = self.session.get(url, params=signed_params, timeout=10)

        return response.json()

    def get_order_status(self, symbol: str, order_id: int) -> dict:
        """
        Existing order ka latest status fetch karta hai.
        Useful for MARKET orders jo instantly fill hote hain.
        """

        params = {
            "symbol": symbol,
            "orderId": order_id,
        }

        signed_params = self._sign(params)

        url = BASE_URL + "/fapi/v1/order"

        logger.debug(f"[REQ] GET {url}")
        logger.debug(f"[REQ] Params: {params}")

        try:
            response = self.session.get(url, params=signed_params, timeout=10)

            try:
                response_json = response.json()

            except ValueError:
                raise BinanceAPIError("Invalid JSON response from Binance.")

            logger.debug(f"[RES] Status {response.status_code}: {response_json}")

            if response.status_code != 200:
                error_msg = response_json.get("msg", "Unknown Binance error")

                error_code = response_json.get("code", "N/A")

                raise BinanceAPIError(f"Binance Error [{error_code}]: {error_msg}")

            return response_json

        except requests.exceptions.RequestException as e:
            logger.error(f"Order status fetch failed: {e}")

            raise NetworkError(f"Order status fetch failed: {e}")


# --- Custom Exceptions ---


class BinanceAPIError(Exception):
    """Binance ne error response diya."""

    pass


class NetworkError(Exception):
    """Internet ya server problem."""

    pass
