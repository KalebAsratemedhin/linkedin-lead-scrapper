from __future__ import annotations

from apps.linkedin.services._utils import SyncResult
from apps.linkedin.services.linkedin_sync import sync_leads_from_posts


def sync_from_posts(*, post_urls: list[str], persona_id: int | None = None, user_id: int | None = None) -> SyncResult:
    created, updated = sync_leads_from_posts(post_urls, persona_id=persona_id, user_id=user_id)
    return SyncResult(created=created, updated=updated)

