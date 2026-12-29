"""Independent synthetic exercises for the optional local writing workshop.

These are invented situations for teaching claim scope and practical checks.
They never enter Hugo, the crawler, retrieval, or a production prompt.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import yaml

from processor.reading_guide import select_spans
from processor.writer_review import eligible, review_copy
from processor.writing import (
    FIELDS,
    Material,
    check_draft,
    parse,
    publication_messages,
    target,
)
from scripts.writer_corpus import Lesson

EXERCISES = Path(__file__).resolve().parents[1] / "training/writer_practice.yaml"


def lesson(row: dict) -> Lesson:
    if not {"title", "source", "guide"} <= row.keys() <= {"title", "source", *FIELDS}:
        raise ValueError("unknown exercise schema")
    title = row["title"]
    text = row["source"].strip()
    structure = {}
    spans = select_spans(title, text, None, structure=structure)
    material = Material(title, text, spans, structure)
    if not eligible(material):
        raise ValueError("no usable source")
    references = {}
    for name in FIELDS:
        if name not in row:
            continue
        record = row[name]
        if record.keys() != FIELDS[name].keys():
            raise ValueError("unexpected exercise fields")
        reference = target(name, record)
        if parse(name, reference) != record:
            raise ValueError("lossy exercise")
        check_draft(material, name, record)
        review_copy(material.for_writing(), name, record)
        if name == "guide":
            for (key, end), (short, long) in zip(
                (("lead", "？"), ("why", "。"), ("trade", "。")),
                ((12, 46), (32, 89), (24, 82)),
                strict=True,
            ):
                line = record[key]
                if (
                    not line.endswith(end)
                    or re.search("[。？！]", line[:-1])
                    or not short <= len(line) - 1 <= long
                ):
                    raise ValueError(f"guide.{key} length or punctuation: {len(line) - 1}")
        prompt = publication_messages(material, name)[-1]["content"]
        if any(len(s) > 14 and s in prompt for s in record.values()):
            raise ValueError("teacher sentence in prompt")
        references[name] = reference
    return Lesson("synthetic", material, references)


def practice(archive: dict[str, list[Lesson]], path: Path = EXERCISES):
    """Keep development exercises and the archive strictly out of this training set."""
    rows = yaml.safe_load(path.read_text(encoding="utf-8"))
    if rows.keys() != {"train", "dev"}:
        raise ValueError("expected a practice set and a validation set")

    def keys(title, text):
        return {re.sub(r"\W", "", s.casefold()) for s in (title, text)}

    seen = set()
    for group in archive.values():
        for item in group:
            seen.update(keys(item.material.title, item.material.passage))
    parts = {}
    for split, group in rows.items():
        parts[split] = []
        for row in group:
            identity = keys(row["title"], row["source"])
            if identity & seen:
                raise ValueError("overlap between writing exercises or archive")
            seen.update(identity)
            try:
                parts[split].append(lesson(row))
            except ValueError as exc:
                raise ValueError(f"{row['title']}: {exc}") from exc
    return parts


def exercise_hash() -> str:
    return hashlib.sha256(EXERCISES.read_bytes()).hexdigest()
