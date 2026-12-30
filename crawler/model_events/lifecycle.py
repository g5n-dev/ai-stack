"""Read dated product and API notices. A suggested replacement is not a redirect."""

from __future__ import annotations

import re

from bs4 import BeautifulSoup

from .types import MONTH, Feed, Observation, day, sections, text


def openai_models(body: str):
    # Only the *past* table proves service has actually stopped. Future
    # deadlines in the other table are suitable for a notice, never a death.
    for heading, block in sections(body, r"^## (.+)$"):
        past = heading[1] == "Past deprecations"
        if not past and heading[1] != "Upcoming deprecations":
            continue
        for line in block.splitlines():
            if not line.startswith("|"):
                continue
            cells = [s.strip() for s in line.strip("|").split("|")]
            if len(cells) != (4 if past else 5):
                continue
            closed, notice = day(cells[0]), day(cells[-1])
            if not closed or (not past and (cells[2] != "Deprecated" or not notice)):
                continue
            # The next column is an upgrade option and may even stay live.
            for name in re.findall(r"\x60([a-z][a-z0-9.-]{2,77})\x60", cells[1]):
                if not name.startswith(("gpt-", "chatgpt-", "o1-", "o3-", "codex-", "sora-")):
                    continue
                if past:
                    yield Observation(
                        closed, "shutdown", name, "OpenAI 已关闭这个 API 标识，历史分数保留。", line
                    )
                else:
                    yield Observation(
                        notice,
                        "sunset",
                        name,
                        "OpenAI 已发布此接口的迁移通知，请核对最新期限。",
                        line,
                    )


def chat_retirements(body: str):
    # The consumer product may retire before or after the API alias.
    article = BeautifulSoup(body, "lxml").find("article")
    for paragraph in article.find_all("p") if article else ():
        line = text(paragraph.get_text(" ", strip=True))
        match = re.match(
            rf"^(GPT-[\w.-]+)(?: and additional models)? (?:were|was) "
            rf"(?:deprecated|retired) in ChatGPT on ({MONTH})\.",
            line,
        )
        if match:
            yield Observation(
                day(match[2]),
                "retire",
                match[1],
                "这个型号从 ChatGPT 退场。API 的退役时间请另查接口公告。",
                line,
            )


def claude_api(body: str):
    for line in body.splitlines():
        if not line.startswith("| claude-"):
            continue
        cells = [text(s) for s in line.strip("|").split("|")]
        if len(cells) != 4:
            continue
        model, status, notice, closed = cells
        if status not in {"Deprecated", "Retired"} or not re.fullmatch(r"claude-[a-z0-9-]+", model):
            continue
        if day(notice):
            yield Observation(
                day(notice),
                "sunset",
                model,
                "Claude API 将此版本列为待退役，开发者可着手迁移。",
                line,
            )
        if status == "Retired" and day(closed):
            yield Observation(
                day(closed), "shutdown", model, "此版本在 Claude API 的服务已结束。", line
            )


def gemini_api(body: str):
    # The table explicitly says earliest possible shutdown. Never treat it as
    # proof. Follow only explicit effective-date redirect statements.
    for block in re.split(r"\n\s*\n", body):
        line = text(re.sub(r"^> ?", "", block, flags=re.M))
        route = re.search(
            rf"Effective ({MONTH}), API requests to (gemini-[\w.-]+) "
            r"from existing projects automatically route to (gemini-[\w.-]+)\b",
            line,
        )
        if route:
            yield Observation(
                day(route[1]),
                "transfer",
                route[2],
                f"存量项目的调用改由 {route[3]} 处理。新项目请先查看适用范围。",
                route[0],
                to=route[3],
            )


def grok_api(body: str):
    # Do not use the current year for a heading containing only a month.
    for row in body.splitlines():
        line = text(row)
        match = re.match(
            rf"^(grok-[\w.-]+) reached end of life on ({MONTH}) "
            r"and is no longer served on the API\.",
            line,
        )
        if match:
            yield Observation(
                day(match[2]), "shutdown", match[1], "该型号已结束在 xAI 接口的服务。", line
            )


FEEDS = {
    "openai-endpoints": Feed(
        "https://developers.openai.com/api/docs/deprecations.md",
        openai_models,
        "https://developers.openai.com/api/docs/deprecations/",
    ),
    "chatgpt-products": Feed(
        "https://help.openai.com/en/articles/20001051-retiring-gpt-4o-and-other-chatgpt-models",
        chat_retirements,
    ),
    "claude-endpoints": Feed(
        "https://platform.claude.com/docs/en/about-claude/model-deprecations.md",
        claude_api,
        "https://platform.claude.com/docs/en/about-claude/model-deprecations",
    ),
    "gemini-routing": Feed(
        "https://aistudio.google.com/docs/deprecations.md",
        gemini_api,
        "https://aistudio.google.com/docs/deprecations",
    ),
    "grok-endpoints": Feed(
        "https://docs.grok.com/developers/release-notes.md",
        grok_api,
        "https://docs.grok.com/developers/release-notes",
    ),
}
