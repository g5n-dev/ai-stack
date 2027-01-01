"""Incrementally collect public model notices on data refreshes only."""

from __future__ import annotations

import hashlib
import json
import logging
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import requests
from lxml.etree import XMLSyntaxError

from . import announcements, china, lifecycle, products, releases, seed, speech
from .review import fingerprint, supports
from .types import Feed, Observation, check_row, text

FILE = Path("data/model-events/feed.json")
FEEDS = {
    **releases.FEEDS,
    **china.FEEDS,
    **lifecycle.FEEDS,
    **products.FEEDS,
    **speech.FEEDS,
    "seed": seed.FEED,
    **announcements.FEEDS,
}
SOURCES = {**FEEDS, **china.BACKFILL}
DISCOVERY = {"seed": seed.discover, "grok-news": announcements.discover_grok}
LOG = logging.getLogger("model-events")
MAX_BYTES = 3 * 1024 * 1024


def download(url: str) -> str:
    # Do not copy credentials, browser state or redirect destinations between
    # publishers. Per-page limits apply after decompression.
    deadline = time.monotonic() + 16
    headers = {"User-Agent": "AI-Stack/1.0 (model release index; https://ai-stack.site/)"}
    with requests.get(
        url, headers=headers, stream=True, timeout=(4, 8), allow_redirects=False
    ) as r:
        if r.status_code != 200:
            raise ValueError(f"HTTP {r.status_code}")
        raw = bytearray()
        for chunk in r.iter_content(32 * 1024):
            if len(raw) + len(chunk) > MAX_BYTES or time.monotonic() > deadline:
                raise ValueError("download limit")
            raw.extend(chunk)
    if not raw:
        raise ValueError("empty response")
    return raw.decode("utf-8-sig")


def source_id(key: str, feed: Feed, link: str) -> str:
    if not feed.article or link == (feed.link or feed.url):
        return key
    return key + ":" + hashlib.sha256(link.encode()).hexdigest()[:16]


def validate(data: dict, today: date) -> None:
    if data.keys() != {"schema", "sources", "events"} or data["schema"] != 1:
        raise ValueError("unsupported model feed")
    if not isinstance(data["sources"], dict) or not isinstance(data["events"], list):
        raise ValueError("bad feed collections")
    for key, url in data["sources"].items():
        family = key.partition(":")[0]
        feed = SOURCES.get(family)
        if not feed or not feed.allows(url) or source_id(family, feed, url) != key:
            raise ValueError("unexpected publisher link")
    seen = set()
    used = set()
    for row in data["events"]:
        check_row(row, today)
        key = identity(row)
        if key in seen:
            raise ValueError("duplicate model announcement")
        seen.add(key)
        used.add(row["source"])
    if used != data["sources"].keys():
        raise ValueError("unbound model announcement")
    if len(canonical(data)) > 4 * 1024 * 1024:
        raise ValueError("oversized model feed")


def canonical(data: dict) -> bytes:
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def identity(row: dict) -> tuple[str, str, str]:
    return row["date"], row["kind"], re.sub(r"[-_ ]", "", row["model"].casefold())


def collect(
    previous: dict,
    today: date,
    *,
    sources: list[str],
    read=download,
    backfill: bool = False,
    reviewed: frozenset[str] = frozenset(),
    preview: bool = False,
) -> dict:
    """One failed publisher cannot delete an earlier event or replace another source."""
    validate(previous, today)
    links = previous["sources"].copy()
    records = {identity(e): e for e in previous["events"]}
    jobs = []
    for key, discover in DISCOVERY.items():
        if key not in sources:
            continue
        feed = SOURCES[key]
        try:
            index = read(feed.url)
            known = set() if backfill else set(links.values())
            pages = discover(index, known, 12 if backfill else 3)
            jobs.extend((key, page) for page in pages if feed.allows(page))
        except (requests.RequestException, ValueError) as err:
            LOG.warning("%s index unavailable (%s), keeping history", key, type(err).__name__)
    jobs.extend((key, SOURCES[key].url) for key in dict.fromkeys(sources) if key not in DISCOVERY)

    def scan(job: tuple[str, str]) -> list[Observation]:
        key, url = job
        try:
            return list(SOURCES[key].parse(read(url)))
        except (requests.RequestException, ValueError, XMLSyntaxError) as err:
            LOG.warning("%s unavailable (%s), keeping history", key, type(err).__name__)
            return []

    # Commit in source order so concurrent responses cannot affect precedence.
    with ThreadPoolExecutor(max_workers=4) as workers:
        for (key, url), items in zip(jobs, workers.map(scan, jobs), strict=True):
            feed = SOURCES[key]
            accepted = 0
            for item in items:
                if not "2026-01-01" <= item.date <= today.isoformat():
                    continue
                link = item.url or feed.link or url
                if not feed.allows(link) or (key in DISCOVERY and link != url):
                    continue
                source = source_id(key, feed, link)
                row = item.record(source)
                try:
                    check_row(row, today)
                except ValueError as exc:
                    LOG.warning("%s skipped one record (%s)", key, exc)
                    continue
                if key in announcements.FEEDS:
                    # The public excerpt is capped at 260 characters. A late
                    # qualification must veto both initial and independent reads.
                    full = text(item.proof)
                    if not supports(row["model"], row["proof"], row["kind"]):
                        continue
                    if full != row["proof"] and not supports(row["model"], full, row["kind"]):
                        continue
                old = records.get(identity(row))
                if old and old["source"] != source:
                    continue
                if (
                    key in announcements.FEEDS
                    and not preview
                    and fingerprint(row, link) not in reviewed
                ):
                    continue
                links[source] = link
                records[identity(row)] = row
                accepted += 1
            LOG.info("%s: %d parsed, %d accepted", key, len(items), accepted)

    events = [records[k] for k in sorted(records)]
    data = {"schema": 1, "sources": links, "events": events}
    validate(data, today)
    return data
