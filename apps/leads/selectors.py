from __future__ import annotations

from django.db.models import QuerySet

from apps.leads.models import Lead


def lead_qs() -> QuerySet[Lead]:
    return Lead.objects.all().select_related("user")


def list_leads(*, source: str | None = None) -> QuerySet[Lead]:
    qs = lead_qs().order_by("id")
    if source:
        qs = qs.filter(source=source)
    return qs

