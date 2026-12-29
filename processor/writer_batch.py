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
            logger.info(
                "Qwen batch closed: starts=%d requests=%d tokens=%d startup=%.2fs checks=%s",
                self.server.starts,
                self.server.requests,
                self.server.output_tokens,
                self.server.startup_s,
                dict(self.counts),
            )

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
        if self.stopped or ranker is None or not eligible(material):
            return None
        records = {}
        try:
            if not self.server:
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
            self.close()
        if not records:
            return None
        try:
            return seal(material, self.adapter, records)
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
        finally:
            if main:
                signal.signal(signal.SIGTERM, previous)
