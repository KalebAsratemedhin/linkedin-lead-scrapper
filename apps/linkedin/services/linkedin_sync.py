import logging
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from typing import Any

from apps.leads.models import LinkedInSyncedPost
from apps.linkedin.integrations.linkedin_constants import SESSION_REQUIRED_MSG
from apps.linkedin.integrations.session_store import load_cookies
from apps.linkedin.integrations.web.activity import get_posts_from_profile_between_dates
from apps.linkedin.integrations.web.driver import create_driver
from apps.linkedin.integrations.web.engagement import (
    PostEngagementScrape,
    load_post_and_get_engagement_urls,
    prepare_driver_for_linkedin,
)
from apps.linkedin.integrations.web.profile import DEFAULT_PROFILE_VISIT_DELAY_SEC, get_profile_info

from apps.linkedin.services.lead_records import (
    build_name,
    get_or_create_linkedin_lead,
    persist_existing_lead_updates,
)

logger = logging.getLogger(__name__)


@contextmanager
def _linkedin_driver(*, headless: bool) -> Iterator[Any]:
    driver = create_driver(headless=headless)
    try:
        yield driver
    finally:
        try:
            driver.quit()
        except Exception as e:
            logger.warning("Driver quit failed: %s", e)


def _require_session_and_prepare(driver) -> None:
    if not prepare_driver_for_linkedin(driver):
        raise RuntimeError(SESSION_REQUIRED_MSG)


def _record_synced_post(scrape: PostEngagementScrape, user_id: int | None) -> None:
    if not scrape.post_url:
        return
    LinkedInSyncedPost.objects.update_or_create(
        post_url=scrape.post_url,
        defaults={"synced_by_user_id": user_id},
    )


def _process_one_profile_url(
    driver,
    profile_url: str,
    *,
    index: int,
    total: int,
    comment_url_set: frozenset[str],
    persona_id: int | None,
    user_id: int | None,
    profile_visit_delay_sec: float,
) -> tuple[int, int]:
    logger.info("Processing profile %d/%d: %s", index, total, profile_url)
    info = get_profile_info(driver, profile_url)
    name = build_name(info)
    scraped_email = (info.get("email") or "").strip()
    scraped_website = (info.get("website") or "").strip()

    pair = get_or_create_linkedin_lead(profile_url, user_id, persona_id, name, scraped_email, scraped_website)
    if pair is None:
        return 0, 0
    lead, was_created = pair
    if was_created:
        return 1, 0
    ok = persist_existing_lead_updates(
        lead,
        profile_url,
        name=name,
        scraped_email=scraped_email,
        scraped_website=scraped_website,
        comment_url_set=comment_url_set,
    )
    return (0, 1) if ok else (0, 0)


def _sync_leads_for_one_post(
    driver,
    post_input: str,
    *,
    persona_id: int | None,
    user_id: int | None,
    profile_visit_delay_sec: float,
) -> tuple[int, int]:
    scrape = load_post_and_get_engagement_urls(driver, post_input)
    _record_synced_post(scrape, user_id)
    profile_urls = scrape.all_profile_urls
    comment_url_set = frozenset(scrape.comment_profile_urls)
    if not profile_urls:
        return 0, 0
    created, updated = 0, 0
    total = len(profile_urls)
    for i, profile_url in enumerate(profile_urls, 1):
        if not profile_url:
            continue
        c, u = _process_one_profile_url(
            driver,
            profile_url,
            index=i,
            total=total,
            comment_url_set=comment_url_set,
            persona_id=persona_id,
            user_id=user_id,
            profile_visit_delay_sec=profile_visit_delay_sec,
        )
        created += c
        updated += u
    return created, updated


def sync_leads_from_post(
    post_input: str,
    *,
    persona_id: int | None = None,
    user_id: int | None = None,
    headless: bool = True,
    profile_visit_delay_sec: float = DEFAULT_PROFILE_VISIT_DELAY_SEC,
) -> tuple[int, int]:
    if not load_cookies():
        raise RuntimeError(SESSION_REQUIRED_MSG)
    with _linkedin_driver(headless=headless) as driver:
        _require_session_and_prepare(driver)
        return _sync_leads_for_one_post(
            driver,
            post_input,
            persona_id=persona_id,
            user_id=user_id,
            profile_visit_delay_sec=profile_visit_delay_sec,
        )


def sync_leads_from_posts(
    post_inputs: list[str],
    *,
    persona_id: int | None = None,
    user_id: int | None = None,
) -> tuple[int, int]:
    total_created, total_updated = 0, 0
    for post_input in post_inputs:
        c, u = sync_leads_from_post(post_input, persona_id=persona_id, user_id=user_id)
        total_created += c
        total_updated += u
    return total_created, total_updated


def sync_leads_from_profile(
    profile_url: str,
    start_date: date,
    end_date: date,
    *,
    persona_id: int | None = None,
    user_id: int | None = None,
    headless: bool = True,
    profile_visit_delay_sec: float = DEFAULT_PROFILE_VISIT_DELAY_SEC,
    max_activity_scrolls: int = 10,
) -> tuple[int, int]:
    if not load_cookies():
        raise RuntimeError(SESSION_REQUIRED_MSG)
    with _linkedin_driver(headless=headless) as driver:
        _require_session_and_prepare(driver)
        post_urls = get_posts_from_profile_between_dates(
            driver, profile_url, start_date, end_date, max_scrolls=max_activity_scrolls
        )
        total_created, total_updated = 0, 0
        for single_post in post_urls:
            c, u = _sync_leads_for_one_post(
                driver,
                single_post,
                persona_id=persona_id,
                user_id=user_id,
                profile_visit_delay_sec=profile_visit_delay_sec,
            )
            total_created += c
            total_updated += u
        return total_created, total_updated

