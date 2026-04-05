"""
Entry point for TravelAdviser Telegram bot.
Run with: python main.py
"""
from __future__ import annotations

import logging

from src.bot import build_application
from src.config import load_config

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def main() -> None:
    config = load_config()
    logger.info(
        "Starting TravelAdviser bot with providers: %s",
        [p.name for p in config.enabled_providers],
    )
    app = build_application(config)
    app.run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    main()
