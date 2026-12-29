"""Development-only contrast sets for questions and recommendations.

For each teacher guide, offer every other guide's advice as a distractor.
This tests discourse relevance, not factual accuracy. No Qwen calls, test
partition, user text or generated posts are involved.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from processor.reading_model import REPOSITORY, REVISION, EvidenceRanker  # noqa: E402
from processor.writer_review import (  # noqa: E402
    ADVICE_MIN,
    HEADING_MIN,
    OPENING_MIN,
    eligible,
    heading_query,
    topic_sources,
)
from processor.writing import parse  # noqa: E402
from scripts.writer_corpus import collect, split  # noqa: E402


def score_pairs(matrix: list[list[float]], threshold: float = ADVICE_MIN) -> dict:
    size = len(matrix)
    if size < 2 or any(len(row) != size or not all(map(math.isfinite, row)) for row in matrix):
        raise ValueError("expected a finite square matrix of article pairings")
    return {
        "threshold": threshold,
        "matching": size,
        "matching_kept": sum(row[i] >= threshold for i, row in enumerate(matrix)),
        "swapped": size * (size - 1),
        "swapped_rejected": sum(
            value < threshold
            for i, row in enumerate(matrix)
            for j, value in enumerate(row)
            if i != j
        ),
    }


def evaluate(directory: Path) -> dict:
    lessons = [r for r in split(collect())["dev"] if eligible(r.material)]
    guides = [parse("guide", row.references["guide"]) for row in lessons]
    ranker = EvidenceRanker(directory, strict=True)
    # Each row is the same advice scored against every candidate introduction.
    scores = ranker.scores(
        [row["trade"] for row in guides], [row["lead"] + row["why"] for row in guides]
    )
    # Each hook gets the maximum over the same masked source lines as
    # publication review. Test swaps without adding other generated text.
    pairs = [
        (query, topic_sources(article.material.for_writing())[1], row["why"] + row["trade"])
        for row, article in zip(guides, lessons, strict=True)
        if (query := heading_query(row["lead"]))
    ]
    columns = []
    queries = [q for q, _, _ in pairs]
    for _, lines, _ in pairs:
        columns.append([max(row) for row in ranker.scores(queries, lines)])
    openings = [list(row) for row in zip(*columns, strict=True)]
    responses = ranker.scores(queries, [answer for _, _, answer in pairs])
    together = [
        [min(a / HEADING_MIN["lead"], b / OPENING_MIN) for a, b in zip(left, right, strict=True)]
        for left, right in zip(openings, responses, strict=True)
    ]
    return {
        "model": REPOSITORY,
        "revision": REVISION,
        "split": "dev",
        "reference_sha256": hashlib.sha256(
            "\n".join(r.references["guide"] for r in lessons).encode()
        ).hexdigest(),
        "advice_vs_question_and_explanation": score_pairs(scores),
        "question_vs_source": score_pairs(openings, HEADING_MIN["lead"]),
        "question_vs_response": score_pairs(responses, OPENING_MIN),
        "question_requires_both": score_pairs(together, 1.0),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path)
    print(json.dumps(evaluate(parser.parse_args().model_dir), indent=2))
