"""Discover recurring named terms without treating every headline token as a topic."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from datetime import datetime, timedelta
from typing import Any

from ai_stack.tag_taxonomy import normalize_tags
from ai_stack.topic_groups import without_namesakes
from processor.intelligence import canonical_events
from processor.trend_comparison import compare_topic, comparison_basis

# Use only bounded technical phrases, versioned names and distinctive identifiers.
# A new product does not need to be in the tag taxonomy before it can surface.
_NAMED = re.compile(
    r"(?<![A-Za-z0-9])(?:"
    r"[A-Z][A-Z0-9]{1,8}-[A-Z][A-Z0-9]{1,11}\b"
    r"|(?:Gemini Live(?: Duplex)?|[A-Z][a-zA-Z]{1,20})[- ]\d+(?:\.\d+){0,3}[A-Za-z]?\b"
    r"|[A-Z][a-z]+(?:[A-Z][a-zA-Z0-9]*)+\b|[A-Z]{2,9}\d*\b)"
    r"(?![A-Za-z0-9]|\.\d)",  # Never publish a version fragment like GPT6 for GPT6.3Astra.
    re.ASCII,
)
_PHRASES = (
    "Claude Code",
    "Claude",
    "Anthropic",
    "OpenAI",
    "ChatGPT",
    "Gemini",
    "Grok",
    "DeepSeek",
    "Qwen",
    "Mistral",
    "Codex",
    "llama.cpp",
    "Llama",
    "Cursor",
    "OpenClaw",
    "GPT",
    "KV Cache",
    "Open Weights",
    "LLM Inference",
    "Foundation Model",
    "Long-Horizon",
    "Test-Time",
    "Self-Distillation",
    "On-Policy",
    "Diffusion",
    "Reasoning",
    "Transformer",
    "Vibe Coding",
    "推理加速",
    "具身智能",
    "向量数据库",
    "智能体记忆",
    "端侧模型",
    "世界模型",
)
_EXACT = {name.casefold(): name for name in _PHRASES}
_EXACT.update({"foundation models": "Foundation Model", "transformers": "Transformer"})
_PHRASE = re.compile(
    r"(?<![a-z0-9])(?:" + "|".join(map(re.escape, _EXACT)) + r")(?![a-z0-9])",
    re.IGNORECASE | re.ASCII,
)
_NOISE = frozenset(
    {
        "AI",
        "HN",
        "YC",
        "LLM",
        "ML",
        "PDF",
        "API",
        "IT",
        "CEO",
        "US",
        "UK",
        "EU",
        "GitHub",
        "KV",
        "USD",
        "AInews",
        "AINews",
        "RSS",
        "HTTP",
        "HTTPS",
        "URL",
        "S26",
        "UI",
        "UX",
        "GPT",
        "VS",
        "AGI",
        "ID",
        "FAQ",
        "AWS",
        "PR",
        "OS",
        "AM",
        "PM",
        "TOP",
        "AgentCore",
        "MIT",  # Academic publisher and software licence share this acronym.
        "GiB",
        "MiB",
        "KB",
        "MB",
        "GB",
        "TB",
        "GHz",
        "MHz",
        "RAM",
        "RL",
        "MLLM",
        "RLHF",
        "NLP",
        "CV",
        "VLM",
        "SOTA",
    }
)


def keywords(title: str) -> list[str]:
    title = re.sub("[‐‑‒–—]", "-", without_namesakes(title))
    phrases = [_EXACT[m[0].casefold()] for m in _PHRASE.finditer(title)]
    names = [
        m[0]
        for m in _NAMED.finditer(title)
        if not re.match(r"(?:Part|Vol|Version|Chapter|Episode|Week|Day|Top|Under|Over|AI) \d", m[0])
    ]
    return normalize_tags([t for t in phrases + names if t not in _NOISE], limit=12)


def keyword_events(
    events: Iterable[Mapping[str, Any]], *, cutoff: datetime
) -> list[dict[str, Any]]:
    """Use a common event pool for the discovery list and interactive chart."""
    canonical = [
        event
        for event in canonical_events(events)
        if datetime.fromisoformat(event["occurred_at"]) <= cutoff
    ]
    # A registered topic already has a reviewed set of matching events. Never
    # expand that set with an independent headline hit solely in the word chart.
    subjects = {name for event in canonical for name in event["topics"]}
    result = []
    for event in canonical:
        names = [*event["topics"], *(t for t in keywords(event["title"]) if t not in subjects)]
        result.append({**event, "topics": names})
    return sorted(result, key=lambda e: (e["occurred_at"], e["event_id"]))


def chart_rows(events: list[dict[str, Any]], cutoff: datetime) -> Iterable[dict[str, Any]]:
    # Two complete 30-day windows, with no raw source text or external URLs.
    for event in events:
        if datetime.fromisoformat(event["occurred_at"]) >= cutoff - timedelta(days=60):
            yield {
                "at": event["occurred_at"],
                "title": event["title"],
                "url": event["internal_url"],
                "source": event["source"],
                "terms": event["topics"],
                "kind": event.get("evidence_kind", "article"),
            }


def keyword_summary(
    name: str, first: str, basis: Mapping[str, Any], start: datetime
) -> dict[str, Any]:
    """Keep archive novelty separate from a change in comparable channel share."""
    counts = basis["current"]["topics"].get(name, {})
    count = sum(counts.values())
    previous = sum(basis["previous"]["topics"].get(name, {}).values())
    change = compare_topic(name, basis)
    state = change["state"]
    if state == "new":
        state = "emerging" if datetime.fromisoformat(first) >= start else "returning"
    elif state == "insufficient" or count < 3:
        state = "watch"
    return {
        "name": name,
        "state": state,
        "first": first,
        "current": count,
        "previous": previous,
        "sources": len(counts),
        "delta_pp": change["delta_pp"],
    }


def discover(
    events: list[dict[str, Any]], *, cutoff: datetime, duration: timedelta
) -> list[dict[str, Any]]:
    """Rank new terms separately from existing subjects and single observations."""
    start = cutoff - duration
    basis = comparison_basis(events, cutoff=cutoff, duration=duration)
    first: dict[str, str] = {}
    for event in events:
        for term in event["topics"]:
            first[term] = min(first.get(term, event["occurred_at"]), event["occurred_at"])

    candidates = [
        keyword_summary(name, first[name], basis, start) for name in basis["current"]["topics"]
    ]

    # Reserve room for early discoveries even if established topics dominate volume.
    candidates.sort(key=lambda x: (-x["current"], -x["sources"], x["name"]))
    selected = []
    for state, limit in (
        ("emerging", 12),
        ("rising", 12),
        ("returning", 12),
        ("cooling", 8),
        ("steady", 20),
        ("watch", 16),
    ):
        group = [row for row in candidates if row["state"] == state]
        if state in ("rising", "cooling"):
            group.sort(key=lambda x: -abs(x["delta_pp"]))
        elif state == "watch":
            # First sightings, then the strongest evidence. Break ties by
            # freshness so the first page is not dominated by A–G titles.
            group.sort(
                key=lambda x: (
                    datetime.fromisoformat(x["first"]) < start,
                    -x["current"],
                    -x["sources"],
                    -datetime.fromisoformat(x["first"]).timestamp(),
                )
            )
        selected.extend(group[:limit])
    # Keep the volume ranking accurate even when a state-specific list is full.
    names = {item["name"] for item in selected}
    return selected + [item for item in candidates[:20] if item["name"] not in names]
