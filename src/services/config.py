import os
from dotenv import load_dotenv
from src.types.config import AppConfig

load_dotenv()


def get_config() -> AppConfig:
    return AppConfig(
        default_markup_percent=float(os.getenv("DEFAULT_MARKUP_PERCENT", 10)),
        preferred_markup_percent=float(os.getenv("PREFERRED_MARKUP_PERCENT", 5)),
        carrier_timeout_seconds=float(os.getenv("CARRIER_TIMEOUT_SECONDS", 2.5)),
    )
