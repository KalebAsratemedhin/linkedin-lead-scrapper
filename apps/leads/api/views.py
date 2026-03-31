from __future__ import annotations

import csv

from django.http import HttpResponse
from rest_framework.decorators import api_view, permission_classes

from apps.leads.selectors import list_leads
from common.permissions import InternalSecretPermission


@api_view(["GET"])
@permission_classes([InternalSecretPermission])
def export_leads_csv(request):
    source = (request.query_params.get("source") or "linkedin").strip()
    qs = list_leads(source=source)

    resp = HttpResponse(content_type="text/csv; charset=utf-8")
    resp["Content-Disposition"] = 'attachment; filename="leads.csv"'

    fieldnames = [
        "id",
        "profile_url",
        "name",
        "email",
        "company_name",
        "company_title",
        "company_website",
        "source",
        "status",
        "linkedin_comment_count",
        "linkedin_reaction_count",
        "created_at",
        "updated_at",
    ]
    w = csv.DictWriter(resp, fieldnames=fieldnames)
    w.writeheader()
    for lead in qs.iterator(chunk_size=1000):
        w.writerow(
            {
                "id": lead.id,
                "profile_url": lead.profile_url,
                "name": lead.name,
                "email": lead.email,
                "company_name": lead.company_name,
                "company_title": lead.company_title,
                "company_website": lead.company_website,
                "source": lead.source,
                "status": lead.status,
                "linkedin_comment_count": lead.linkedin_comment_count,
                "linkedin_reaction_count": lead.linkedin_reaction_count,
                "created_at": lead.created_at.isoformat() if lead.created_at else "",
                "updated_at": lead.updated_at.isoformat() if lead.updated_at else "",
            }
        )

    return resp

