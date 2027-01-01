"""First-party launch announcements. Discovery URLs never come from model output."""

from __future__ import annotations

import json
import re
from email.utils import parsedate_to_datetime
from functools import partial

from bs4 import BeautifulSoup
from lxml import etree

from .types import MONTH, Feed, Observation, day, sections, text

GROK = "https://spacexsi.com/news"
GROK_PATH = (
    r"/news/grok-(?:voice-(?:think-fast-)?|imagine-)?"
    r"\d{1,3}(?:[-.]\d{1,3}){0,3}(?:-fast)?(?:-beta)?"
)
GROK_URL = r"https://spacexsi\.com" + GROK_PATH
GEMMA = "https://gemma.ai/models/releases/"


def discover_grok(body: str, known: set[str], limit: int):
    """Latest releases first, even when the news page mixes years and product tags."""
    candidates = {}
    for a in BeautifulSoup(body, "lxml").select("a[href]"):
        path = a["href"]
        if not re.fullmatch(GROK_PATH, path):
            continue
        link = "https://spacexsi.com" + path
        if link in known:
            continue
        marker = a.select_one("time[datetime]")
        stamp = day(marker["datetime"][:10]) if marker else ""
        if stamp and stamp < "2026-01-01":
            continue
        candidates[link] = max(stamp, candidates.get(link, ""))
    yield from sorted(candidates, key=candidates.get, reverse=True)[:limit]


def grok(body: str):
    soup = BeautifulSoup(body, "lxml")
    canonical = soup.select_one('link[rel="canonical"][href]')
    heading = soup.find("h1")
    timestamp = soup.select_one("time[datetime]")
    if not (canonical and heading and timestamp and re.fullmatch(GROK_URL, canonical["href"])):
        return
    title = text(heading.get_text(" ", strip=True))
    match = re.fullmatch(
        r"(?:Introducing )?(Grok (?:Voice |Imagine )?\d+(?:\.\d+)*(?: Fast)?)( Beta)?", title
    )
    lead = heading.find_next("p")
    if not (match and lead):
        return
    intro = text(lead.get_text(" ", strip=True))
    model = match[1]
    # The publisher uses both "-4-7" for "4.7" and "voice-think-fast-2"
    # for "Voice 2.0". Do not accept another product's headline or version.
    slug = canonical["href"].removeprefix(GROK + "/").removesuffix("-beta")
    slug = slug.replace("voice-think-fast-", "voice-").replace(".", "-")
    expected = model.lower().replace(" ", "-").replace(".", "-")
    if slug not in {expected, expected.removesuffix("-0")}:
        return
    stamp = day(timestamp["datetime"][:10])
    # Reject a stale, cross-linked or repurposed page. A footer date is not a launch.
    for script in soup.select('script[type="application/ld+json"]'):
        try:
            data = json.loads(script.get_text())
        except ValueError:
            continue
        if not isinstance(data, dict) or data.get("@type") != "NewsArticle":
            continue
        if (
            data.get("headline") != title
            or not stamp
            or not str(data.get("datePublished", "")).startswith(stamp + "T")
        ):
            return
        launch = title.startswith("Introducing ") or bool(
            re.search(rf"\b(?:introducing|launching|releasing) {re.escape(model)}\b", intro, re.I)
        )
        if not launch and not re.search(r"\bnow available\b", intro, re.I):
            return
        beta = bool(
            match[2]
            or re.search(
                rf"\b{re.escape(model)}(?: is)?(?: now)?(?: available)?(?: in| into)? beta\b",
                intro,
                re.I,
            )
        )
        if not beta and (
            canonical["href"].endswith("-beta")
            or re.search(r"\b(?:beta|preview|early access)\b", intro, re.I)
        ):
            return
        note = (
            "官方宣布推出测试版，开放范围以开发者说明为准。"
            if beta
            else "官方发布模型介绍，详见原始公告。"
        )
        kind = "preview" if beta else "launch" if launch else "access"
        if kind == "access":
            note = "官方宣布该版本已开放使用。"
        yield Observation(
            stamp,
            kind,
            model + (" Beta" if beta else ""),
            note,
            f"{title}. {intro}",
            url=canonical["href"],
        )
        return


def gemma(body: str):
    for header in BeautifulSoup(body, "lxml").find_all("h2"):
        stamp = day(header.get_text(strip=True).rstrip("¶"))
        block = header.find_next_sibling()
        if not (stamp and block and block.name in {"p", "ul"}):
            continue
        for node in block.find_all("li") if block.name == "ul" else [block]:
            proof = text(node.get_text(" ", strip=True)).replace(" .", ".")
            match = re.fullmatch(
                r"Release of ([A-Za-z]*Gemma(?: \d+(?:\.\d+)?)?"
                r"(?: \d+[BM] Unified| for Biomedicine| - MTP)?)"
                r"(?:(?: in | for )[\w ().,+/-]+)?\.",
                proof,
            )
            if match:
                yield Observation(
                    stamp, "launch", match[1], "Google 模型发布记录。具体参数版本见原文。", proof
                )


# Only the vendor's own model families and explicit introductions. No compatibility
# posts, benchmarks, case studies, deprecation notices or third-party launches.
RSS = {
    "openai-news": (
        "https://openai.com/news/rss.xml",
        r"https://openai\.com/index/",
        r"Introducing ((?:GPT(?:-Live)?-?\d+(?:\.\d+)*(?: [A-Z][a-zA-Z0-9]+)?"
        r"|Sora \d+(?:\.\d+)*|GPT Image \d+(?:\.\d+)*))(?: with [\w -]+)?",
        "OpenAI",
    ),
    "deepmind-news": (
        "https://deepmind.google/blog/rss.xml",
        r"https://deepmind\.google/blog/",
        r"Introducing ((?:Gemini|Veo|Lyria|Imagen)(?: [A-Z0-9][a-zA-Z0-9.]+| \d+(?:\.\d+)?){1,3})",
        "Google DeepMind",
    ),
    "mistral-news": (
        "https://mistral.ai/news/rss",
        r"https://mistral\.ai/news/",
        r"(?:Introducing )?((?:Mistral|Voxtral|Ministral|Codestral|Devstral|Pixtral)"
        r"(?: \d+(?:\.\d+)*| [A-Z][a-z0-9]+){1,3})\.?",
        "Mistral",
    ),
}
SLUG = r"[a-z0-9][a-z0-9-]{1,184}/?"


def rss(body: str, *, publisher: str):
    _, base, model_re, name = RSS[publisher]
    parser = etree.XMLParser(no_network=True, resolve_entities=False, load_dtd=False)
    root = etree.fromstring(body.encode(), parser)
    if root.getroottree().docinfo.doctype:
        return
    for entry in root.findall("./channel/item"):
        link = entry.findtext("link", "").strip()
        title = text(entry.findtext("title", "")).replace("‑", "-").replace("–", "-")
        match = re.fullmatch(model_re, title)
        if not (match and re.fullmatch(base + SLUG, link)):
            continue
        try:
            issued = parsedate_to_datetime(entry.findtext("pubDate", ""))
        except (TypeError, ValueError, OverflowError):
            continue
        if not issued or not issued.tzinfo:
            continue
        description = text(entry.findtext("description", ""))
        if re.search(
            r"\b(?:coming soon|upcoming|will launch|not yet|not available|later this year)\b",
            description,
            re.I,
        ):
            continue
        preview = bool(
            re.search(r"\b(?:beta|preview|early access)\b", title + " " + description[:160], re.I)
        )
        model = match[1].rstrip(".")
        if not title.startswith("Introducing ") and model not in description:
            continue
        note = name + (" 发布了预览版公告。" if preview else " 发布了模型介绍。")
        yield Observation(
            issued.date().isoformat(),
            "preview" if preview else "launch",
            model,
            note,
            f"{title.rstrip('.')}. {description}".rstrip(". "),
            url=link,
        )


def changelog(body: str, *, publisher: str):
    for stamp, section in sections(body, rf"^(?:## |\*\*)({MONTH})(?:\*\*)?\s*$"):
        date = day(stamp[1])
        if not date:
            continue
        for mark, details in sections(section, r"^#{2,3} ([^\n]+)$"):
            title = text(mark[1])
            lead = text(details.partition("\n\n")[0]).lstrip("- ")
            if not lead or re.search(
                r"\b(?:deprecated|will be|no longer|unavailable|not available|"
                r"coming soon|retir\w+)\b",
                lead,
                re.I,
            ):
                continue
            if publisher == "ltx" and re.fullmatch(r"LTX-\d+(?:\.\d+)*", title):
                if lead.startswith(f"New {title} models for "):
                    yield Observation(date, "launch", title, "LTX 发布新的视频生成模型。", lead)
            elif publisher == "bfl" and re.fullmatch(
                r"FLUX (?:\d+(?:\.\d+)* (?:Image|Video)(?: Klein)?|Video Upscale V\d+)", title
            ):
                if lead.startswith(title + " is now "):
                    yield Observation(
                        date, "access", title, "Black Forest Labs 宣布开放该版本。", lead
                    )
            elif publisher == "elevenlabs" and re.fullmatch(
                r"(?:Dubbing|Voice Design|Voice Changer|Eleven|Scribe) v\d+(?:\.\d+)*", title
            ):
                if re.match(re.escape(title) + r"(?: \([\w.]+\))? is (?:now )?available ", lead):
                    yield Observation(
                        date, "access", title, "ElevenLabs 开放该版本，适用范围见原始日志。", lead
                    )
            elif publisher == "deepgram":
                model = title.partition(":")[0]
                if re.fullmatch(
                    r"(?:Flux STT|Aura|Nova) v\d+(?:\.\d+)*", model
                ) and lead.startswith(f"Deepgram {model} adds new "):
                    yield Observation(date, "launch", model, "Deepgram 公布了新的语音模型。", lead)


FEEDS = {
    "grok-news": Feed(GROK, grok, article=GROK_URL),
    "gemma": Feed(GEMMA, gemma),
    **{
        key: Feed(url, partial(rss, publisher=key), article=base + SLUG)
        for key, (url, base, _, _) in RSS.items()
    },
    **{
        key: Feed(url + ".md", partial(changelog, publisher=key), link=url)
        for key, url in {
            "ltx": "https://docs.ltx.io/changelog",
            "bfl": "https://docs.bfl.ml/release-notes",
            "elevenlabs": "https://elevenlabs.io/docs/changelog",
            "deepgram": "https://developers.deepgram.com/changelog",
        }.items()
    },
}
