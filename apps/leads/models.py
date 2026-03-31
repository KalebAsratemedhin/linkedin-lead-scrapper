from __future__ import annotations

from django.conf import settings
from django.db import models


class Lead(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "New"
        CONTACTED = "contacted", "Contacted"
        QUALIFIED = "qualified", "Qualified"
        DISQUALIFIED = "disqualified", "Disqualified"

    class Source(models.TextChoices):
        LINKEDIN = "linkedin", "LinkedIn"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="leads",
    )
    persona_id = models.IntegerField(null=True, blank=True)

    profile_url = models.CharField(max_length=512, db_index=True)
    source = models.CharField(max_length=32, choices=Source.choices, default=Source.LINKEDIN, db_index=True)

    name = models.CharField(max_length=256, blank=True, default="")
    email = models.EmailField(max_length=254, db_index=True)

    company_name = models.CharField(max_length=256, blank=True, default="")
    company_title = models.CharField(max_length=256, blank=True, default="")
    company_website = models.URLField(max_length=2048, blank=True, default="")

    status = models.CharField(max_length=32, choices=Status.choices, default=Status.NEW, db_index=True)

    linkedin_comment_count = models.IntegerField(default=0)
    linkedin_reaction_count = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "source", "profile_url"],
                name="uniq_lead_user_source_profile_url",
            )
        ]
        ordering = ["-updated_at", "-created_at"]

    def __str__(self) -> str:
        return f"Lead id={self.id} source={self.source} profile_url={self.profile_url}"


class LinkedInSyncedPost(models.Model):
    post_url = models.CharField(max_length=512, unique=True)
    synced_by_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="linkedin_synced_posts",
    )
    synced_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-synced_at"]

    def __str__(self) -> str:
        return f"LinkedInSyncedPost id={self.id} post_url={self.post_url}"

