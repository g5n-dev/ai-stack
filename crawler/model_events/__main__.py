"""Refresh independent race feeds or check the saved evidence offline."""

import argparse
import json
import logging
from collections import Counter
from datetime import UTC, datetime

from .archive import FEEDS, FILE, SOURCES, canonical, collect, validate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="validate only, no network")
    mode.add_argument("--refresh", action="store_true", help="read the enabled publishers")
    parser.add_argument("--source", action="append", choices=sorted(SOURCES))
    parser.add_argument("--backfill", action="store_true", help="also read historic articles")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.check and (args.source or args.backfill or args.dry_run):
        parser.error("refresh options require --refresh")
    today = datetime.now(UTC).date()
    raw = FILE.read_bytes() if FILE.exists() else b""
    data = json.loads(raw) if raw else {"schema": 1, "events": [], "sources": {}}
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    if args.refresh:
        sources = args.source or list(SOURCES if args.backfill else FEEDS)
        data = collect(data, today, sources=sources, backfill=args.backfill)
    validate(data, today)
    if not data["events"]:
        parser.error("no saved announcements")
    saved = canonical(data)
    if saved != raw and not args.dry_run:
        if args.check:
            parser.error("model event file needs canonical formatting")
        temp = FILE.with_suffix(".json.tmp")
        temp.write_bytes(saved)
        temp.replace(FILE)
    counts = Counter(e["kind"] for e in data["events"])
    print(
        f"Model feeds: {sum(counts.values())} events, {len(data['sources'])} sources", dict(counts)
    )


if __name__ == "__main__":
    main()
