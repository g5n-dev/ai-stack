"""Compare field-only Qwen, the evidence harness and the exported student locally.

Never include reference prose in inference or send drafts to a third party.
Development is for iteration. Reserve test for the selected release. Raw
attempts stay under the supplied private review directory, outside git.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from processor.reading_article import VERSION as ARTICLE_VERSION  # noqa: E402
from processor.reading_article import article_plan  # noqa: E402
from processor.reading_model import local_ranker  # noqa: E402
from processor.writer_batch import BatchWriter, prepare_reading, write_article  # noqa: E402
from processor.writer_prompt import supports_feature  # noqa: E402
from processor.writer_review import (  # noqa: E402
    eligible,
    exclusion_reason,
    review_copy,
    review_topic,
    seal,
)
from processor.writer_service import (  # noqa: E402
    QUANTIZATIONS,
    RELEASE,
    RUNTIME,
    WEIGHTS,
    WriterServer,
    handle_termination,
    load_release,
)
from processor.writing import FIELDS, VERSION, exercise, parse, prompt_digest  # noqa: E402
from scripts.writer_corpus import collect, split  # noqa: E402
from scripts.writer_readback import article_readback, completed_batch  # noqa: E402


def summary(rows: list[dict]) -> dict:
    counts = {}
    for task in (*FIELDS, "article"):
        group = [row for row in rows if row["task"] == task]
        samples = [row["attempts"] for row in group]
        if samples:
            counts[task] = {
                "articles": len(samples),
                "first_pass": sum(not a[0]["error"] for a in samples),
                "retried": sum(len(a) > 1 for a in samples),
                "accepted": sum(not a[-1]["error"] for a in samples),
                "rejected": dict(Counter(a[-1]["error"] for a in samples if a[-1]["error"])),
                "median_seconds": round(statistics.median(row["seconds"] for row in group), 2),
            }
    return counts


def sample_stats(rows, tasks) -> dict:
    """Keep the skipped and attempted denominators visible in every comparison."""
    selected = []
    skipped = Counter()
    for row in rows:
        if reason := exclusion_reason(row.material):
            skipped[reason] += 1
        else:
            selected.append(row)
    names = sorted({row.material.key for row in selected})
    if len(names) != len(selected):
        raise ValueError("duplicate eligible article")
    return {
        "articles": len(rows),
        "eligible": len(names),
        "skipped": skipped.total(),
        "skip_reasons": dict(skipped),
        "eligible_sha256": hashlib.sha256("\n".join(names).encode()).hexdigest(),
        "tasks": dict(
            Counter(task for row in selected for task in row.references if task in tasks)
        ),
    }


def public_report(run: dict) -> dict:
    """Allow only aggregate counts, timings and reproducibility information."""
    if not completed_batch(run):
        raise ValueError("incomplete run")
    fields = (
        "writer",
        "weights_sha256",
        "weights_bytes",
        "retry_limit",
        "runtime_sha256",
        "adapter",
        "sample",
        "threads",
        "variant",
        "split",
        "starts",
        "requests",
        "tokens",
        "startup_s",
        "elapsed_s",
        "stopped",
    )
    # Same inputs and instructions in both the harness and student groups.
    prompts = sorted((row["article"], row["task"], row["prompt_digest"]) for row in run["attempts"])
    return {
        **{field: run[field] for field in fields},
        "request_timeout_s": run.get("request_timeout_s", 90),
        "prompts_sha256": hashlib.sha256(json.dumps(prompts).encode()).hexdigest(),
        "summary": summary(run["attempts"]),
    }


def evaluate(args):
    if os.getenv("CI") or os.getenv("GITHUB_ACTIONS"):
        raise SystemExit("Use the short CI smoke test. Keep draft reviews local.")
    if args.output.resolve().is_relative_to(ROOT):
        raise ValueError("use a review directory outside the repository")
    if args.trial_quantization and (not args.local or args.split != "dev"):
        raise ValueError("compare quantizations only on the local development split")
    extractive = args.variant == "extractive"
    if args.articles and (
        args.variant not in {"student", "extractive"} or args.tasks or args.first_only
    ):
        raise ValueError("--articles uses refresh settings without task overrides")
    if extractive and (not args.articles or args.split != "dev" or args.trial_quantization):
        raise ValueError("the no-inference control is for --articles on dev only")
    if args.free_prose and (not args.articles or args.split != "dev" or extractive):
        raise ValueError("--free-prose is for student --articles on dev only")
    structured = args.articles and not args.free_prose
    ranker = None if extractive else local_ranker()
    if ranker is None and not extractive:
        raise ValueError("AI_STACK_READING_MODEL_DIR must point to verified GTE weights")
    adapter, digest = load_release(args.release) if args.variant == "student" else (None, "")
    raw = args.variant == "plain"
    weights = QUANTIZATIONS[args.trial_quantization] if args.trial_quantization else WEIGHTS
    retries = 0 if raw or args.first_only or extractive else 1
    references = split(collect())[args.split]
    cached = []
    args.output.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if args.output.exists() or (
        args.report and (args.report.exists() or args.report.resolve() == args.output.resolve())
    ):
        raise ValueError("pick an unused file to preserve earlier results")
    run = {
        "writer": VERSION,
        "weights_sha256": "" if extractive else weights.sha256,
        "weights_bytes": 0 if extractive else weights.size,
        "retry_limit": retries,
        "runtime_sha256": "" if extractive else RUNTIME.sha256,
        "sample": sample_stats(references, () if args.articles else (args.tasks or ("guide",))),
        "threads": 0 if extractive else args.threads,
        "request_timeout_s": args.request_timeout,
        "adapter": digest,
        "variant": args.variant,
        "split": args.split,
        "attempts": cached,
    }
    if args.articles:
        # The editorial archive only has long references for a subset of
        # stories. Refresh decisions must be independent of those references.
        run["sample"]["article_outcomes"] = {"feature": 0, "guide": 0, "source": 0}
        if structured:
            run["sample"].update(
                article_mode=ARTICLE_VERSION, layout_requests=0, model_layouts=0, perspectives=0
            )
            run["sample"]["article_outcomes"]["article"] = 0
        else:
            run["sample"]["article_mode"] = "free-prose"
    started = time.monotonic()
    with (
        handle_termination(),
        WriterServer(
            adapter,
            budget=args.budget,
            local=args.local,
            threads=args.threads,
            request_timeout=args.request_timeout,
            constrain=not raw,
            trial_quantization=args.trial_quantization,
        ) as server,
    ):
        writer = None if extractive else BatchWriter(start=lambda: (server, digest))

        def save_progress():
            run.update(
                summary=summary(cached),
                starts=server.starts,
                requests=server.requests,
                tokens=server.output_tokens,
                startup_s=server.startup_s,
            )
            args.output.write_text(json.dumps(run, ensure_ascii=False, indent=2) + "\n")

        for lesson in references:
            m = lesson.material
            if not eligible(m):
                continue
            if structured and (extractive or supports_feature(m)):
                before = time.monotonic()
                count = server.requests
                data = prepare_reading(m, ranker, writer).get("article")
                elapsed = round(time.monotonic() - before, 4)
                requests = server.requests - count
                # A deterministic layout is not an inference or a model success.
                prompt = ""
                if requests:
                    words = "\n".join(msg["content"] for msg in article_plan(m).prompt())
                    prompt = hashlib.sha256(words.encode()).hexdigest()
                result = article_readback(m, data)
                cached.append(
                    {
                        "article": m.key,
                        "task": "article",
                        "source": lesson.source,
                        "prompt_digest": prompt,
                        "seconds": elapsed,
                        "article_data": data,
                        "attempts": [result],
                    }
                )
                sample = run["sample"]
                sample["layout_requests"] += requests
                sample["model_layouts"] += int("adapter" in (data or {}))
                sample["perspectives"] += int("perspective" in (data or {}))
                outcome = "article" if data else "source"
                sample["article_outcomes"][outcome] += 1
                save_progress()
                print(len(cached), outcome, "layout requests", requests, elapsed, flush=True)
                continue
            records = {}

            def draft(task, allowed_retries, *, m=m, source=lesson.source, records=records):
                scores = []

                def review(source, kind, record, scores=scores):
                    review_copy(source, kind, record)
                    scores.append(round(review_topic(ranker, source, kind, record), 4))

                before = time.monotonic()
                results = exercise(m, task, server, raw=raw, retries=allowed_retries, review=review)
                elapsed = round(time.monotonic() - before, 2)
                cached.append(
                    {
                        "article": m.key,
                        "task": task,
                        "source": source,
                        "prompt_digest": prompt_digest(m, task, raw=raw),
                        "seconds": elapsed,
                        "attempts": results,
                        "similarities": scores,
                    }
                )
                save_progress()
                print(len(cached), task, [a["error"] or "ok" for a in results], elapsed, flush=True)
                if results[-1]["error"]:
                    return False
                records[task] = parse(task, results[-1]["text"])
                return True

            if args.articles:
                write_article(
                    m, draft, lambda seconds: server.deadline - time.monotonic() > seconds
                )
                if records:
                    seal(m, digest, records)
                outcome = next((k for k in ("feature", "guide") if k in records), "source")
                run["sample"]["article_outcomes"][outcome] += 1
            else:
                for task in lesson.references:
                    if task in (args.tasks or ("guide",)):
                        draft(task, retries)
    if server.starts and (
        server.starts != 1 or server.process.poll() is None or server.sock.parent.exists()
    ):
        raise RuntimeError("unexpected service lifetime")
    run.update(stopped=True, elapsed_s=round(time.monotonic() - started, 2))
    if not completed_batch(run) or (writer and writer.articles["interrupted"]):
        raise RuntimeError("incomplete batch or interrupted service")
    counts = dict(Counter(row["task"] for row in cached))
    if args.articles:
        if sum(run["sample"]["article_outcomes"].values()) != run["sample"]["eligible"]:
            raise RuntimeError("an eligible article is missing from the evaluation")
        run["sample"]["tasks"] = counts
    elif run["sample"]["tasks"] != counts:
        raise RuntimeError("an eligible task is missing from the evaluation")
    args.output.write_text(json.dumps(run, ensure_ascii=False, indent=2) + "\n")
    if args.report:
        with args.report.open("x", encoding="utf-8") as f:
            json.dump(public_report(run), f, ensure_ascii=False, indent=2)
            f.write("\n")
    print("review", json.dumps(summary(cached), ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=("plain", "harness", "student", "extractive"))
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--report", type=Path, help="also save aggregate results without any drafts"
    )
    parser.add_argument("--split", default="dev", choices=("dev", "test"))
    parser.add_argument(
        "--local", type=Path, help="Local directory with the two hash-verified inference assets"
    )
    parser.add_argument("--release", type=Path, default=RELEASE)
    parser.add_argument(
        "--trial-quantization",
        choices=tuple(QUANTIZATIONS),
        help="Compare a hash-verified local base quantization on dev only",
    )
    parser.add_argument(
        "--first-only", action="store_true", help="Use one identical first prompt per task"
    )
    parser.add_argument("--tasks", nargs="+", choices=tuple(FIELDS))
    parser.add_argument(
        "--articles",
        action="store_true",
        help="Rehearse the refresh path on every eligible article, without writing any posts",
    )
    parser.add_argument("--budget", type=int, default=3600)
    parser.add_argument(
        "--free-prose",
        action="store_true",
        help="Compare the previous unconstrained choice of words on dev, not for publication",
    )
    parser.add_argument(
        "--request-timeout",
        type=int,
        default=90,
        help="Per request, in seconds. Only change with --local on a slow CPU. "
        "The total batch budget still applies.",
    )
    parser.add_argument("--threads", type=int, default=4)
    evaluate(parser.parse_args())
