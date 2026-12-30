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
    soup = BeautifulSoup(body, "lxml")
    title = soup.select_one("header h1")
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
        # Scope the additional capability to the product. Dates always
        # come from the article, never the date of the sitemap crawl.
        paragraphs = (text(p.get_text(" ")) for p in soup.find_all("p"))
        for detail in paragraphs:
            if model[1] == "Seed" and "visual and video understanding" in detail:
                kind = "vision"
                note = "豆包 Seed 展示了看图和理解视频的能力。画面里发生了什么，可以直接问。"
            elif (
                model[1] == "Seedream" and "pixel-level" in detail.lower() and "unedited" in detail
            ):
                kind = "portrait"
                note = "Seedream 可以在多次编辑时尽量保留没动过的区域。试着只换背景，看看人物细节。"
            elif model[1] == "Seedance" and "four input modalities" in detail:
                kind = "motion"
                note = "Seedance 可以把文字、图片、声音和视频参考放到同一段创作里。"
            else:
                continue
            yield Observation(
                day(stamp), kind, model[1] + " " + model[2], note, detail, family=model[1]
            )
            break


FEED = Feed(INDEX, parse, article=ARTICLE)
