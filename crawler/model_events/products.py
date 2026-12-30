"""Quota events have a product scope. Never interpret a countdown as a grant."""

from __future__ import annotations

import re
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime

from bs4 import BeautifulSoup
from lxml import etree

from .types import Feed, Observation, day, text

CHAT = "https://help.openai.com/en/articles/6825453-chatgpt-release-notes"
PUBLICATION = r"https://latent\.space/p/ainews-[a-z0-9-]{1,180}/?"
RESET = re.compile(r"\b(?:usage|rate) limits (?:were|have been) reset\b", re.I)


def chatgpt(body: str):
    article = BeautifulSoup(body, "lxml").find("article")
    stamp = heading = ""
    for part in article.find_all(["h1", "h2", "p"]) if article else ():
        line = text(part.get_text(" ", strip=True))
        if part.name == "h1":
            stamp, heading = day(line), ""
            continue
        if part.name == "h2":
            heading = line
            continue
        if not stamp:
            continue
        if (
            "Eligible Plus and Pro users now have rate-limit reset banking" in line
            and "one free reset at launch" in line
            and "Codex" in line
        ):
            yield Observation(
                stamp,
                "reset",
                "Codex",
                "符合条件的 Plus、Pro 用户可储存额度重置机会。上线时赠送一次，使用后回补额度。",
                line,
                family="GPT",
            )
        elif re.match(r"^ChatGPT (?:usage|rate) limits (?:were|have been) reset[. ]", line):
            yield Observation(
                stamp,
                "reset",
                "ChatGPT",
                "ChatGPT 公布了用量重置。涉及哪些账号、何时生效，请以公告为准。",
                line,
                family="GPT",
            )
        elif (
            heading == "Skydive in ChatGPT for Mac"
            and "With Skydive," in line
            and "point to" in line
        ):
            yield Observation(
                stamp,
                "guide",
                "ChatGPT Skydive",
                "在 Mac 上问一句“图表怎么改？”，它会指给你看。"
                "授权后，还能听你指挥直接动手。分批开放。",
                line,
                family="GPT",
            )
        elif "in ChatGPT Voice" in heading and line.startswith(
            ("We’re rolling out Live ", "We're rolling out Live ")
        ):
            name = re.search(r"Live \d+(?:\.\d+)*\b", line)
            if name:
                yield Observation(
                    stamp,
                    "voice",
                    "ChatGPT Voice / " + name[0],
                    "新版实时语音开始推送。语音、视频和屏幕共享的开放范围取决于套餐。",
                    line,
                    family="GPT",
                )
        elif (
            re.fullmatch(r"Introducing ChatGPT Images \d+(?:\.\d+)*", heading)
            and "preserving details across edits" in line
        ):
            yield Observation(
                stamp,
                "portrait",
                heading.removeprefix("Introducing "),
                "画完再改，人物还像原来的自己吗？新版改进了多轮编辑时的细节保留。",
                line,
                family="GPT",
            )


def reports(stamp: str, body: str, url: str = ""):
    # Limit the search to the actual editorial paragraphs. A code change
    # named 'reset', a user wish or a quota countdown is insufficient.
    article = BeautifulSoup(body, "lxml")
    for part in (article.find("article") or article).select("p"):
        line = " ".join(part.get_text(" ", strip=True).split())
        if (
            "OpenAI" in line
            and "ChatGPT Work/Codex banked resets" in line
            and "affected users would get replacement resets" in line
        ):
            yield Observation(
                stamp,
                "reset",
                "ChatGPT / Codex",
                "据 AINews 报道，部分储备重置次数和用量显示异常。"
                "OpenAI 表示将为受影响用户补发重置机会。",
                line,
                url=url,
                family="GPT",
            )
        elif RESET.match(line) and ("@thsottiaux" in line or "OpenAI" in line):
            yield Observation(
                stamp,
                "reset",
                "ChatGPT / Codex",
                "AINews 引述 OpenAI 消息称使用限额已重置。这里记录报道日期，个人额度请查看账户。",
                line,
                url=url,
                family="GPT",
            )


def news(body: str):
    parser = etree.XMLParser(no_network=True, resolve_entities=False, load_dtd=False)
    root = etree.fromstring(body.encode(), parser)
    for item in root.findall("./channel/item"):
        link = item.findtext("link", "").strip()
        description = item.findtext("{http://purl.org/rss/1.0/modules/content/}encoded", "")
        if not re.fullmatch(PUBLICATION, link) or "reset" not in description.lower():
            continue
        try:
            stamp = parsedate_to_datetime(item.findtext("pubDate", "")).astimezone(UTC).date()
        except (TypeError, ValueError, OverflowError):
            continue
        yield from reports(stamp.isoformat(), description, link)


def archive(body: str):
    marker = BeautifulSoup(body, "lxml").select_one("time[datetime]")
    if marker:
        stamp = datetime.fromisoformat(marker["datetime"].replace("Z", "+00:00"))
        yield from reports(stamp.astimezone(UTC).date().isoformat(), body)


FEEDS = {
    "chatgpt": Feed(CHAT, chatgpt),
    "ainews": Feed("https://latent.space/feed", news, article=PUBLICATION),
}

# These articles predate the rolling feed. Only a deliberate history import
# needs the two extra requests. Dates and claims still come from the pages.
BACKFILL = {
    "usage-recovery": Feed("https://latent.space/p/ainews-not-much-happened-today-d3b/", archive),
    "usage-reset": Feed(
        "https://latent.space/p/ainews-template-substack-style-c0d3c3f9f64c1b07/", archive
    ),
}
