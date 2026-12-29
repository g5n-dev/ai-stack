#!/usr/bin/env python3
"""Backfill or audit historical, source-bound evidence selections without editing Posts."""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ai_stack.content_quality import markdown_frontmatter  # noqa: E402
from ai_stack.topic_groups import post_subjects, topic_kind, topic_scenarios  # noqa: E402
from processor.reading_guide import (  # noqa: E402
    check_value_claims,
    passage_id,
    public_passage,
    select_spans,
    sentences,
    valid_spans,
)
from processor.reading_model import REVISION, EvidenceRanker  # noqa: E402
from processor.reading_structure import QUERIES, comparison, valid_outline  # noqa: E402
from processor.reading_tree import (  # noqa: E402
    EXCLUDE,
    Article,
    History,
    reasons,
    rules,
    valid_links,
)


def _validate_copy(records: Any, digest: str, required: set[str], optional: set[str]) -> None:
    """Plain text only. Validate dormant records even when their source has rotated out."""
    if not isinstance(records, dict):
        raise ValueError("editorial text must be keyed by capture digest")
    for capture, note in records.items():
        if (
            not re.fullmatch(r"sha256:[0-9a-f]{64}", str(capture))
            or not isinstance(note, dict)
            or not re.fullmatch(r"[0-9a-f]{64}", str(note.get(digest, "")))
            or not (required | {digest}) <= note.keys()
            or note.keys() - required - optional - {digest}
            or not all(
                isinstance(value, str)
                and value.strip()
                and len(value) <= (24 if field == "label" else 280)
                and not re.search(r"[<>\n]|https?://", value, re.I)
                for field, value in note.items()
            )
        ):
            raise ValueError(f"invalid editorial note for {capture}")


def validate_notes(notes: Any) -> None:
    _validate_copy(notes, "passage", {"lead", "why", "trade"}, {"label"})


def validate_questions(questions: Any) -> None:
    _validate_copy(questions, "article", {"ask", "inspect"}, set())
    for capture, question in questions.items():
        if not question["ask"].endswith("？"):
            raise ValueError(f"expected a verification question for {capture}")


def _plain(value: Any, limit: int = 280, *, chinese: bool = True) -> bool:
    return bool(
        isinstance(value, str)
        and 0 < len(value) <= limit
        and value.strip() == value
        and not re.search(r"[<>\x00-\x1f]|https?://", value, re.I)
        and (not chinese or re.search(r"[\u3400-\u9fff]", value))
    )


def validate_figure(key: str, chart: Any) -> None:
    sizes = {"parallel": 3, "process": 3, "scale": 4, "change": 2}
    if (
        not isinstance(chart, dict)
        or chart.keys() != {"kind", "name", "items", "caption"}
        or not _plain(chart["name"], 64)
        or not _plain(chart["caption"])
        or not isinstance(chart["kind"], str)
        or chart["kind"] not in sizes
        or not isinstance(chart["items"], list)
        or len(chart["items"]) != sizes[chart["kind"]]
    ):
        raise ValueError(f"invalid story figure for {key}")
    for item in chart["items"]:
        if (
            not isinstance(item, list)
            or len(item) != 2
            or not all(_plain(s, 40, chinese=False) for s in item)
            or (
                chart["kind"] == "change"
                and (not re.fullmatch(r"\d{1,3}(?:\.\d{1,3})?", item[1]) or float(item[1]) > 100)
            )
            or (chart["kind"] == "scale" and not re.fullmatch(r"\d{1,9}(?:,\d{3})*", item[1]))
        ):
            raise ValueError(f"invalid figure label or value for {key}")


def validate_explainers(examples: dict, lenses: list) -> None:
    subjects = {subject for lens in lenses for subject in lens.get("subjects", [])}
    if not isinstance(examples, dict) or not examples or examples.keys() - subjects:
        raise ValueError("each illustration must explain a named subject in reading_lenses.yaml")
    for topic, diagram in examples.items():
        validate_figure(topic, diagram)
        if diagram["kind"] not in {"process", "parallel"}:
            raise ValueError("only source-bound stories can display measurements")
        # General teaching examples must never introduce unsourced value claims.
        check_value_claims("", yaml.safe_dump(diagram, allow_unicode=True))


def validate_stories(stories: Any, titles: Any, notes: dict) -> None:
    """Validate editorial illustrations separately from numeric source evidence."""
    required = {"title", "opening", "concept", "body", "section", "insight"}
    if not isinstance(stories, dict) or not isinstance(titles, dict):
        raise ValueError("stories and titles must be keyed by passage digest")
    available = {note["passage"] for note in notes.values()}
    for key, title in titles.items():
        if (
            not re.fullmatch("[a-f0-9]{64}", str(key))
            or not isinstance(title, dict)
            or not _plain(title.get("title"), 64)
            or title.keys() - {"title", "focus"}
            or ("focus" in title and not _plain(title["focus"], 8))
        ):
            raise ValueError(f"invalid tree title for {key}")
    for key, record in stories.items():
        if (
            key not in available
            or not isinstance(record, dict)
            or record.keys() != required | {"figure"}
            or not all(
                _plain(record[k], 64 if k in {"title", "concept", "section"} else 280)
                for k in required
            )
        ):
            raise ValueError(f"invalid editorial story for {key}")
        validate_figure(key, record["figure"])


def validate_story_evidence(story: dict, passage: str) -> None:
    chart = story["figure"]
    values = [value for _, value in chart["items"]]
    evidence = html.unescape(passage)
    if chart["kind"] == "change":
        if not any(comparison(line.text)[1:] == values for line in sentences(passage)):
            raise ValueError("story comparison must reproduce a single measured change")
        delta = abs(Decimal(values[1]) - Decimal(values[0]))
        evidence += f"\n{delta} 个百分点"
    if chart["kind"] == "scale":
        # The RUA-R1 abstract spells out seven simulators, five engines and ten embodiments.
        digits = set(
            re.findall(
                r"(?<![\w.])\d+(?!\.\d|\w)", re.sub(r"(?<=\d),(?=\d)", "", evidence), re.ASCII
            )
        )
        for n, word in enumerate("zero one two three four five six seven eight nine ten".split()):
            if re.search(rf"\b{word}\b", evidence, re.I):
                digits.add(str(n))
        if any(value.replace(",", "") not in digits for value in values):
            raise ValueError("unsupported figure count")
    prose = [s for k, s in story.items() if k != "figure"]
    prose.extend([chart["name"], chart["caption"]])
    prose.extend(s for item in chart["items"] for s in item)
    check_value_claims(evidence, "\n".join(prose))


def validate_cache(cache: Any) -> None:
    """Validate structure even for dormant digests retained after a Post changes."""
    if not isinstance(cache, dict):
        raise ValueError("reading selections must be a map")
    for key, spans in cache.items():
        if (
            not re.fullmatch(r"[0-9a-f]{64}", str(key))
            or not isinstance(spans, list)
            or not 1 <= len(spans) <= 2
            or not all(
                isinstance(pair, list)
                and len(pair) == 2
                and all(type(n) is int for n in pair)
                and pair[0] >= 0
                and 0 < pair[1] <= 280
                and sum(pair) <= 3000
                for pair in spans
            )
        ):
            raise ValueError(f"invalid cached reading spans for {key}")


def validate_structures(outlines: dict, branches: dict) -> None:
    """Check shapes even for old digests no longer referenced by a live article."""
    for mapping in (outlines, branches):
        if not isinstance(mapping, dict) or any(
            not re.fullmatch("[a-f0-9]{64}", str(k)) for k in mapping
        ):
            raise ValueError("invalid reading index")
    for key, path in outlines.items():
        if not isinstance(path, dict) or not path or path.keys() - {*QUERIES, "compare"}:
            raise ValueError(f"invalid reading path for {key}")
        for role, span in path.items():
            if role == "compare":
                if (
                    not isinstance(span, list)
                    or len(span) != 3
                    or "result" not in path
                    or not re.fullmatch(r"[\u3400-\u9fff]{2,12}", str(span[0]))
                    or not all(
                        isinstance(v, str)
                        and re.fullmatch(r"\d{1,3}(?:\.\d{1,3})?", v)
                        and float(v) <= 100
                        for v in span[1:]
                    )
                ):
                    raise ValueError(f"invalid metric for {key}")
            else:
                validate_cache({key: [span]})
    for key, links in branches.items():
        if not valid_links(links):
            raise ValueError(f"invalid reading links for {key}")


def write_index(output: Path, ranker: str, **maps: dict) -> None:
    # One digest per line keeps reviews local and avoids serializing any vectors.
    blocks = ['  "ranker": ' + json.dumps(ranker)]
    for name, data in maps.items():
        records = ",\n".join(
            f'    "{key}": {json.dumps(value, ensure_ascii=False, separators=(",", ":"))}'
            for key, value in sorted(data.items())
        )
        blocks.append(f'  "{name}": {{\n' + records + "\n  }")
    output.write_text("{\n" + ",\n".join(blocks) + "\n}\n", encoding="utf-8")


def run(
    model_dir: Path | None, output: Path, *, check: bool = False, relink: bool = False
) -> dict[str, Any]:
    if relink and (check or not model_dir):
        raise ValueError("relinking requires a verified model and an existing reading index")
    quality = json.loads((ROOT / "blog/data/content_quality.json").read_text(encoding="utf-8"))
    pages = quality["pages"]
    data = json.loads(output.read_text(encoding="utf-8")) if check or relink else {}
    cached = data.get("selections", {})
    prior_outlines = data.get("outlines", {})
    outlines = prior_outlines if check else {}
    branches = data.get("branches", {}) if check else {}
    if (check or relink) and set(data) != {"ranker", "selections", "outlines", "branches"}:
        raise ValueError("invalid reading guide schema")
    if (check or relink) and (data["ranker"] != REVISION + ":cls" or not cached):
        raise ValueError("expected a populated index for the pinned GTE revision and pooling mode")
    validate_cache(cached)
    validate_structures(prior_outlines, branches)
    notes = yaml.safe_load((ROOT / "blog/data/reading_notes.yaml").read_text(encoding="utf-8"))
    validate_notes(notes)
    questions = yaml.safe_load(
        (ROOT / "blog/data/reading_questions.yaml").read_text(encoding="utf-8")
    )
    validate_questions(questions)
    stories = yaml.safe_load((ROOT / "blog/data/reading_stories.yaml").read_text(encoding="utf-8"))
    titles = yaml.safe_load((ROOT / "blog/data/reading_titles.yaml").read_text(encoding="utf-8"))
    validate_stories(stories, titles, notes)
    validate_explainers(
        yaml.safe_load((ROOT / "blog/data/reading_explainers.yaml").read_text(encoding="utf-8")),
        yaml.safe_load((ROOT / "blog/data/reading_lenses.yaml").read_text(encoding="utf-8")),
    )
    families = yaml.safe_load(
        (ROOT / "blog/data/reading_families.yaml").read_text(encoding="utf-8")
    )
    topics, _, extra = rules()
    for family in families:
        if (
            len(family) < 2
            or len(set(family)) != len(family)
            or set(family) - topics - extra.keys()
        ):
            raise ValueError(f"unknown or duplicate reading topics in {family}")
    model = EvidenceRanker(model_dir, strict=True) if model_dir else None
    selections = {}
    articles: dict[str, Article] = {}
    inline_links: dict[str, list] = {}
    sections: dict[str, Counter] = {}
    total = Counter()
    by_source: dict[str, Counter[str]] = {}
    topics = Counter()
    for path in sorted((ROOT / "blog/content/posts").glob("*.md")):
        if path.name.startswith("_"):
            continue
        document = path.read_text(encoding="utf-8")
        meta = markdown_frontmatter(document)
        if not meta:
            continue
        status = pages.get(f"posts/{path.name}", {}).get("status")
        if (
            meta.get("archived")
            or meta.get("draft")
            or meta.get("lineage_noindex")
            or status in EXCLUDE
        ):
            total["excluded"] += 1
            continue
        source = str(meta.get("source") or "other")
        section = by_source.setdefault(source, Counter())
        section["active"] += 1
        subjects = post_subjects(meta, document)
        if subjects:
            section["tagged"] += 1
        technical = [term for term in subjects if topic_kind(term) not in {"机构", "品牌"}]
        topics.update(technical)
        if technical:
            section["technical"] += 1
        if topic_scenarios(technical):
            section["scenarios"] += 1
        inline = meta.get("reading_hint", {})
        if "reading_hint" in meta and (
            not isinstance(inline, dict)
            or not {"digest", "spans"} <= inline.keys()
            or inline.keys() - {"digest", "spans", "outline", "branches", "writer", "article"}
        ):
            raise ValueError(f"invalid reading_hint fields in {path.name}")
        if meta.get("source_capture_mode") == "metadata_only":
            if inline:
                raise ValueError(f"title-only record has a reading hint in {path.name}")
            section["metadata"] += 1
            question = questions.get(meta.get("source_payload_sha256"))
            if question:
                matches = question["article"] == passage_id(
                    str(meta["title"]), str(meta.get("external_url") or "")
                )
                section["editorial_question" if matches else "stale_question_skipped"] += 1
            continue
        passage = public_passage(meta.get("content_mode", ""), document)
        if not passage:
            if inline:
                raise ValueError(f"missing public passage for reading hint in {path.name}")
            section["no_passage"] += 1
            continue
        title = str(meta["title"])
        key = passage_id(title, passage)
        note = notes.get(meta.get("source_payload_sha256"))
        if note and note["passage"] == key:
            section["editorial"] += 1
            if key in stories:
                try:
                    validate_story_evidence(stories[key], passage)
                except ValueError as error:
                    raise ValueError(f"{path.name}: {error}") from error
                section["story"] += 1
        elif note:
            section["stale_editorial_skipped"] += 1
        if key in titles:
            section["tree_title"] += 1
        structure: dict[str, Any] = {}
        if inline:
            if inline["digest"] != key or not inline["spans"]:
                raise ValueError(f"reading hint digest or spans mismatch in {path.name}")
            spans = inline["spans"]
            structure = inline.get("outline", {})
            inline_links[key] = inline.get("branches", [])
        elif check or (relink and key in cached):
            # Only the title+passage digest can recover a selection. Still
            # audit every span. Changed excerpts take the full inference path.
            spans = cached.get(key)
            structure = prior_outlines.get(key, {})
        else:
            spans = select_spans(title, passage, model, structure=structure)
        if not valid_outline(passage, structure):
            raise ValueError(f"invalid reading path for {path.name}")
        if structure:
            if not inline:
                outlines[key] = structure
            section["structured"] += 1
            if "compare" in structure:
                section["compared"] += 1
        if not spans:
            if structure or key in branches:
                raise ValueError(f"missing reading selection for {path.name}")
            # An updated capture invalidates the old digest. It can still
            # publish without highlights until the next explicit backfill.
            if check and sentences(passage):
                section["unindexed"] += 1
            section["no_selection"] += 1
            continue
        if not valid_spans(passage, spans):
            raise ValueError(f"invalid reading spans for {path.name}")
        if "article" in inline:
            from processor.reading_article import validate_article
            from processor.writing import Material

            if meta.get("content_mode") != "source_brief" or "writer" in inline:
                raise ValueError(f"unexpected article overlay in {path.name}")
            try:
                validate_article(Material(title, passage, spans, structure), inline["article"])
            except (TypeError, ValueError) as error:
                raise ValueError(f"invalid source article in {path.name}: {error}") from error
            section["source_article"] += 1
        if "writer" in inline:
            from processor.writer_review import validate_generated
            from processor.writing import Material

            if meta.get("content_mode") != "source_brief":
                raise ValueError(f"unexpected second interpretation in {path.name}")
            try:
                validate_generated(Material(title, passage, spans, structure), inline["writer"])
            except (TypeError, ValueError) as error:
                raise ValueError(f"invalid writer output in {path.name}: {error}") from error
            section["model_reading"] += 1
        if not inline:
            selections[key] = spans
        articles[path.stem] = Article.from_passage(
            path.stem, title, str(meta.get("external_url") or ""), meta["date"], passage, spans
        )
        sections[path.stem] = section
        section["selected"] += 1
        if len(spans) > 1:
            section["with_measure"] += 1
    history = History(list(articles.values()), model)
    for article in articles.values():
        key = article.digest
        section = sections[article.stem]
        if not check and key not in inline_links and (links := history.branches(article)):
            branches[key] = links
        links = inline_links.get(key, branches.get(key, []))
        if not valid_links(links):
            raise ValueError(f"invalid branch shape for {article.stem}")
        live = 0
        for stem, digest, label in links:
            other = articles.get(stem)
            if not other or other.digest != digest:
                # Retired or replaced articles cannot be resolved by Hugo either.
                section["stale_branch_skipped"] += 1
                continue
            if label not in reasons(article, other):
                raise ValueError(f"unsupported related reading for {article.stem} -> {stem}")
            live += 1
        if live:
            section["trees"] += 1
            section["links"] += live
    if not check:
        validate_structures(outlines, branches)
        write_index(
            output,
            REVISION + ":cls" if model else "lexical",
            selections=selections,
            outlines=outlines,
            branches=branches,
        )
    for counts in by_source.values():
        total.update(counts)
    return {"totals": total, "by_source": by_source, "technical_terms": len(topics)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--check", action="store_true", help="Audit with no inference, downloads or writes"
    )
    mode.add_argument(
        "--model-dir", type=Path, help="Recompute selections using verified GTE weights"
    )
    parser.add_argument(
        "--relink",
        action="store_true",
        help=(
            "After a topic-only edit, reuse matching sentence "
            "offsets and recompute links using --model-dir"
        ),
    )
    parser.add_argument("--output", type=Path, default=ROOT / "blog/data/reading_guides.json")
    args = parser.parse_args()
    if args.relink and not args.model_dir:
        parser.error("--relink also requires --model-dir")
    print(
        json.dumps(
            run(args.model_dir, args.output, check=args.check, relink=args.relink),
            indent=2,
            sort_keys=True,
        )
    )
