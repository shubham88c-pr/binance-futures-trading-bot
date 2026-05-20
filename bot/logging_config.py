import logging
import os
import sys


def setup_logger():
    """
    Logger setup karta hai.
    - Console par bhi dikhega (INFO level)
    - trading_bot.log file mein bhi save hoga (DEBUG level)

    Windows terminal Unicode-safe handling included.
    """

    # logs/ folder create karo agar exist nahi karta
    os.makedirs("logs", exist_ok=True)

    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.DEBUG)

    # IMPORTANT:
    # Parent/root logger tak logs propagate mat karo
    # warna duplicate logs aa sakte hain
    logger.propagate = False

    # Duplicate handlers avoid karo
    if logger.handlers:
        return logger

    # ---------------- FILE HANDLER ----------------
    # UTF-8 encoding taaki Unicode safely save ho
    file_handler = logging.FileHandler("logs/trading_bot.log", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)

    # ---------------- CONSOLE HANDLER ----------------
    # Windows terminal Unicode-safe configuration
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)

    # ---------------- FORMATTER ----------------
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )

    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # ---------------- ADD HANDLERS ----------------
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger
