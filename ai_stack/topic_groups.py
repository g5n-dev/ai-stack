"""Separate technical subjects from the original publisher and archive metadata."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from .tag_taxonomy import normalize_tags

GROUPS = Path(__file__).resolve().parents[1] / "blog" / "data" / "topic_groups.yaml"
GLOSSARY = GROUPS.with_name("topic_glossary.yaml")


@lru_cache(maxsize=1)
def _namesakes() -> dict[str, re.Pattern[str]]:
    rules = json.loads(GROUPS.with_name("model_namesakes.json").read_text(encoding="utf-8"))
    return {term: re.compile(pattern, re.ASCII | re.I) for term, pattern in rules.items()}


def without_namesakes(text: str) -> str:
    """Only mask name spans in matching input. Keep the original text for display/search."""
    for pattern in _namesakes().values():
        text = pattern.sub(" ", text)
    return text


def _subject_evidence(title: str, quote: str) -> tuple[str, str, set[str]]:
    # An archived tag may originate from the person's first name. Keep it if
    # another mention independently names the model, even in the same sentence.
    excluded = set()
    for term, pattern in _namesakes().items():
        title, n = pattern.subn(" ", title)
        quote, m = pattern.subn(" ", quote)
        if (n or m) and not re.search(
            rf"\b{re.escape(term)}\b", title + "\n" + quote, re.ASCII | re.I
        ):
            excluded.add(term)
    return title, quote, excluded


@lru_cache(maxsize=1)
def _glossary() -> dict[str, dict[str, str]]:
    """Curated definitions are also used by Hugo's catalog and keyword explorer."""
    entries = yaml.safe_load(GLOSSARY.read_text(encoding="utf-8"))
    definitions = {}
    slugs: set[str] = set()
    for term, entry in entries.items():
        if slug := entry.get("slug"):
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in slugs:
                raise ValueError(f"Invalid or duplicate subject path: {slug}")
            slugs.add(slug)
        intro = entry["intro"]
        if not isinstance(intro, str) or not 1 <= len(intro.strip()) <= 160:
            raise ValueError(f"Invalid definition for {term}")
        definitions[term] = {**entry, "intro": intro.strip()}
    return definitions


def topic_intro(term: str) -> str:
    return _glossary().get(term, {}).get("intro", "")


def topic_kind(term: str) -> str:
    """Semantic role, independent of a publisher or discovery channel."""
    return _glossary().get(term, {}).get("kind", "")


def topic_scenarios(topics: list[str]) -> list[str]:
    return [term for term in topics if topic_kind(term) == "场景"]


@lru_cache(maxsize=1)
def _config() -> dict[str, Any]:
    raw = yaml.safe_load(GROUPS.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or raw.get("version") != 1:
        raise ValueError("Unsupported subject registry")
    return raw


@lru_cache(maxsize=1)
def _registry() -> tuple[dict[str, str], dict[str, str], re.Pattern[str]]:
    raw = _config()
    groups: dict[str, str] = {}
    aliases: dict[str, str] = {}
    patterns = []
    for group in raw["groups"]:
        for term in group["terms"]:
            if term in groups or not isinstance(term, str):
                raise ValueError(f"Invalid or duplicate subject: {term}")
            groups[term] = "" if group.get("metadata") else group["name"]
        if group.get("pattern") and group.get("metadata"):
            patterns.append(group["pattern"])
    for pair in raw["aliases"]:
        source, target = pair["from"], pair["to"]
        if source in groups or source in aliases or not groups.get(target):
            raise ValueError(f"Ambiguous subject alias: {source}")
        aliases[source] = target
    return groups, aliases, re.compile("|".join(f"(?:{pattern})" for pattern in patterns))


def subject_tags(values: Any, *, limit: int = 8) -> list[str]:
    """Keep unknown technical terms. Never infer aliases from casing or punctuation."""
    groups, aliases, metadata = _registry()
    subjects: list[str] = []
    for term in normalize_tags(values):
        name = aliases.get(term, term)
        if groups.get(name) == "" or metadata.fullmatch(name) or name in subjects:
            continue
        subjects.append(name)
    return subjects[: max(0, limit)]


def topic_categories(values: Any) -> list[str]:
    groups, _, _ = _registry()
    return list(dict.fromkeys(groups[t] for t in subject_tags(values) if t in groups))[:2]


@lru_cache(maxsize=1)
def _evidence_rules() -> list[tuple[str, re.Pattern[str], bool, re.Pattern[str] | None]]:
    return [
        (
            rule["term"],
            re.compile(rule["pattern"], re.ASCII),
            rule.get("require_match", False),
            re.compile(rule["unless"], re.ASCII) if rule.get("unless") else None,
        )
        for rule in _config()["evidence"]
    ]


@lru_cache(maxsize=1)
def _headline_rules() -> list[tuple[str, re.Pattern[str], re.Pattern[str] | None]]:
    return [
        (
            rule["term"],
            re.compile(rule["pattern"], re.ASCII),
            re.compile(rule["unless"], re.ASCII) if rule.get("unless") else None,
        )
        for rule in _config()["headlines"]
    ]


@lru_cache(maxsize=1)
def _confirmation_rules() -> dict[str, tuple[re.Pattern[str], str | None]]:
    return {
        rule["term"]: (re.compile(rule["pattern"], re.ASCII), rule.get("code"))
        for rule in _config()["confirm"]
    }


def evidence_subjects(
    tags: Any, title: str, excerpt: str, *, preserve_reviewed: bool = False
) -> list[str]:
    """A headline match outranks an incidental mention in a long source excerpt."""
    direct, supporting = [], []
    title, quote, exclude = _subject_evidence(title, excerpt[:1500])
    for term, pattern, required, unless in _evidence_rules():
        if unless and unless.search(title):
            if required and not preserve_reviewed:
                exclude.add(term)
            continue
        if pattern.search(title):
            direct.append(term)
        elif pattern.search(quote) and not (unless and unless.search(quote)):
            supporting.append(term)
        elif required and not preserve_reviewed:
            exclude.add(term)
    for term, pattern, unless in _headline_rules():
        if pattern.search(title) and not (unless and unless.search(title)):
            direct.append(term)
    existing = subject_tags(tags)
    if not preserve_reviewed:
        review = _confirmation_rules()
        text = title + "\n" + quote
        for term in existing:
            if term in review:
                pattern, code = review[term]
                if not pattern.search(text) and not (code and code in tags):
                    exclude.add(term)
    existing = [term for term in existing if term not in exclude]
    return subject_tags([*direct, *supporting, *existing])


def source_quote(document: str) -> str:
    """The only portion of an abbreviated Post that quotes the saved source."""
    quote = re.search(_config()["quote_pattern"] + r"> ([^\n]+(?:\n>[^\n]*)*)", document)
    return quote[1] if quote else ""


def _post_quote(metadata: dict[str, Any], document: str) -> str:
    if metadata.get("content_mode") not in {"source_brief", "interpreted_brief"}:
        return ""
    return "" if metadata.get("source_capture_mode") == "metadata_only" else source_quote(document)


def taxonomy_overrides(metadata: dict[str, Any], document: str) -> dict[str, list[str]]:
    """Remove only contradicted auto labels from Hugo's native tag and category pages."""
    tags = metadata.get("tags")
    if metadata.get("entry_kind") != "auto" or not isinstance(tags, list):
        return {}
    _, _, exclude = _subject_evidence(
        str(metadata.get("title") or ""), _post_quote(metadata, document)[:1500]
    )
    cleaned = [tag for tag in tags if not isinstance(tag, str) or tag not in exclude]
    if cleaned == tags:
        return {}
    overrides = {"tags": cleaned}
    if metadata.get("categories") == topic_categories(tags):
        overrides["categories"] = topic_categories(cleaned)
    return overrides


def post_subjects(metadata: dict[str, Any], document: str) -> list[str]:
    title = str(metadata.get("title") or "")
    if metadata.get("content_mode") == "evidence_backed_rewrite":
        return evidence_subjects(metadata.get("tags"), title, "", preserve_reviewed=True)
    if metadata.get("content_mode") not in {"source_brief", "interpreted_brief"}:
        _, _, exclude = _subject_evidence(title, "")
        return [term for term in subject_tags(metadata.get("tags")) if term not in exclude]
    return evidence_subjects(
        metadata.get("tags"),
        title,
        _post_quote(metadata, document),
        preserve_reviewed=metadata.get("source") == "github_trending",
    )
