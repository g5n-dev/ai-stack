"""Match dated speech synthesis features to published changes, never to a model upload."""

from __future__ import annotations

import json
import re

from .types import Feed, Observation, day, text

OMNI = "https://github.com/k2-fsa/OmniVoice"
TAG = r"v?\d{1,4}(?:\.\d{1,4}){2}"


def indextts(body: str):
    # The News list dates the release. Later Git tags can cover older models.
    for block in re.split(r"(?m)^- ", body)[1:]:
        title, _, lines = block.partition("\n")
        hit = re.fullmatch(
            r"(20\d\d/\d\d/\d\d) (?:🔥 )?We release (IndexTTS-\d+(?:\.\d+)*)[.!]?", text(title)
        )
        if not hit:
            continue
        date = day(hit[1].replace("/", "-"))
        if not date:
            continue
        for line in lines.splitlines():
            if line and not line.startswith("  "):
                break
            detail = text(line)
            if not detail.startswith("- Speaking speed control via duration_factor"):
                continue
            note = "同一句旁白，镜头只有三秒，怎么放得下？IndexTTS 可以调节朗读时长。"
            if re.search(r"\(0\.5x[–-]2\.0x duration\)", detail):
                note += "这版可以把时长调到原来的 0.5 至 2 倍。"
            yield Observation(date, "tempo", hit[2], note, title + " " + detail, family="IndexTTS")
            break


def omnivoice(body: str):
    # These are software features. A library tag is not a new checkpoint.
    data = json.loads(body)
    if not isinstance(data, list):
        raise ValueError("expected a public release list")
    for row in data:
        if (
            not isinstance(row, dict)
            or row.get("draft") is not False
            or row.get("prerelease") is not False
        ):
            continue
        tag, stamp, changes = (row.get(k) for k in ("tag_name", "published_at", "body"))
        if not isinstance(tag, str) or not re.fullmatch(TAG, tag):
            continue
        url = f"{OMNI}/releases/tag/{tag}"
        if row.get("html_url") != url or not isinstance(changes, str):
            continue
        if not isinstance(stamp, str) or not re.fullmatch(
            r"20\d\d-\d\d-\d\dT\d\d:\d\d:\d\dZ", stamp
        ):
            continue
        date = day(stamp[:10])
        if not date:
            continue
        for line in changes.splitlines():
            if not line.startswith(("* ", "- ")):
                continue
            detail = text(line[2:]).partition(" by @")[0]
            if (
                detail.startswith("Expose pad_duration and fade_duration")
                and "fade-in/out and silence padding" in detail
            ):
                kind = "fade"
                note = "一句话落下，尾音可以慢慢收住。OmniVoice 新增淡入淡出和静音时长的控制参数。"
            elif (
                detail.startswith("Add opt-in text normalization (numbers, dates, currency)")
                and "normalize_text=True" in detail
            ):
                kind = "pronounce"
                note = "“12”怎么念？OmniVoice 可在朗读前按数字、日期和金额分别处理文本。"
            else:
                continue
            model = f"OmniVoice {tag}"
            yield Observation(
                date, kind, model, note, f"{stamp} {model} {detail}", url=url, family="OmniVoice"
            )


FEEDS = {
    "indextts": Feed(
        "https://raw.githubusercontent.com/index-tts/index-tts/main/README.md",
        indextts,
        "https://github.com/index-tts/index-tts#-news",
    ),
    "omnivoice": Feed(
        "https://api.github.com/repos/k2-fsa/OmniVoice/releases?per_page=20",
        omnivoice,
        article=re.escape(OMNI) + "/releases/tag/" + TAG,
    ),
}
