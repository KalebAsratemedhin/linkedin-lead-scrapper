from __future__ import annotations

from django.conf import settings
from rest_framework.permissions import BasePermission


class InternalSecretPermission(BasePermission):
    """
    Simple header-based auth for internal APIs.

    If INTERNAL_API_SECRET is unset/blank, requests are allowed (dev-friendly).
    Otherwise require header: X-Internal-Secret: <secret>
    """

    message = "Missing or invalid internal secret."

    def has_permission(self, request, view) -> bool:
        secret = (getattr(settings, "INTERNAL_API_SECRET", "") or "").strip()
        if not secret:
            return True
        provided = (request.headers.get("X-Internal-Secret") or "").strip()
        return provided == secret

