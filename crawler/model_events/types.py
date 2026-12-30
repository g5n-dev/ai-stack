"""Evidence emitted by the independent event collectors, before board matching."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import date, datetime
from html import unescape

MONTH = r"[A-Z][a-z]{2,8} \d{1,2}, 20\d{2}"
PRODUCTS = {
    "reset",
    "guide",
    "voice",
    "tempo",
    "fade",
    "pronounce",
    "portrait",
    "swarm",
    "steer",
    "search",
    "vision",
    "memory",
    "motion",
}
KINDS = {
    *PRODUCTS,
    "launch",
    "access",
    "preview",
    "open",
    "boost",
    "price",
    "sunset",
    "retire",
    "shutdown",
    "transfer",
}
# Limit owner strings and model names even when they come from the same domain.
NAME = re.compile(r"[A-Za-z0-9][\w ._+/-]{0,84}", re.ASCII)


def text(value: str) -> str:
    value = re.sub(r"\[([^]\n]+)\]\([^)\n]*\)", r"\1", value)
    value = re.sub(r"<[^>\n]*>", "", value)
    value = unescape(value).translate(str.maketrans({"*": "", chr(96): "", "\u200b": ""}))
    return " ".join(value.split())


def day(value: str) -> str:
    value = text(value)
    for fmt in ("%Y-%m-%d", "%Y.%m.%d", "%B %d, %Y", "%b %d, %Y", "%b %d %Y"):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            continue
    return ""


def sections(content: str, heading: str) -> Iterable[tuple[re.Match, str]]:
    marks = list(re.finditer(heading, content, re.M))
    for i, hit in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(content)
        yield hit, content[hit.end() : end].strip()


@dataclass(frozen=True)
class Observation:
    date: str
    kind: str
    model: str
    note: str
    proof: str
    to: str = ""
    url: str = ""
    family: str = ""

    def record(self, source: str) -> dict[str, str]:
        row = {
            "date": self.date,
            "kind": self.kind,
            "model": self.model,
            "note": self.note,
            "source": source,
            "proof": text(self.proof)[:260].strip(),
        }
        if self.to:
            row["to"] = self.to
        if self.family:
            row["family"] = self.family
        return row


@dataclass(frozen=True)
class Feed:
    url: str
    parse: Callable[[str], Iterable[Observation]]
    link: str = ""
    # Only a signed-off publication has an article URL per item. All other
    # public links are constants, independent of markup or network redirects.
    article: str = ""

    def allows(self, link: str) -> bool:
        if self.article:
            return bool(re.fullmatch(self.article, link))
        return link == (self.link or self.url)


def check_row(row: dict[str, str], as_of: date) -> None:
    fields = {"date", "kind", "model", "note", "source", "proof"}
    if row.get("kind") == "transfer":
        fields.add("to")
    if row.get("kind") in PRODUCTS:
        fields.add("family")
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9 -]{0,36}", row.get("family", "")):
            raise ValueError("missing affected family")
    if row.keys() != fields or row["kind"] not in KINDS:
        raise ValueError("unsupported event fields")
    if not all(
        isinstance(s, str)
        and s
        and s == s.strip()
        and not re.search(r"[\x00-\x1f\x7f<>\u202a-\u202e\u2066-\u2069]", s)
        for s in row.values()
    ):
        raise ValueError("invalid event value")
    if not NAME.fullmatch(row["model"]) or ("to" in row and not NAME.fullmatch(row["to"])):
        raise ValueError("invalid model identifier")
    if len(row["note"]) > 160 or len(row["proof"]) > 260:
        raise ValueError("overlong evidence")
    if not ("2026-01-01" <= row["date"] <= as_of.isoformat() and day(row["date"]) == row["date"]):
        raise ValueError("invalid or future event date")
