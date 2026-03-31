import csv
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from apps.leads.models import Lead


class Command(BaseCommand):
    help = "Export leads to CSV."

    def add_arguments(self, parser):
        parser.add_argument(
            "--out",
            required=True,
            help="Output CSV path (e.g. ./leads.csv).",
        )
        parser.add_argument(
            "--source",
            default="linkedin",
            help="Lead source filter (default: linkedin).",
        )

    def handle(self, *args, **options):
        out_path = Path(str(options["out"]).strip())
        if not out_path:
            raise CommandError("--out is required.")

        source = (options.get("source") or "").strip()
        qs = Lead.objects.all()
        if source:
            qs = qs.filter(source=source)

        out_path.parent.mkdir(parents=True, exist_ok=True)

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

        with out_path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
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

        self.stdout.write(self.style.SUCCESS(f"Wrote {qs.count()} lead(s) to {out_path}"))

