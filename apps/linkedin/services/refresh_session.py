from __future__ import annotations

from django.core.management.base import CommandError

from apps.linkedin.integrations.session_store import refresh_session
from apps.linkedin.services._utils import (
    ensure_selenium_available,
    load_dotenv_if_present,
    read_linkedin_credentials_from_env,
)


def refresh_linkedin_session(*, headless: bool) -> bool:
    """
    Service wrapper for `linkedin_refresh_session` management command.
    Returns True if `li_at` cookie was obtained and saved.
    """

    ensure_selenium_available()
    load_dotenv_if_present()
    email, password = read_linkedin_credentials_from_env()

    ok = refresh_session(email, password, headless=headless)
    if not ok:
        raise CommandError(
            "Login may have failed (no li_at cookie). "
            "Try --no-headless and complete 2FA in the browser, then run again."
        )
    return ok

