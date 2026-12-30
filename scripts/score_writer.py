"""Summarize independent editorial marks for a completed --articles run.

The writer and the automatic review never set these marks. A digest covers
the exact accepted text, including any attached diagram. Neither drafts nor
free-form annotations are copied to the public scorecard.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from processor.reading_article import VERSION as ARTICLE_VERSION  # noqa: E402
from processor.reading_article import article_plan  # noqa: E402
from processor.writer_review import eligible  # noqa: E402
from scripts.writer_corpus import collect, split  # noqa: E402
from scripts.writer_readback import article_readback, completed_batch  # noqa: E402

COLUMNS = {"facts": 4, "explanation": 2, "decision": 2, "clarity": 2}


def _verify_readbacks(run: dict) -> dict:
    """Rebuild the visible text from the frozen corpus before accepting any mark."""
    sample = run["sample"]
    rows = [row for row in run["attempts"] if row["task"] == "article"]
    if sample.get("article_mode") != ARTICLE_VERSION:
        if rows:
            raise ValueError("missing article mode")
        return {}
    if len(rows) != len(run["attempts"]):
        raise ValueError("free prose in a source article batch")
    cohort = split(collect())[run["split"]]
    material = {r.material.key: r.material for r in cohort if eligible(r.material)}
    if len(cohort) != sample["articles"] or sample["skipped"] != len(cohort) - len(material):
        raise ValueError("article denominator changed")
    if material.keys() != {row["article"] for row in run["attempts"]}:
        raise ValueError("article set changed")
    readbacks = {}
    requested = selected = perspectives = 0
    for row in rows:
        article = row["article"]
        m = material[article]
        data = row["article_data"]
        displayed = article_readback(m, data)
        if row["attempts"] != [displayed]:
            raise ValueError("displayed article changed")
        plan = article_plan(m)
        needed = bool(run["variant"] == "student" and plan and len(plan.options) == 2)
        if needed != bool(row["prompt_digest"]):
            raise ValueError("missing or unexpected model decision")
        if needed:
            words = "\n".join(msg["content"] for msg in plan.prompt())
            if hashlib.sha256(words.encode()).hexdigest() != row["prompt_digest"]:
                raise ValueError("layout prompt changed")
            requested += 1
        if not data:
            continue
        if "adapter" in data:
            if not row["prompt_digest"] or data["adapter"] != run["adapter"]:
                raise ValueError("layout did not use the evaluated adapter")
            selected += 1
        perspectives += int("perspective" in data)
        readbacks[article] = data
    if (requested, selected, perspectives) != (
        sample["layout_requests"],
        sample["model_layouts"],
        sample["perspectives"],
    ) or requested > run["requests"]:
        raise ValueError("article decision counts changed")
    return readbacks


def candidates(run: dict) -> dict[str, dict]:
    sample = run["sample"]
    if not completed_batch(run) or "article_outcomes" not in sample:
        raise ValueError("need a complete --articles evaluation")
    readbacks = _verify_readbacks(run)
    articles = {}
    for row in run["attempts"]:
        task, article = row["task"], row["article"]
        if task not in {"feature", "guide", "diagram", "article"} or not re.fullmatch(
            "[a-f0-9]{64}", article
        ):
            raise ValueError("unexpected article or task")
        attempts = articles.setdefault(article, {})
        if task in attempts:
            raise ValueError("duplicate task")
        attempts[task] = row["attempts"][-1]
    cohort = hashlib.sha256("\n".join(sorted(articles)).encode()).hexdigest()
    if cohort != sample["eligible_sha256"] or len(articles) != sample["eligible"]:
        raise ValueError("article set changed")
    if "articles" in sample and (
        type(sample.get("skipped")) is not int
        or sample["skipped"] < 0
        or sample["articles"] != len(articles) + sample["skipped"]
    ):
        raise ValueError("inconsistent article denominator")
    if "skip_reasons" in sample:
        reasons = sample["skip_reasons"]
        if (
            not isinstance(reasons, dict)
            or reasons.keys() - {"excluded_content", "insufficient_context"}
            or any(type(n) is not int or n < 0 for n in reasons.values())
            or sum(reasons.values()) != sample.get("skipped")
        ):
            raise ValueError("inconsistent skip reasons")
    if "tasks" in sample and Counter(row["task"] for row in run["attempts"]) != Counter(
        sample["tasks"]
    ):
        raise ValueError("task set changed")
    results = {}
    for article, tasks in sorted(articles.items()):
        accepted = {k: v["text"] for k, v in tasks.items() if not v["error"]}
        kinds = {"feature", "guide", "article"} & accepted.keys()
        if (
            len(kinds) > 1
            or ("diagram" in tasks and "feature" not in kinds)
            or ("article" in tasks and len(tasks) != 1)
        ):
            raise ValueError("unexpected combination of sections")
        payload = [article, accepted]
        chart = False
        if article in readbacks:
            figure = tasks["article"]["figure"]
            payload.extend([readbacks[article], figure])
            chart = bool(figure)
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()
        digest = hashlib.sha256(raw).hexdigest()
        results[digest] = {
            "article": article[:12],
            "outcome": next(iter(kinds), "source"),
            "diagram": "diagram" in accepted or chart,
        }
        if article in readbacks:
            results[digest]["model_layout"] = "adapter" in readbacks[article]
            results[digest]["editorial_perspective"] = "perspective" in readbacks[article]
    outcomes = Counter(row["outcome"] for row in results.values())
    if outcomes != Counter(sample["article_outcomes"]):
        raise ValueError("inconsistent outcome counts")
    return results


def score(run: dict, marks: dict) -> dict:
    results = candidates(run)
    needed = {key for key, row in results.items() if row["outcome"] != "source"}
    if needed != marks.keys():
        raise ValueError("review every accepted draft once, including poor ones")
    credit = 0
    credited = Counter()
    assessed = Counter()
    for key, row in results.items():
        row["credit"] = 0
        if key not in needed:
            continue
        values = marks[key]
        if (
            not isinstance(values, list)
            or len(values) != len(COLUMNS)
            or any(
                type(n) is not int or not 0 <= n <= maximum
                for n, maximum in zip(values, COLUMNS.values(), strict=True)
            )
        ):
            raise ValueError("invalid editorial mark")
        row["marks"] = dict(zip(COLUMNS, values, strict=True))
        assessed.update(row["marks"])
        if row["marks"]["facts"] >= 3:
            row["credit"] = sum(values)
            credit += row["credit"]
            credited.update(row["marks"])
    passed = sum(bool(row["credit"]) for row in results.values())
    report = {
        "rubric": "article-review-v1",
        "split": run["split"],
        "adapter": run["adapter"],
        "weights": run["weights_sha256"],
        "eligible_sha256": run["sample"]["eligible_sha256"],
        "eligible": len(results),
        "accepted": len(needed),
        "source_only": len(results) - len(needed),
        "skipped": run["sample"].get("skipped"),
        "fact_pass": passed,
        "fact_zero": len(needed) - passed,
        "dimensions": {
            name: {
                "assessed": assessed[name],
                "credited": credited[name],
                "possible_accepted": maximum * len(needed),
                "possible_eligible": maximum * len(results),
            }
            for name, maximum in COLUMNS.items()
        },
        "points": credit,
        "possible_accepted": sum(COLUMNS.values()) * len(needed),
        "possible_eligible": sum(COLUMNS.values()) * len(results),
        "articles": results,
    }
    if "skip_reasons" in run["sample"]:
        report["skip_reasons"] = run["sample"]["skip_reasons"]
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="private evaluate_writer.py --articles result")
    parser.add_argument("--marks", type=Path, help="four integer marks per draft digest")
    args = parser.parse_args()
    run = json.loads(args.run.read_text(encoding="utf-8"))
    if args.marks:
        data = score(run, json.loads(args.marks.read_text(encoding="utf-8")))
    else:
        data = candidates(run)
    print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
