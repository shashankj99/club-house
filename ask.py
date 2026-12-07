"""Coding Club FAQ Assistant workshop CLI."""

import argparse
import json
import sys
from pathlib import Path
from typing import cast


FAQ_PATH = Path(__file__).resolve().parent / "data" / "faq.json"
FAQ_FIELDS = ("id", "title", "answer")


# Day 1 exercise: Load the JSON knowledge base and check each entry.
def load_faq(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as faq_file:
        raw_entries: object = json.load(faq_file)

    if not isinstance(raw_entries, list):
        raise ValueError("The FAQ must be a JSON array of entries.")

    entries = cast(list[object], raw_entries)
    faq: list[dict[str, str]] = []
    seen_ids: set[str] = set()
    for position, raw_entry in enumerate(entries, start=1):
        if not isinstance(raw_entry, dict):
            raise ValueError(f"FAQ entry {position} must be a JSON object.")

        # JSON object keys are strings. Values still need to be checked.
        entry = cast(dict[str, object], raw_entry)
        fields: dict[str, str] = {}
        for field in FAQ_FIELDS:
            value = entry.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"FAQ entry {position} needs a nonblank '{field}'.")
            fields[field] = value.strip()

        entry_id = fields["id"]
        if entry_id in seen_ids:
            raise ValueError(f"FAQ entry {position} repeats the ID '{entry_id}'.")
        seen_ids.add(entry_id)
        faq.append(fields)

    return faq


# Day 1 exercise: Print one title per entry in the order it appears in the file.
def print_titles(entries: list[dict[str, str]]) -> None:
    for entry in entries:
        print(entry["title"])


def main() -> int:
    parser = argparse.ArgumentParser(description="Coding Club FAQ Assistant")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--check", action="store_true", help="Check the Day 1 setup.")
    actions.add_argument("--list", action="store_true", help="List the FAQ titles.")
    args = parser.parse_args()

    if not (args.check or args.list):
        parser.print_help()
        return 0

    try:
        entries = load_faq(FAQ_PATH)
    except (OSError, ValueError) as error:
        print(f"Could not load {FAQ_PATH}: {error}", file=sys.stderr)
        return 1

    if args.check:
        print(f"FAQ: {len(entries)} valid entries")
        print("Day 1 setup check passed.")
    else:
        print_titles(entries)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
