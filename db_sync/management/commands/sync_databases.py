
import time

from django.core.management.base import BaseCommand
from db_sync.sync import process_pending_events


class Command(BaseCommand):
    help = "Sync pending SQLite database records to MSSQL"

    def add_arguments(self, parser):
        parser.add_argument(
            '--watch',
            action='store_true',
            help='Keep checking for new records automatically'
        )

        parser.add_argument(
            '--interval',
            type=int,
            default=5,
            help='Seconds between sync checks'
        )

    def handle(self, *args, **options):
        watch = options['watch']
        interval = options['interval']

        self.stdout.write(
            self.style.SUCCESS("Database Sync Worker Started")
        )

        try:
            while True:
                results = process_pending_events()

                if results['success'] or results['failed']:
                    self.stdout.write(
                        f"Successful: {results['success']} | "
                        f"Failed: {results['failed']}"
                    )

                if not watch:
                    break

                time.sleep(max(1, interval))

        except KeyboardInterrupt:
            self.stdout.write(
                self.style.WARNING("Database Sync Worker Stopped")
            )
