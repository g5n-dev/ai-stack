"""Collectors for dated release notes, publisher announcements and open weights."""

from __future__ import annotations

import re

from bs4 import BeautifulSoup

from .types import MONTH, Feed, Observation, day, sections, text


def openai(body: str):
    # A single header can name multiple models. Require a precise subject
    # in the first sentence as well; tags alone are not an announcement.
    for month, block in sections(body, r"^### [A-Za-z]+, (20\d\d)$"):
        for heading, entry in sections(block, r"^#### ([A-Z][a-z]{2} \d{1,2})$"):
            stamp = day(f"{heading[1]} {month[1]}")
            meta, _, prose = entry.partition("\n")
            names = re.findall(r"Model: ([a-z][a-z0-9.-]+)", meta)
            line = text(prose.split("\n\n", 1)[0])
            if not names or not line:
                continue
            for name in dict.fromkeys(names):
                pattern = re.escape(name).replace(r"\-", r"[ -]")
                if re.match(
                    rf"{pattern} is (?:now )?available in (?:the )?(?:Responses|Chat Completions)",
                    line,
                    re.I,
                ):
                    yield Observation(
                        stamp,
                        "launch",
                        name,
                        "OpenAI 开放该型号的 API 调用，支持范围见发布说明。",
                        line,
                    )
                elif re.match(rf"{pattern} now supports\b", line, re.I):
                    yield Observation(
                        stamp,
                        "boost",
                        name,
                        "这个版本新增了接口能力，用法及限制见 OpenAI 更新日志。",
                        line,
                    )
                price = re.search(rf"\b{pattern} costs (\d{{1,2}})% less\b", line, re.I)
                if price and not re.search(
                    r"\b(?:than|versus|compared|estimate|up to)\b", line, re.I
                ):
                    yield Observation(
                        stamp, "price", name, f"OpenAI 公布该型号的调用价格下调 {price[1]}%。", line
                    )


def anthropic(body: str):
    for heading, section in sections(body, rf"^### ({MONTH})$"):
        for row in section.splitlines():
            if not row.startswith("* "):
                continue
            line = text(row)
            launch = re.match(
                r"We(?:['’]ve)? (?:launched|released|introduced) "
                r"(Claude (?:[A-Za-z]+ \d+(?:\.\d+)*|\d+(?:\.\d+)* [A-Za-z]+))(?=[, (]|$)",
                line,
            )
            if launch:
                preview = "preview" in line.split(",", 1)[0].lower()
                yield Observation(
                    day(heading[1]),
                    "preview" if preview else "launch",
                    launch[1],
                    "Anthropic 公布预览版本，开放范围见公告。"
                    if preview
                    else "Anthropic 发布新版本，可在 Claude 平台查阅接入方式。",
                    line,
                )


def google(body: str):
    for heading, section in sections(body, rf"^## ({MONTH})(?: \{{[^}}]+\}})?$"):
        for block in re.split(r"^\* +", section, flags=re.M):
            first = block.split("\n\n", 1)[0].strip()
            line = text(first)
            if not re.match(r"Released |^.{1,128}: Released\b", line):
                continue
            model = re.search(r"\x60((?:gemini|veo|gemma|lyria)-[a-z0-9.-]+)\x60", first)
            if not model or not line.startswith(
                ("Released " + model[1], "Gemini ", "Veo ", "Gemma ", "Lyria ")
            ):
                continue
            if re.search(r"\b(?:deprecat\w+|shut down|replac\w+)\b", line, re.I):
                continue
            preview = "preview" in model[1] or "in preview" in line.lower()
            yield Observation(
                day(heading[1]),
                "preview" if preview else "launch",
                model[1],
                "Google 开放模型预览，接口或能力还可能调整。"
                if preview
                else "该版本出现在 Gemini API 的发布记录中。",
                line,
            )


def deepseek(body: str):
    for heading, section in sections(body, r"^## 时间[:：] *(20\d\d-\d\d-\d\d)$"):
        for name, detail in sections(section, r"^### (.+)$"):
            title = text(name[1])
            if title == "开放自研搜索 API" and "DeepSeek 搜索引擎" in detail:
                yield Observation(
                    heading[1],
                    "search",
                    "DeepSeek Search API",
                    "DeepSeek 将自研搜索引擎开放给开发者，程序可以直接检索网页。",
                    title + " " + detail,
                    family="DeepSeek",
                )
            elif (
                title == "Search API 支持图片搜索" and "以图搜图" in detail and "指定区域" in detail
            ):
                yield Observation(
                    heading[1],
                    "search",
                    "DeepSeek Image Search",
                    "只想找照片里的椅子？DeepSeek 搜索 API 支持以图搜图，也可以只圈出一角。",
                    title + " " + detail,
                    family="DeepSeek",
                )
            elif title == "发布全家桶应用 API" and "ASR" in detail and "TTS" in detail:
                line = next(
                    (row for row in detail.splitlines() if "ASR" in row and "TTS" in row), ""
                )
                if line:
                    yield Observation(
                        heading[1],
                        "voice",
                        "DeepSeek ASR / TTS",
                        "DeepSeek 开放语音识别和合成接口。能把声音转成文字，再把回复念出来。",
                        title + " " + line,
                        family="DeepSeek",
                    )
            match = re.fullmatch(r"(DeepSeek-[A-Za-z0-9.-]+) (发布|更新|预览)", title)
            if not match:
                continue
            kind, note = {
                "发布": ("launch", "DeepSeek 发布了这个版本，可查阅官方列出的适用任务。"),
                "更新": ("boost", "这个版本有新变化，用法与兼容性详见 DeepSeek 更新日志。"),
                "预览": ("preview", "DeepSeek 开放预览，正式版可能继续调整。"),
            }[match[2]]
            yield Observation(heading[1], kind, match[1], note, title)
            for part in detail.splitlines():
                if part.startswith(match[1] + " ") and "操作电脑" in part and "读取屏幕" in part:
                    yield Observation(
                        heading[1],
                        "guide",
                        match[1] + " Computer Use",
                        "得到授权后，DeepSeek 能借助 Agent 框架读取屏幕、操作电脑，完成多步任务。",
                        part,
                        family="DeepSeek",
                    )
                if re.search(re.escape(match[1]) + r" 上线，API 价格(?:同步)?下调", part):
                    yield Observation(
                        heading[1], "price", match[1], "新版本上线，API 价格同步下调。", part
                    )


def zai(body: str):
    for heading, content in sections(body, r"^\*\*(20\d\d-\d\d-\d\d)\*\*$"):
        title = text(content.partition("\n")[0])
        if re.fullmatch(r"GLM-[A-Za-z0-9.-]+", title):
            yield Observation(
                heading[1], "launch", title, "智谱在模型发布页公布了这一版本。", title
            )


def minimax(body: str):
    for heading, content in sections(body, r"^## (\d{4}) 年 (\d{1,2}) 月 (\d{1,2}) 日$"):
        card = re.search(r"^\> \[card\] \[(MiniMax[ \w.-]+)\]", content, re.M)
        if card:
            stamp = "-".join(n.zfill(2) for n in heading.groups())
            opened = "开源" in content and "未开源" not in content and "即将开源" not in content
            yield Observation(
                stamp,
                "open" if opened else "launch",
                card[1],
                "MiniMax 公布开源版本，权重和许可请查看发布页。"
                if opened
                else "MiniMax 在开放平台公布了这个版本。",
                re.sub(r"^> ?", "", content, flags=re.M),
            )


def kimi(body: str):
    for card in BeautifulSoup(body, "lxml").select(".card-body"):
        heading = card.select_one("h2.card-title")
        stamp = card.select_one(".card-date")
        if heading and stamp:
            line = text(heading.get_text(" "))
            if line == "Agent Swarm":
                yield Observation(
                    day(stamp.get_text()),
                    "swarm",
                    "Kimi Agent Swarm",
                    "拆开大问题，并行查资料，再合成一份答案。Kimi 公开了多智能体协作的方式。",
                    line,
                    family="Kimi",
                    url="https://www.kimi.com/en/blog/agent-swarm",
                )
            if re.fullmatch(r"Kimi K\d+(?:\.\d+)*(?: (?:Pro|Flash|Thinking))?", line):
                yield Observation(
                    day(stamp.get_text()), "launch", line, "月之暗面发布了该版本的技术介绍。", line
                )


def repository(body: str):
    for stamp, desc in re.findall(r"^[-*] (20\d\d[.-]\d{1,2}[.-]\d{1,2}): (.+)$", body, re.M):
        line = text(desc)
        weights = re.match(r"(Qwen[\w.-]+) is now available on Hugging Face Hub", line)
        launch = re.search(
            r"(?:We (?:are launching|release|have released)|Released) (?:the )?"
            r"((?:Qwen|MOSS-)[a-zA-Z0-9.-]+)(?=[, ]|$)",
            line,
        )
        multiple = re.match(
            r"^(Qwen[\w.-]+(?:, (?:and )?Qwen[\w.-]+)+) are (?:released|now available)", line
        )
        if multiple and "huggingface.co/collections/Qwen/" in desc:
            for name in re.findall(r"Qwen[\w.-]+", multiple[1]):
                yield Observation(
                    day(stamp),
                    "open",
                    name,
                    "千问在同一批次开放多个尺寸的权重，具体许可和部署条件见模型卡。",
                    line,
                )
        elif weights:
            yield Observation(
                day(stamp),
                "open",
                weights[1],
                "发布方已在 Hugging Face 提供该版本，使用前请核对许可。",
                line,
            )
        elif launch:
            name = launch[1].rstrip(".")
            opened = "huggingface.co/" in desc and name.startswith(
                ("MOSS-", "Qwen3-TTS", "Qwen3-ASR")
            )
            yield Observation(
                day(stamp),
                "open" if opened else "launch",
                name,
                "项目仓库公布新权重和获取方式。"
                if opened
                else "发布方在项目更新记录中宣布了新版本。",
                line,
            )


FEEDS = {
    "openai": Feed(
        "https://developers.openai.com/api/docs/changelog.md",
        openai,
        "https://developers.openai.com/api/docs/changelog",
    ),
    "claude": Feed(
        "https://platform.claude.com/docs/en/release-notes/overview.md",
        anthropic,
        "https://platform.claude.com/docs/en/release-notes/overview",
    ),
    "gemini": Feed(
        "https://aistudio.google.com/docs/changelog.md",
        google,
        "https://aistudio.google.com/docs/changelog",
    ),
    "deepseek": Feed(
        "https://api-docs.deepseek.com/zh-cn/updates.md",
        deepseek,
        "https://api-docs.deepseek.com/zh-cn/updates/",
    ),
    "glm": Feed(
        "https://docs.z.ai/release-notes/new-released.md",
        zai,
        "https://docs.z.ai/release-notes/new-released",
    ),
    "minimax": Feed(
        "https://platform.minimax.cn/docs/release-notes/models.md",
        minimax,
        "https://platform.minimax.cn/docs/release-notes/models",
    ),
    "kimi": Feed(
        "https://www.kimi.com/blog/",
        kimi,
        article=r"https://www\.kimi\.com/(?:blog/|en/blog/agent-swarm)",
    ),
}
for repo in (
    "QwenLM/Qwen3.5",
    "QwenLM/Qwen4",
    "QwenLM/Qwen3-TTS",
    "QwenLM/Qwen3-ASR",
    "QwenLM/Qwen-Image",
    "OpenMOSS/MOSS-TTS",
):
    FEEDS[repo.split("/")[-1].lower()] = Feed(
        f"https://raw.githubusercontent.com/{repo}/main/README.md",
        repository,
        f"https://github.com/{repo}#news",
    )
