"""Pick one explicitly editorial sentence, independently of the writer.

The two topic cues have to appear in nearby, visible sentences. Titles, tags,
the unselected tail of an excerpt and synthetic text are never considered.
"""

from __future__ import annotations

import hashlib
import re
from functools import cache
from pathlib import Path

import yaml

PATH = Path(__file__).resolve().parents[1] / "blog/data/reading_perspectives.yaml"
MAX_GAP = 3
Entry = tuple[str, re.Pattern, re.Pattern]


@cache
def _catalog() -> tuple[dict[str, Entry], set[str]]:
    catalog = {}
    general = set()
    for key, entry in yaml.safe_load(PATH.read_text(encoding="utf-8")).items():
        line = entry["line"]
        cues = entry["cues"]
        if not (
            re.fullmatch("[a-z_]+", key)
            and re.fullmatch("[一-鿿，、]{10,48}。", line)
            and isinstance(cues, list)
            and len(set(cues)) == len(cues) == 2
            and entry.get("scope", "specific") in ("specific", "general")
        ):
            raise ValueError(f"invalid editorial perspective {key}")
        first, second = (re.compile(cue, re.I) for cue in cues)
        if first.search("") or second.search(""):
            raise ValueError(f"empty editorial cue for {key}")
        catalog[key] = (line, first, second)
        if entry.get("scope") == "general":
            general.add(key)
    return catalog, general


def perspectives() -> dict[str, Entry]:
    return _catalog()[0]


def _distinct(line: str, first: re.Pattern, second: re.Pattern) -> bool:
    """Don't count the word 'user' inside 'user interface' as a second cue."""
    a = first.search(line)
    b = second.search(line)
    return bool(a and b and (second.search(line, a.end()) or first.search(line, b.end())))


def choose_perspective(lines: list[str]) -> dict | None:
    catalog, general = _catalog()
    best = (False, 0)
    selection = None
    for key, (text, first, second) in catalog.items():
        # A broad principle must not displace a more specific editorial
        # observation, even if a generic technical term occurs more often.
        specific = key not in general
        if best[0] and not specific:
            continue
        a = [i for i, line in enumerate(lines) if first.search(line)]
        b = [i for i, line in enumerate(lines) if second.search(line)]
        if not a or not b:
            continue
        gap = MAX_GAP if specific else 1
        pairs = [
            (abs(i - j), i, j)
            for i in a
            for j in b
            if abs(i - j) <= gap and (specific or i != j or _distinct(lines[i], first, second))
        ]
        if not pairs:
            continue
        # A recurring topic in the selected paragraphs takes precedence over
        # an incidental mention, e.g. the test setting for a learning method.
        support = len({i for _, i, _ in pairs}) + len({j for _, _, j in pairs})
        if (specific, support) > best:
            best = (specific, support)
            _, i, j = min(pairs)
            selection = {
                "key": key,
                "rows": [i, j],
                "digest": hashlib.sha256(text.encode()).hexdigest(),
            }
    return selection


def editorial_line(article: dict) -> str:
    if "perspective" not in article:
        return ""
    ref = article["perspective"]
    line = perspectives()[ref["key"]][0]
    if hashlib.sha256(line.encode()).hexdigest() != ref["digest"]:
        raise ValueError("editorial line changed")
    return line
