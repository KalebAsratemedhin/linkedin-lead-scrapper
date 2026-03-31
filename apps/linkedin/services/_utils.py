from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

from django.conf import settings
from django.core.management.base import CommandError


def parse_yyyy_mm_dd(s: str) -> date:
    try:
        return datetime.strptime((s or "").strip(), "%Y-%m-%d").date()
    except ValueError as e:
        raise CommandError("Dates must be YYYY-MM-DD: %s" % e)


@dataclass(frozen=True)
class SyncResult:
    created: int
    updated: int


def load_dotenv_if_present() -> None:
    try:
        from dotenv import load_dotenv

        env_path = Path(settings.BASE_DIR) / ".env"
        load_dotenv(env_path)
    except ImportError:
        return


def ensure_selenium_available() -> None:
    try:
        import undetected_chromedriver  # noqa: F401
        import selenium  # noqa: F401
    except ImportError as e:
        raise CommandError(
            "Selenium or undetected-chromedriver not found in this Python environment.\n"
            "Python used: %s\n"
            "Install in the same environment: pip install selenium undetected-chromedriver\n"
            "Original error: %s" % (sys.executable, e)
        )


def read_linkedin_credentials_from_env() -> tuple[str, str]:
    email = os.environ.get("LINKEDIN_EMAIL", "").strip()
    password = os.environ.get("LINKEDIN_PASSWORD", "").strip()
    if not email or not password:
        raise CommandError("Set LINKEDIN_EMAIL and LINKEDIN_PASSWORD in the environment or .env.")
    return email, password

