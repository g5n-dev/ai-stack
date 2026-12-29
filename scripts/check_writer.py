"""CI integration probe. Two languages, one ephemeral Qwen process, no Posts."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from processor.reading_guide import reading_hint  # noqa: E402
from processor.reading_model import EvidenceRanker  # noqa: E402
from processor.writer_review import review_copy, review_topic, seal  # noqa: E402
from processor.writer_service import RELEASE, WriterServer, load_release  # noqa: E402
from processor.writing import Material, exercise, parse  # noqa: E402

# Fixed synthetic inputs. They contain neither target sentences nor private material.
PROBES = [
    (
        "模型裁判会偏爱先出现的答案吗？",
        "评分会受到候选顺序的影响，怎样才能识别这种偏差？"
        "我们给同一问题的两份答卷交换顺序，记录评分模型的选择是否跟着改变。"
        "对照实验保留两份答卷的原文，并且在两轮中使用相同的评分标准。",
    ),
    (
        "Measuring semantic cache errors",
        "A support chatbot sometimes reuses an answer that belongs to a different question. "
        "We compare each incoming question with prior questions, "
        "then review pairs with similar meanings. "
        "We audit false matches by varying the similarity threshold on the same set of queries. "
        "The test is limited to a single product manual and does not measure speed.",
    ),
]


def check(model_dir: Path, release: Path, local: Path | None) -> dict:
    ranker = EvidenceRanker(model_dir, strict=True)
    adapter, digest = load_release(release)
    checks = Counter()

    def review(m, task, record):
        review_copy(m, task, record)
        review_topic(ranker, m, task, record)

    with WriterServer(adapter, budget=200, local=local) as server:
        for title, text in PROBES:
            hint = reading_hint(title, "source_brief", "## 来源摘要/节选\n\n> " + text, ranker)
            source = Material(title, text, hint["spans"], hint.get("outline", {}))
            (attempt,) = exercise(source, "guide", server, retries=0, review=review)
            record = parse("guide", attempt["text"])
            if not attempt["error"]:
                seal(source, digest, {"guide": record})
            checks[attempt["error"] or "accepted"] += 1
    if (
        server.starts != 1
        or server.requests != len(PROBES)
        or server.process.poll() is None
        or server.sock.parent.exists()
    ):
        raise ValueError("writer service lifetime incorrect")
    result = {
        "starts": server.starts,
        "requests": server.requests,
        "tokens": server.output_tokens,
        "startup_s": server.startup_s,
        "stopped": True,
        "temporary_files": 0,
        "checks": checks,
    }
    print(json.dumps(result, ensure_ascii=False))
    if not checks["accepted"]:
        raise ValueError("no probe cleared publication review")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("--release", type=Path, default=RELEASE)
    parser.add_argument(
        "--local", type=Path, help="Use hash-verified local assets for offline diagnostics"
    )
    args = parser.parse_args()
    check(args.model_dir, args.release, args.local)
