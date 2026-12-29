"""Development-only contrast sets for questions, recommendations and diagrams.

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
    DIAGRAM_POINT_MIN,
    HEADING_MIN,
    OPENING_MIN,
    eligible,
    heading_query,
    point_queries,
    topic_sources,
)
from processor.writing import parse  # noqa: E402
from scripts.writer_corpus import collect, split  # noqa: E402


def score_pairs(matrix: list[list[float]], threshold: float = ADVICE_MIN) -> dict:
    return score_matches(matrix, list(range(len(matrix))), len(matrix), threshold)


def score_matches(
    matrix: list[list[float]], expected: list[int], columns: int, threshold: float
) -> dict:
    """Compare each question or point to its source and all other sources."""
    if (
        columns < 2
        or not matrix
        or len(matrix) != len(expected)
        or any(not 0 <= i < columns for i in expected)
        or any(len(row) != columns or not all(map(math.isfinite, row)) for row in matrix)
    ):
        raise ValueError("expected a finite matrix of article pairings")
    return {
        "threshold": threshold,
        "matching": len(matrix),
        "matching_kept": sum(row[i] >= threshold for i, row in zip(expected, matrix, strict=True)),
        "swapped": len(matrix) * (columns - 1),
        "swapped_rejected": sum(
            value < threshold
            for i, row in zip(expected, matrix, strict=True)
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
    # Only a subset of the eligible articles has a reference diagram.
    # Use all eligible sources as distractors for each individual point.
    diagrams = [
        (i, r.references["diagram"]) for i, r in enumerate(lessons) if "diagram" in r.references
    ]
    points = [(i, q) for i, text in diagrams for q in point_queries(parse("diagram", text))]
    point_columns = []
    for article in lessons:
        lines = topic_sources(article.material.for_writing(), "diagram")[1]
        point_columns.append([max(row) for row in ranker.scores([q for _, q in points], lines)])
    point_scores = [list(row) for row in zip(*point_columns, strict=True)]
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
        "diagram_reference_sha256": hashlib.sha256(
            "\n".join(text for _, text in diagrams).encode()
        ).hexdigest(),
        "diagram_point_vs_source": score_matches(
            point_scores, [i for i, _ in points], len(lessons), DIAGRAM_POINT_MIN
        ),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path)
    print(json.dumps(evaluate(parser.parse_args().model_dir), indent=2))
