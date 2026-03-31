from __future__ import annotations

from apps.linkedin.services._utils import SyncResult
from apps.linkedin.services.linkedin_sync import sync_leads_from_profile


def sync_from_profile(
    *,
    profile_url: str,
    start_date,
    end_date,
    persona_id: int | None = None,
    user_id: int | None = None,
    max_activity_scrolls: int = 10,
) -> SyncResult:
    created, updated = sync_leads_from_profile(
        profile_url,
        start_date,
        end_date,
        persona_id=persona_id,
        user_id=user_id,
        max_activity_scrolls=max_activity_scrolls,
    )
    return SyncResult(created=created, updated=updated)

