"""Discover new ByteDance release articles. Sitemap modification times are not releases."""

from __future__ import annotations

import re
from collections.abc import Iterator

from bs4 import BeautifulSoup

from .types import Feed, Observation, day, text

INDEX = "https://seed.bytedance.com/sitemap.xml"
HOST = "https://seed.bytedance.com"
SLUG = r"[a-z0-9][a-z0-9-]{1,179}"
ARTICLE = rf"https://seed\.bytedance\.com/en/blog/{SLUG}"


def discover(index: str, known: set[str], limit: int) -> Iterator[str]:
    emitted: set[str] = set()
    # Treat URLs in an external document as data. Always reconstruct the
    # URL from the fixed host and one plain path component, without redirects.
    for slug in re.findall(r"<loc>https://seed\.bytedance\.com/blog/(" + SLUG + r")</loc>", index):
        if not re.search(r"(?:^|-)(?:seed|seedance|seedream)-?\d+-\d+", slug):
            continue
        link = f"{HOST}/en/blog/{slug}"
        if link not in known and link not in emitted:
            yield link
            emitted.add(link)
            if len(emitted) >= limit:
                break


def parse(body: str):
    title = BeautifulSoup(body, "lxml").select_one("header h1")
    if not title:
        return
    header = title.find_parent("header")
    stamp = next((s for s in header.stripped_strings if day(s)), "")
    line = text(title.get_text(" ", strip=True))
    model = re.search(r"\b(Seed(?:ance|ream)?)\s*(\d+\.\d+(?: (?:Pro|Lite|Flash))?)\b", line, re.I)
    if stamp and model and re.search(r"\b(?:introducing|released?|launch)\b", line, re.I):
        yield Observation(
            day(stamp),
            "launch",
            model[1] + " " + model[2],
            "字节 Seed 团队公布了新版本与适用场景。",
            line,
        )


FEED = Feed(INDEX, parse, article=ARTICLE)
