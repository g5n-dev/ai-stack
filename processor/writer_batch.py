"""One short-lived writing service per CLI invocation, after all archive gates."""

from __future__ import annotations

import logging
import os
import signal
import threading
import time
from collections import Counter
from contextlib import contextmanager

from processor.writer_review import eligible, review_copy, review_topic, seal
from processor.writer_service import WriterServer, load_release
from processor.writing import Material, exercise, parse

logger = logging.getLogger(__name__)
# Includes model download and every retry. No work spills into the next run.
BUDGET_SECONDS = 240


def writer_enabled() -> bool:
    return os.environ.get("AI_STACK_WRITER") == "on"


class BatchWriter:
    def __init__(self):
        self.server = None
        self.adapter = ""
        self.stopped = False
        self.counts = Counter()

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
                adapter, self.adapter = load_release()
                self.server = WriterServer(adapter, budget=BUDGET_SECONDS)
            elif not self._has_time(12):
                self.close()
                return None
            evidence = material.for_writing().extract()
            rich = len(evidence.splitlines()) >= 3 and len(evidence) >= (
                240 if any("\u4e00" <= c <= "\u9fff" for c in evidence) else 600
            )
            if rich:
                feature = self._draft(material, "feature", ranker)
                if feature:
                    records["feature"] = feature
                    # A measurement from one sentence takes priority over
                    # a generated illustration of the same idea.
                    measured = "compare" in material.outline or "rate" in material.outline
                    if not measured and self._has_time(40):
                        diagram = self._draft(material, "diagram", ranker)
                        if diagram:
                            records["diagram"] = diagram
            # A rejected feature has one chance at a shorter, grounded reading.
            if not records and (not rich or self._has_time(15)):
                guide = self._draft(material, "guide", ranker, retries=0 if rich else 1)
                if guide:
                    records["guide"] = guide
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
