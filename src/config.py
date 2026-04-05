"""
Config loader for TravelAdviser bot.
Reads config.yaml and .env, exposes a singleton AppConfig.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List

import yaml
from dotenv import load_dotenv

# Load .env from project root (two levels up from src/)
_ROOT = Path(__file__).parent.parent
load_dotenv(_ROOT / ".env")


@dataclass
class ProviderConfig:
    name: str
    enabled: bool
    transport_type: str  # "bus" or "train"


@dataclass
class AppConfig:
    telegram_token: str
    providers: List[ProviderConfig]
    transport_types: List[str]
    currency: str
    max_message_length: int

    @property
    def enabled_providers(self) -> List[ProviderConfig]:
        return [p for p in self.providers if p.enabled]


def load_config(config_path: Path | None = None) -> AppConfig:
    """Load and validate application config."""
    if config_path is None:
        config_path = _ROOT / "config.yaml"

    with open(config_path, "r") as f:
        raw = yaml.safe_load(f)

    token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    if not token:
        raise EnvironmentError(
            "TELEGRAM_BOT_TOKEN is not set. Copy .env.example to .env and fill in the token."
        )

    providers: List[ProviderConfig] = []
    for name, cfg in raw.get("providers", {}).items():
        providers.append(
            ProviderConfig(
                name=name,
                enabled=cfg.get("enabled", True),
                transport_type=cfg.get("transport_type", "bus"),
            )
        )

    return AppConfig(
        telegram_token=token,
        providers=providers,
        transport_types=raw.get("transport_types", ["bus", "train"]),
        currency=raw.get("currency", "INR"),
        max_message_length=raw.get("max_message_length", 4000),
    )
