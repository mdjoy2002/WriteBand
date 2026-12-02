import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from learning.models import BengaliDictionaryEntry


class Command(BaseCommand):
    help = "Import the bundled ProjectShobdo Bengali dictionary JSON."

    def add_arguments(self, parser):
        default_file = (
            Path(__file__).resolve().parents[2]
            / "data"
            / "shobdo"
            / "dictionary.json"
        )
        parser.add_argument(
            "--file",
            type=Path,
            default=default_file,
            help="JSON file to import (defaults to the bundled Shobdo dataset).",
        )

    def handle(self, *args, **options):
        source = options["file"]
        if not source.is_file():
            raise CommandError(f"Shobdo dictionary JSON does not exist: {source}")

        with source.open(encoding="utf-8-sig") as dictionary_file:
            records = json.load(dictionary_file)
        if not isinstance(records, list):
            raise CommandError("Shobdo dictionary data must be a JSON list.")

        pending = []
        processed = 0
        skipped = 0
        for record in records:
            if not isinstance(record, dict):
                skipped += 1
                continue
            bengali_word = self._text(record.get("word"))
            if not bengali_word:
                skipped += 1
                continue

            etymology = record.get("etymology")
            if not isinstance(etymology, dict):
                etymology = {}
            pending.append(
                BengaliDictionaryEntry(
                    source=BengaliDictionaryEntry.Source.SHOBDO,
                    english_word=self._text(record.get("english_translation")),
                    bengali_meaning=bengali_word,
                    pronunciation=self._text(record.get("pronunciation")),
                    part_of_speech=self._text(record.get("part_of_speech")),
                    definitions=" | ".join(
                        self._text_list(record.get("meanings"))
                    ),
                    examples=self._text_list(record.get("examples")),
                    etymology_source=self._text(
                        etymology.get("source_language")
                        or etymology.get("source")
                    ),
                    etymology_derivation=self._text(
                        etymology.get("derivation")
                    ),
                )
            )
            processed += 1
            if len(pending) >= 500:
                BengaliDictionaryEntry.objects.bulk_create(
                    pending,
                    ignore_conflicts=True,
                    batch_size=500,
                )
                pending.clear()

        if pending:
            BengaliDictionaryEntry.objects.bulk_create(
                pending,
                ignore_conflicts=True,
                batch_size=500,
            )

        total = BengaliDictionaryEntry.objects.filter(
            source=BengaliDictionaryEntry.Source.SHOBDO
        ).count()
        self.stdout.write(
            self.style.SUCCESS(
                f"Processed {processed} valid rows; skipped {skipped}; "
                f"ProjectShobdo dictionary now contains {total} entries."
            )
        )

    @staticmethod
    def _text(value):
        return value.strip() if isinstance(value, str) else ""

    @classmethod
    def _text_list(cls, value):
        if not isinstance(value, list):
            return []
        return [text for item in value if (text := cls._text(item))]
