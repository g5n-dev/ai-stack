"""Build student exercises from public article excerpts and the frozen teaching set.

The references are used for loss and scoring only. A prompt is built solely
from the title and the visible, attributed source. No raw snapshots are read.
"""

from __future__ import annotations

import collections
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from ai_stack.content_quality import markdown_frontmatter  # noqa: E402
from processor.reading_guide import passage_id, public_passage, valid_spans  # noqa: E402
from processor.reading_structure import valid_outline  # noqa: E402
from processor.writing import FIELDS, Material, parse, target  # noqa: E402


@dataclass(frozen=True)
class Lesson:
    source: str
    material: Material
    references: dict[str, str]


def references(note: dict, story: dict) -> dict[str, str]:
    result = {"guide": target("guide", note)}
    if story:
        result["feature"] = target("feature", story)
        figure = story["figure"]
        if figure["kind"] in {"parallel", "process"}:
            diagram = {
                "kind": "流程" if figure["kind"] == "process" else "并列",
                "name": figure["name"],
                "caption": figure["caption"],
                **dict(
                    zip(
                        ("one", "two", "three"),
                        [" / ".join(item) for item in figure["items"]],
                        strict=True,
                    )
                ),
            }
            result["diagram"] = target("diagram", diagram)
    for task, text in result.items():
        if parse(task, text).keys() != FIELDS[task].keys():
            raise ValueError("unexpected teaching schema")
    return result


def collect(root: Path = ROOT) -> list[Lesson]:
    data = root / "blog/data"
    notes = yaml.safe_load((data / "reading_notes.yaml").read_text(encoding="utf-8"))
    stories = yaml.safe_load((data / "reading_stories.yaml").read_text(encoding="utf-8"))
    guides = json.loads((data / "reading_guides.json").read_text(encoding="utf-8"))
    pages = json.loads((data / "content_quality.json").read_text(encoding="utf-8"))["pages"]
    result = []
    for path in sorted((root / "blog/content/posts").glob("*.md")):
        doc = path.read_text(encoding="utf-8")
        match = re.search(r"""(?m)^source_payload_sha256:[ \t]*["']?(sha256:[a-f0-9]{64})""", doc)
        if not match or match[1] not in notes:
            continue
        meta = markdown_frontmatter(doc)
        if not meta or meta.get("source_payload_sha256") != match[1]:
            continue
        status = pages.get(f"posts/{path.name}", {}).get("status")
        if (
            status in {"archived", "quarantined", "needs_source_recovery"}
            or meta.get("draft")
            or meta.get("archived")
            or meta.get("lineage_noindex")
            or meta.get("source_capture_mode") == "metadata_only"
        ):
            continue
        note = notes[match[1]]
        title = meta["title"]
        passage = public_passage(meta.get("content_mode", ""), doc)
        key = passage_id(title, passage)
        if key != note["passage"]:
            continue
        spans = guides["selections"].get(key)
        outline = guides["outlines"].get(key, {})
        if not valid_spans(passage, spans) or not valid_outline(passage, outline):
            continue
        material = Material(title, passage, spans, outline)
        if material.extract():
            result.append(Lesson(meta["source"], material, references(note, stories.get(key, {}))))
    return result


def split(lessons: list[Lesson]) -> dict[str, list[Lesson]]:
    """Stratify by source and format. Keep all tasks for an article together."""
    partitions = {"train": [], "dev": [], "test": []}
    groups = collections.defaultdict(list)
    seen = set()
    for row in lessons:
        for name in ("title", "passage"):
            value = re.sub(r"\W", "", getattr(row.material, name)).casefold()
            if not value or (name, value) in seen:
                raise ValueError("duplicate teaching material")
            seen.add((name, value))
        groups[row.source, "feature" in row.references].append(row)
    for _, group in sorted(groups.items()):
        group.sort(key=lambda x: x.material.key)
        n = max(1, round(len(group) / 10))
        if len(group) <= 2 * n:
            raise ValueError("insufficient independent articles")
        partitions["test"].extend(group[:n])
        partitions["dev"].extend(group[n : n * 2])
        partitions["train"].extend(group[n * 2 :])
    return partitions


def manifest(parts: dict[str, list[Lesson]]) -> dict:
    return {
        stage: {
            row.material.key: {
                task: hashlib.sha256(text.encode()).hexdigest()
                for task, text in row.references.items()
            }
            for row in rows
        }
        for stage, rows in parts.items()
    }


def stats(parts: dict[str, list[Lesson]]) -> dict:
    return {
        stage: dict(collections.Counter(task for row in rows for task in row.references))
        for stage, rows in parts.items()
    }


if __name__ == "__main__":
    print(json.dumps(stats(split(collect())), indent=2))
