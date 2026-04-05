"""
Telegram bot handlers for TravelAdviser.
"""
from __future__ import annotations

import logging

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from src.aggregator import aggregate
from src.config import AppConfig
from src.formatter import format_results
from src.parser import ParseError, parse_query

logger = logging.getLogger(__name__)

_HELP_TEXT = (
    "*✈️ Travel Adviser Bot*\n\n"
    "Send me your travel query in any of these formats:\n"
    "  `Chennai to Bangalore 2026-04-10`\n"
    "  `Mumbai -> Pune 2026-05-01`\n"
    "  `Delhi → Agra 2026-06-15`\n\n"
    "I'll fetch options from *RedBus*, *SETC*, and *IRCTC* and return "
    "a sorted, deduplicated table with ⭐ cheapest and ⚡ fastest tagged."
)

_START_TEXT = (
    "👋 *Hello! I'm your Travel Adviser.*\n\n"
    + _HELP_TEXT
)


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(_START_TEXT, parse_mode=ParseMode.MARKDOWN)


async def help_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(_HELP_TEXT, parse_mode=ParseMode.MARKDOWN)


async def travel_query_handler(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle free-text travel queries."""
    text = update.message.text or ""
    config: AppConfig = context.bot_data["config"]

    # Parse query
    try:
        query = parse_query(text)
    except ParseError as e:
        await update.message.reply_text(
            f"⚠️ {e}\n\nExample: `Chennai to Bangalore 2026-04-10`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    # Typing indicator
    await update.message.chat.send_action("typing")

    # Aggregate results
    try:
        options = await aggregate(
            query.source, query.destination, query.date, config
        )
    except Exception as e:
        logger.exception("Aggregation failed")
        await update.message.reply_text(
            "❌ Something went wrong fetching travel options. Please try again.",
        )
        return

    # Format and reply
    message = format_results(
        options,
        query.source,
        query.destination,
        query.date,
        max_length=config.max_message_length,
    )
    await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)


def build_application(config: AppConfig) -> Application:
    """Build and return the configured Telegram Application."""
    app = Application.builder().token(config.telegram_token).build()

    # Store config so handlers can access it
    app.bot_data["config"] = config

    app.add_handler(CommandHandler("start", start_handler))
    app.add_handler(CommandHandler("help", help_handler))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, travel_query_handler)
    )

    return app
