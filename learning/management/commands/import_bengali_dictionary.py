import csv
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from learning.models import BengaliDictionaryEntry


class Command(BaseCommand):
    help = "Import the bundled English-Bengali dictionary CSV."

    def add_arguments(self, parser):
        default_file = (
            Path(__file__).resolve().parents[2]
            / "data"
            / "bengalidictionary"
            / "BengaliDictionary_93.csv"
        )
        parser.add_argument(
            "--file",
            type=Path,
            default=default_file,
            help="CSV file to import (defaults to the bundled dictionary dataset).",
        )

    def handle(self, *args, **options):
        source = options["file"]
        if not source.is_file():
            raise CommandError(f"Dictionary CSV does not exist: {source}")

        pending = []
        processed = 0
        skipped = 0
        with source.open(encoding="utf-8-sig", newline="") as dictionary_file:
            for row in csv.reader(dictionary_file):
                if len(row) < 2:
                    skipped += 1
                    continue
                english_word, bengali_meaning = (value.strip() for value in row[:2])
                if not english_word or not bengali_meaning:
                    skipped += 1
                    continue

                pending.append(
                    BengaliDictionaryEntry(
                        english_word=english_word,
                        bengali_meaning=bengali_meaning,
                    )
                )
                processed += 1
                if len(pending) >= 1000:
                    BengaliDictionaryEntry.objects.bulk_create(
                        pending,
                        ignore_conflicts=True,
                        batch_size=1000,
                    )
                    pending.clear()

        if pending:
            BengaliDictionaryEntry.objects.bulk_create(
                pending,
                ignore_conflicts=True,
                batch_size=1000,
            )

        total = BengaliDictionaryEntry.objects.count()
        self.stdout.write(
            self.style.SUCCESS(
                f"Processed {processed} valid rows; skipped {skipped}; "
                f"dictionary now contains {total} entries."
            )
        )
