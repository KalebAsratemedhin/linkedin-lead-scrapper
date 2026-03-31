from django.core.management.base import BaseCommand, CommandError

from apps.linkedin.services import refresh_linkedin_session


class Command(BaseCommand):
    help = "Log in to LinkedIn with Selenium and save session cookies for the API client."

    def add_arguments(self, parser):
        parser.add_argument(
            "--no-headless",
            action="store_true",
            help="Run browser visible (e.g. to complete 2FA manually).",
        )

    def handle(self, *args, **options):
        headless = not options["no_headless"]
        self.stdout.write("Logging in to LinkedIn (headless=%s)..." % headless)
        try:
            refresh_linkedin_session(headless=headless)
            self.stdout.write(self.style.SUCCESS("Session saved. You can run linkedin_sync_post now."))
        except CommandError:
            raise
        except Exception as e:
            raise CommandError(str(e))

