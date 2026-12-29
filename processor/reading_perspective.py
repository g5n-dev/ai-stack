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


@cache
def perspectives() -> dict[str, tuple[str, re.Pattern, re.Pattern]]:
    catalog = {}
    for key, entry in yaml.safe_load(PATH.read_text(encoding="utf-8")).items():
        line = entry["line"]
        cues = entry["cues"]
        if not (
            re.fullmatch("[a-z_]+", key)
            and re.fullmatch("[一-鿿，、]{10,48}。", line)
            and isinstance(cues, list)
            and len(set(cues)) == len(cues) == 2
        ):
            raise ValueError(f"invalid editorial perspective {key}")
        first, second = (re.compile(cue, re.I) for cue in cues)
        if first.search("") or second.search(""):
            raise ValueError(f"empty editorial cue for {key}")
        catalog[key] = (line, first, second)
    return catalog


def choose_perspective(lines: list[str]) -> dict | None:
    best = 0
    selection = None
    for key, (text, first, second) in perspectives().items():
        a = [i for i, line in enumerate(lines) if first.search(line)]
        b = [i for i, line in enumerate(lines) if second.search(line)]
        if not a or not b:
            continue
        pairs = [(abs(i - j), i, j) for i in a for j in b if abs(i - j) <= MAX_GAP]
        if not pairs:
            continue
        # A recurring topic in the selected paragraphs takes precedence over
        # an incidental mention, e.g. the test setting for a learning method.
        support = len({i for _, i, _ in pairs}) + len({j for _, _, j in pairs})
        if support > best:
            best = support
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
