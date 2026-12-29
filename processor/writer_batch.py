"""One short-lived writing service per CLI invocation, after all archive gates."""

from __future__ import annotations

import logging
import os
import signal
import threading
import time
from collections import Counter
from collections.abc import Callable
from contextlib import contextmanager
from pathlib import Path

from processor.writer_prompt import supports_feature
from processor.writer_review import eligible, review_copy, review_topic, seal
from processor.writer_service import WriterServer, load_release
from processor.writing import Material, exercise, parse

logger = logging.getLogger(__name__)
# Includes model download and every retry. No work spills into the next run.
BUDGET_SECONDS = 240


def writer_enabled() -> bool:
    return os.environ.get("AI_STACK_WRITER") == "on"


def write_article(
    material: Material,
    draft: Callable[[str, int], bool],
    has_time: Callable[[int], bool],
) -> None:
    """Use the same evidence and fallback decisions in a refresh and local review.

    A callback saves accepted sections as they finish. If an optional diagram
    times out, the caller still has the checked feature.
    """
    if not supports_feature(material):
        draft("guide", 1)
    elif draft("feature", 0):
        measured = "compare" in material.outline or "rate" in material.outline
        if not measured and has_time(40):
            draft("diagram", 0)
    elif has_time(15):
        draft("guide", 0)


class BatchWriter:
    def __init__(self, *, start: Callable[[], tuple[WriterServer, str]] | None = None):
        self.server = None
        self.adapter = ""
        self._start = start or self._new_server
        self.stopped = False
        self.counts = Counter()
        self.articles = Counter()
        self.saved = Counter()
        self._started_at = None
        self.elapsed_s = 0.0

    @staticmethod
    def _new_server():
        adapter, digest = load_release()
        return WriterServer(adapter, budget=BUDGET_SECONDS), digest

    def close(self):
        if self.stopped:
            return
        self.stopped = True
        if self.server:
            self.server.close()
            if self._started_at is not None:
                self.elapsed_s = round(time.monotonic() - self._started_at, 2)
            logger.info(
                "Qwen batch closed: starts=%d requests=%d tokens=%d startup=%.2fs checks=%s",
                self.server.starts,
                self.server.requests,
                self.server.output_tokens,
                self.server.startup_s,
                dict(self.counts),
            )

    def record_saved(self, meta: dict) -> None:
        """Count the post only after the Markdown write succeeds."""
        if meta.get("source_capture_mode") == "metadata_only":
            self.saved["metadata"] += 1
        elif meta.get("content_mode") != "source_brief":
            self.saved["other"] += 1
        else:
            hint = meta.get("reading_hint")
            writer = hint.get("writer") if isinstance(hint, dict) else None
            if isinstance(writer, dict) and self.adapter and writer.get("adapter") == self.adapter:
                self.saved["feature" if "feature" in writer else "guide"] += 1
                if "diagram" in writer:
                    self.saved["diagram"] += 1
            else:
                self.saved["source"] += 1

    def report(self):
        # All values are local counts. Never publish a title, prompt, URL,
        # generated prose, exception text or a crawler-provided dictionary.
        counts, saved = self.articles, self.saved
        starts = self.server.starts if self.server else 0
        requests = self.server.requests if self.server else 0
        total = sum(saved[k] for k in ("metadata", "source", "guide", "feature", "other"))
        logger.info("Writing decisions: articles=%s saved=%s", dict(counts), dict(saved))
        if path := os.environ.get("GITHUB_STEP_SUMMARY"):
            lines = (
                "\n### 新稿写入 · Qwen3.5-0.8B\n\n"
                "| 证据合格且有抽取模型 | 已请求生成 | 通过复核 | 写入导读 | 写入短文 | 附图解 |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                f"| {counts['eligible']} | {counts['submitted']} | {counts['accepted']} | "
                f"{saved['guide']} | {saved['feature']} | {saved['diagram']} |\n\n"
                f"共写入 {total} 篇，含标题线索 {saved['metadata']} 篇、保留来源 "
                f"{saved['source']} 篇、其他写作流程 {saved['other']} 篇。"
                "图解随短文写入，不另计篇数。\n\n"
                f"服务启动 {starts} 次，请求 {requests} 次，运行 {self.elapsed_s} 秒。"
                f"中断 {counts['interrupted']} 次，缺少抽取模型 {counts['no_ranker']} 篇。"
                "这里统计本轮写入，最终上线以部署验证为准。\n"
            )
            try:
                with Path(path).open("a", encoding="utf-8") as stream:
                    stream.write(lines)
            except OSError:
                logger.warning("Could not append the writing summary")

    def _draft(self, material, task, ranker, retries=0):
        def review(source, kind, record):
            review_copy(source, kind, record)
            review_topic(ranker, source, kind, record)

        attempts = exercise(material, task, self.server, retries=retries, review=review)
        for attempt in attempts:
            self.counts[task + "." + (attempt["error"] or "ok")] += 1
        if attempts[-1]["error"]:
            return None
        return parse(task, attempts[-1]["text"])

    def _has_time(self, seconds):
        return self.server.deadline - time.monotonic() > seconds

    def write(self, material: Material, ranker) -> dict | None:
        if ranker is None:
            self.articles["no_ranker"] += 1
            return None
        if not eligible(material):
            return None
        self.articles["eligible"] += 1
        if self.stopped:
            return None
        records = {}
        before = self.server.requests if self.server else 0
        try:
            if not self.server:
                self._started_at = time.monotonic()
                self.server, self.adapter = self._start()
            elif not self._has_time(12):
                self.close()
                return None

            def draft(task, retries):
                record = self._draft(material, task, ranker, retries=retries)
                if record:
                    records[task] = record
                return bool(record)

            write_article(material, draft, self._has_time)
        except Exception as error:
            # A broken model cannot block a checked source brief, trigger more
            # downloads or leak a prompt into CI. Keep a finished feature if
            # only its optional diagram timed out.
            logger.warning("Local writing stopped (%s), preserving sources", type(error).__name__)
            self.articles["interrupted"] += 1
            self.close()
        finally:
            if self.server and self.server.requests > before:
                self.articles["submitted"] += 1
        if not records:
            return None
        try:
            result = seal(material, self.adapter, records)
            self.articles["accepted"] += 1
            return result
        except (KeyError, TypeError, ValueError):
            # A failed offline round trip must not discard a valid source.
            self.counts["rejected_on_recheck"] += 1
            return None


@contextmanager
def writing_batch():
    if not writer_enabled():
        yield None
        return
    writer = BatchWriter()

    def terminate(signum, frame):
        raise SystemExit(128 + signum)

    main = threading.current_thread() is threading.main_thread()
    if main:
        previous = signal.signal(signal.SIGTERM, terminate)
    try:
        yield writer
    finally:
        try:
            writer.close()
            writer.report()
        finally:
            if main:
                signal.signal(signal.SIGTERM, previous)
