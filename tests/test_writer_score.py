import hashlib
import json

import pytest

from scripts.score_writer import candidates, score


def draft(article, task, ok=True):
    return {
        "article": article * 64,
        "task": task,
        "attempts": [{"text": "local text", "error": "" if ok else "unsupported"}],
    }


def sample():
    cohort = "\n".join(key * 64 for key in "abc")
    return {
        "stopped": True,
        "starts": 1,
        "weights_sha256": "1" * 64,
        "adapter": "2" * 64,
        "split": "dev",
        "sample": {
            "articles": 4,
            "eligible": 3,
            "skipped": 1,
            "tasks": {"feature": 2, "diagram": 1, "guide": 2},
            "eligible_sha256": hashlib.sha256(cohort.encode()).hexdigest(),
            "article_outcomes": {"feature": 1, "guide": 1, "source": 1},
        },
        "attempts": [
            draft("a", "feature"), draft("a", "diagram"),
            draft("b", "feature", False), draft("b", "guide"),
            draft("c", "guide", False),
        ],
    }


def test_one_score_per_article_and_factual_errors_zero_out_the_whole_story():
    run = sample()
    first, second, fallback = candidates(run)
    report = score(run, {first: [2, 2, 2, 2], second: [4, 2, 2, 1]})
    assert "local text" not in json.dumps(report)
    assert report["points"] == 9 and report["fact_pass"] == 1
    assert report["source_only"] == report["fact_zero"] == report["skipped"] == 1
    assert report["dimensions"]["facts"] == {
        "assessed": 6, "credited": 4, "possible_accepted": 8, "possible_eligible": 12,
    }
    assert sum(column["credited"] for column in report["dimensions"].values()) == 9
    assert report["possible_accepted"] == 20 and report["possible_eligible"] == 30
    assert report["articles"][first]["diagram"]
    assert report["articles"][fallback]["credit"] == 0
    assert "marks" not in report["articles"][fallback]


def test_dropping_a_diagram_or_a_skipped_article_invalidates_review():
    run = sample()
    run["attempts"].pop(1)
    with pytest.raises(ValueError, match="task set"):
        candidates(run)
    run = sample()
    run["sample"]["skipped"] = 0
    with pytest.raises(ValueError, match="denominator"):
        candidates(run)


def test_skip_breakdown_must_match_denominator_and_never_expose_article_text():
    run = sample()
    first, second, _ = candidates(run)
    run["sample"]["skip_reasons"] = {"excluded_content": 1}
    result = score(run, {first: [1, 1, 1, 1], second: [2, 1, 1, 1]})
    assert result["skip_reasons"] == {"excluded_content": 1}
    for bad in ({"source text": 1}, {"insufficient_context": 2}, {"excluded_content": True}, []):
        run["sample"]["skip_reasons"] = bad
        with pytest.raises(ValueError, match="skip reasons"):
            candidates(run)


def test_source_only_articles_stay_in_the_denominator_even_if_no_draft_passes():
    run = sample()
    for row in run["attempts"]:
        row["attempts"][-1]["error"] = "unsupported"
    run["attempts"].pop(1)
    run["sample"]["tasks"]["diagram"] = 0
    run["sample"]["article_outcomes"] = {"source": 3}
    result = score(run, {})
    assert result["points"] == result["accepted"] == result["fact_zero"] == 0
    assert result["source_only"] == 3 and result["possible_eligible"] == 30
    assert result["dimensions"]["decision"]["possible_accepted"] == 0


def test_review_cannot_skip_drafts_or_reuse_marks_after_diagram_changes():
    run = sample()
    first, second, _ = candidates(run)
    with pytest.raises(ValueError, match="review every"):
        score(run, {first: [4, 2, 2, 2]})
    marks = {first: [4, 2, 2, 1], second: [4, 0, 1, 2]}
    run["attempts"][1]["attempts"][0]["text"] = "another drawing"
    with pytest.raises(ValueError, match="review every"):
        score(run, marks)
    run["attempts"].pop()
    with pytest.raises(ValueError, match="article set"):
        score(run, marks)


@pytest.mark.parametrize("bad", [[5, 2, 2, 2], [4, 1, True, 0], [4, 2, 2], [4, -1, 2, 1]])
def test_invalid_marks_are_not_published(bad):
    run = sample()
    first, second, _ = candidates(run)
    with pytest.raises(ValueError, match="mark"):
        score(run, {first: bad, second: [4, 2, 1, 1]})
