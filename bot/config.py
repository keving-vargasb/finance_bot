import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
DB_PATH = os.getenv("DB_PATH", str(Path(__file__).resolve().parent.parent / "finance.db"))
TIMEZONE = os.getenv("TIMEZONE", "America/Bogota")

CURRENCIES = {
    "COP": {"symbol": "$", "name": "Peso colombiano", "decimal_sep": ",", "thousands_sep": ".", "decimals": 0},
    "USD": {"symbol": "$", "name": "Dólar estadounidense", "decimal_sep": ".", "thousands_sep": ",", "decimals": 2},
    "MXN": {"symbol": "$", "name": "Peso mexicano", "decimal_sep": ".", "thousands_sep": ",", "decimals": 2},
}
DEFAULT_CURRENCY = "COP"
