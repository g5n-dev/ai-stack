"""Use synthetic frames for provider changes and the real committed snapshot for offline checks."""

from __future__ import annotations

import json
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import requests
import yaml

from scripts import model_benchmarks as ranks


@pytest.fixture
def boards():
    return json.loads(ranks.FILE.read_bytes())


def public_arena(key="arena", *, stamp="2026-12-20"):
    rows = [
        {
            "name": f"Example {i}",
            "score": 1300 - i,
            "url": ranks.arena_url(key) + f"/models/row-{i}",
            "p50_usd": 0.12 if i != 1 else None,
        }
        for i in range(4)
    ]
    return dict(
        edition=ranks.ARENAS[key][1],
        size=4,
        rows=rows,
        checked=stamp,
        as_of=stamp,
        retained=True,
        cost_unit=ranks.cost_unit(key),
    )


def test_export_confirms_scores_without_changing_page_date_cost_or_previous(boards, monkeypatch):
    from scripts import arena_export

    board = public_arena()
    today = datetime.fromisoformat("2026-12-28").date()
    rev = "a" * 40
    data = {k: dict(v, retained=False) for k, v in boards.items()}
    data.update(arena=board, agent=dict(boards["agent"], retained=True))
    calls = []

    def get(key, revision, deadline):
        calls.append((key, revision))
        return "2026-12-21", ranks.observation_names(board)

    monkeypatch.setattr(arena_export, "revision", lambda deadline: rev)
    monkeypatch.setattr(arena_export, "fetch", get)
    ranks.reconcile_exports(data, today)
    updated = data["arena"]
    assert updated == dict(
        board, arena_export=arena_export.publication("arena", rev, "2026-12-21", str(today))
    )
    assert updated["checked"] == "2026-12-20" and updated["retained"]
    ranks.reconcile_exports(data, today)
    assert calls == [("arena", rev)] and data["arena"] == updated
    assert data["agent"] == dict(boards["agent"], retained=True)
    # A stale export never restores a prior ordering or refreshes its checked date.
    monkeypatch.setattr(arena_export, "revision", lambda deadline: "b" * 40)
    monkeypatch.setattr(arena_export, "fetch", lambda *a: ("2026-12-18", []))
    ranks.reconcile_exports(data, today + timedelta(days=1))
    assert data["arena"] == updated


def test_score_only_release_and_return_to_profiles_preserve_comparisons():
    first = public_arena()
    first["previous"] = ranks.ranking_snapshot("arena", public_arena(stamp="2026-12-12"))
    today = datetime.fromisoformat("2026-12-28").date()
    new = [["Example 2", 1500], ["New", 1491], ["Example 0", 1407], ["New", 1280]]
    current = ranks.apply_export("arena", first, "c" * 40, "2026-12-21", new, today)
    ranks.validate_board("arena", current, today)
    assert current["as_of"] == "2026-12-21" and not current["retained"]
    assert current["previous"]["rows"] == ranks.observation_names(first)
    assert current["previous"]["source"] == current["past_weeks"][0]["source"] == "archive"
    assert current["past_weeks"][0]["rows"] == ranks.observation_names(first)
    assert current["rows"][1]["record"] != current["rows"][3]["record"]
    assert "cost_unit" not in current
    assert all("p50_usd" not in r and "url" not in r for r in current["rows"])
    # Retrying a publication never creates a fresh comparison.
    again = ranks.apply_export("arena", current, "d" * 40, "2026-12-21", new, today)
    ranks.validate_board("arena", again, today)
    assert again["rows"] == current["rows"] and again["previous"] == current["previous"]
    # The same scores can be republished. Update the publisher reference,
    # keep the date they first appeared, and never add a spurious title defense.
    other = ranks.apply_export("arena", current, "e" * 40, "2026-12-25", new, today)
    ranks.validate_board("arena", other, today)
    assert other["arena_export"]["as_of"] == "2026-12-25"
    assert other == dict(current, arena_export=other["arena_export"])
    newer = public_arena(stamp="2026-12-26")
    previous = ranks.previous_period("arena", newer, current)
    assert previous["rows"] == new and previous["source"] == "archive"
    assert (
        ranks.previous_period("arena", public_arena(stamp="2026-12-21"), current)
        == current["previous"]
    )
    for bad in (
        dict(current, arena_export=dict(current["arena_export"], url="https://example.com/test")),
        dict(current, arena_export=dict(current["arena_export"], as_of="2026-12-20")),
        dict(current, previous=ranks.ranking_snapshot("arena", first)),
        dict(current, cost_unit=ranks.cost_unit("arena")),
        dict(current, rows=[first["rows"][0], *current["rows"][1:]]),
    ):
        with pytest.raises((KeyError, ValueError)):
            ranks.validate_board("arena", bad, today)


@pytest.mark.parametrize(
    "issue", ["conflict", "future", "truncated", "different", "flat", "markup", "io"]
)
def test_export_failure_never_overwrites_primary_or_reports_text(
    boards, monkeypatch, capsys, issue
):
    from scripts import arena_export

    first = public_arena()
    today = datetime.fromisoformat("2026-12-28").date()
    data = {k: dict(v, retained=False) for k, v in boards.items()}
    data["arena"] = first

    def get(*_):
        pairs = ranks.observation_names(first)
        pairs[0][1] = 1450
        if issue == "flat":
            for pair in pairs:
                pair[1] = 1450
        if issue == "markup":
            pairs[1][0] = "<script>"
        if issue == "io":
            raise requests.Timeout("publisher text")
        if issue == "truncated":
            pairs = pairs[:1]
        if issue == "different":
            pairs = [["New", 1440], ["Other", 1430], ["Unrelated", 1410]]
        day = {"conflict": first["as_of"], "future": "2027-01-01"}.get(issue, "2026-12-26")
        return day, pairs

    monkeypatch.setattr(arena_export, "revision", lambda deadline: "c" * 40)
    monkeypatch.setattr(arena_export, "fetch", get)
    ranks.reconcile_exports(data, today)
    assert data["arena"] == first and "arena_export" not in first
    assert "publisher text" not in capsys.readouterr().out


@pytest.mark.parametrize(
    "issue",
    [
        "",
        "revision",
        "partial",
        "category",
        "truncated",
        "rank",
        "index",
        "day",
        "duplicate",
        "order",
        "size",
        "short",
        "nan",
        "timeout",
    ],
)
def test_export_requires_every_page_of_same_release(monkeypatch, issue):
    from scripts import arena_export

    rev = "b" * 40
    observed = []

    def read(client, url, params, deadline):
        assert url == arena_export.FILTER
        assert params["config"] == "text_style_control" and params["split"] == "latest"
        assert params["where"] == "\"category\"='chinese'"
        offset = params["offset"]
        observed.append(offset)
        entries = [
            {
                "row_idx": 437 + i,
                "truncated_cells": [],
                "row": {
                    "model_name": f"Model {i}",
                    "category": "chinese",
                    "rating": 1400.5 - i,
                    "rank": i + 1,
                    "leaderboard_publish_date": "2026-12-24",
                },
            }
            for i in range(offset, min(offset + 100, 103))
        ]
        record = dict(rows=entries, partial=False, num_rows_total=103, num_rows_per_page=100)
        if not offset:
            return record, rev
        cell = entries[-1]
        if issue == "partial":
            record["partial"] = True
        if issue == "truncated":
            cell["truncated_cells"] = ["model_name"]
        if issue == "index":
            cell["row_idx"] = 0
        if issue == "duplicate":
            entries[-1] = entries[0]
        if issue == "size":
            record["num_rows_total"] = 102
        if issue == "short":
            entries.pop()
        for label, (field, value) in {
            "rank": ("rank", 10),
            "category": ("category", "overall"),
            "day": ("leaderboard_publish_date", "2026-12-25"),
            "nan": ("rating", float("nan")),
            "order": ("rating", 1600),
        }.items():
            if label == issue:
                cell["row"][field] = value
        return record, rev if issue != "revision" else "c" * 40

    monkeypatch.setattr(arena_export, "read_json", read)
    if issue == "timeout":
        monkeypatch.undo()
        with pytest.raises(TimeoutError):
            arena_export.fetch("arena-zh", rev, 0)
        return
    if issue:
        with pytest.raises(ValueError):
            arena_export.fetch("arena-zh", rev, 42)
    else:
        day, pairs = arena_export.fetch("arena-zh", rev, 42)
        assert day == "2026-12-24" and len(pairs) == 103
        assert pairs[0] == ["Model 0", 1401] and pairs[-1] == ["Model 102", 1299]
    assert observed == [0, 100]


@pytest.mark.parametrize("mode", ["retry", "late", "redirect", "oversize", "wrong_dataset"])
def test_export_http_limits_and_retry_budget(mode, monkeypatch):
    from scripts import arena_export

    calls = []
    sha = "e" * 40

    def read(session, method, url, **kwargs):
        assert method == "GET" and url == arena_export.CATALOG and not kwargs["allow_redirects"]
        assert kwargs["stream"] and callable(session.auth)
        calls.append(url)
        if mode in ("retry", "late") and len(calls) == 1:
            raise requests.Timeout()
        response = requests.Response()
        response.status_code = 302 if mode == "redirect" else 200
        dataset = "other" if mode == "wrong_dataset" else arena_export.DATASET
        body = json.dumps({"id": dataset, "sha": sha}).encode()
        response._content = body + (b" " * (256 * 1024) if mode == "oversize" else b"")
        response._content_consumed = True
        return response

    monkeypatch.setattr(requests.Session, "request", read)
    deadline = arena_export.time.monotonic() + (5 if mode == "late" else 40)
    if mode == "retry":
        assert arena_export.revision(deadline) == sha
        assert len(calls) == 2
    else:
        with pytest.raises(requests.Timeout if mode == "late" else ValueError):
            arena_export.revision(deadline)
        assert len(calls) == 1


def test_snapshot_and_validation_are_offline(monkeypatch, boards):
    monkeypatch.setattr(
        ranks, "read", lambda *args, **kw: pytest.fail("offline test made HTTP request")
    )
    ranks.verify(boards, datetime.now(UTC).date())
    assert len(boards) == 38
    for key, board in boards.items():
        assert 3 <= len(board["rows"]) <= 3000
        if ranks.exported(board):
            assert key in ranks.arena_export.BOARDS
            assert all("p50_usd" not in row and "url" not in row for row in board["rows"])
        elif key in ranks.ARENAS:
            assert board["cost_unit"] == ranks.cost_unit(key)
            assert all("p50_usd" in row for row in board["rows"])
    assert {k for k in boards if k.startswith(("asr-", "tts-"))} == ranks.LOWER


def test_snapshot_advances_without_nesting_or_trusting_a_remote_previous(boards):
    today = datetime.now(UTC).date() + timedelta(days=1)
    first = public_arena(stamp=today.isoformat())
    first["as_of"] = (today - timedelta(days=3)).isoformat()
    first.pop("previous", None)
    first.pop("past_weeks", None)
    seeded = dict(boards, arena=first)

    def crawl(source, candidate):
        return ranks.refresh(
            source,
            today,
            [(k, lambda k=k: candidate if k == "arena" else boards[k]) for k in ranks.SOURCES],
        )

    second = dict(
        first, as_of=(today - timedelta(days=2)).isoformat(), previous={"source": "not our history"}
    )
    current = crawl(seeded, second)
    prev = current["arena"]["previous"]
    assert prev["as_of"] == first["as_of"] and prev["source"] == "snapshot"
    assert prev["rows"] == [[row["url"].rsplit("/", 1)[1], row["score"]] for row in first["rows"]]
    again = deepcopy(second)
    again["rows"][0]["p50_usd"] = 0.07
    assert crawl(current, again)["arena"]["previous"] == prev
    failed = crawl(current, dict(again, rows=[]))
    assert failed["arena"] == dict(current["arena"], retained=True)
    third = crawl(failed, dict(second, as_of=today.isoformat()))
    assert third["arena"]["previous"] == ranks.ranking_snapshot("arena", second)
    assert "previous" not in third["arena"]["previous"]
    assert not third["arena"]["retained"]


def test_closed_weeks_keep_final_publication_not_checks_or_daily_duplicates(boards):
    board = public_arena()
    snapshot = ranks.ranking_snapshot("arena", board)

    def day(stamp):
        return dict(snapshot, as_of=stamp)

    first = dict(previous=day("2026-12-23"), past_weeks=[day("2026-12-18")])
    latest = day("2026-12-24")
    current = day("2026-12-28")
    assert ranks.closed_weeks(first, current, latest) == [day("2026-12-18")]
    last = dict(first, previous=latest)
    # Tuesday's comparison still has access to the previous week's Thursday.
    assert ranks.closed_weeks(last, day("2026-12-29"), current) == [day("2026-12-18"), latest]
    december = [day("2026-12-18"), latest]
    assert ranks.closed_weeks(last, day("2027-01-01"), current) == december
    # Friday and Thursday belong to the same week but different years.
    split = dict(previous=day("2026-12-31"), past_weeks=december)
    assert ranks.closed_weeks(split, day("2027-01-02"), day("2027-01-01")) == [
        *december,
        day("2026-12-31"),
    ]
    assert ranks.closed_weeks(last, day("2027-01-04"), current) == december
    assert ranks.closed_weeks(last, day("2028-01-04"), current) == []
    history = dict(
        board, as_of="2026-12-29", checked="2026-12-30", previous=current, past_weeks=[latest]
    )
    ranks.validate_board("arena", history, datetime.fromisoformat("2026-12-30").date())
    for invalid in ([current], [latest, latest], [None]):
        with pytest.raises(ValueError):
            ranks.validate_board(
                "arena",
                dict(history, past_weeks=invalid),
                datetime.fromisoformat("2026-12-30").date(),
            )


def test_comparison_resets_on_protocol_or_dataset_change():
    last = {
        "edition": "v1.2.3",
        "as_of": "2026-01-10",
        "datasets": 7,
        "rows": [{"name": "Speech", "score": 0.91}],
    }
    nxt = dict(last, as_of="2026-01-11", edition="v1.2.4")
    assert ranks.previous_period("tts-zh", nxt, last)["rows"] == [["Speech", 0.91]]
    assert ranks.previous_period("tts-zh", dict(nxt, datasets=8), last) is None
    assert ranks.previous_period("tts-zh", dict(nxt, edition="v1.3.0"), last) is None
    assert ranks.previous_period("helm", nxt, last) is None


@pytest.mark.parametrize("bad", ["date", "label", "fields", "score", "order", "origin", "nested"])
def test_previous_is_bounded_ordered_and_only_factual(boards, bad):
    board = public_arena()
    prior = ranks.ranking_snapshot("arena", board)
    prior["as_of"] = "2024-01-01"
    board["previous"] = prior
    ranks.validate_previous("arena", board)
    if bad == "date":
        prior["as_of"] = board["as_of"]
    if bad == "label":
        prior["rows"][0][0] = "https://example.invalid/"
    if bad == "fields":
        prior["rows"][1].append("<img>")
    if bad == "score":
        prior["rows"][0][1] = float("inf")
    if bad == "order":
        prior["rows"].reverse()
    if bad == "origin":
        prior["source"] = "estimated"
    if bad == "nested":
        prior["previous"] = {}
    with pytest.raises(ValueError):
        ranks.validate_board("arena", board, datetime.now(UTC).date())


def test_refresh_guard_and_handoff_cover_only_the_single_score_file():
    text = Path(".github/workflows/deploy.yml").read_text()
    validation = yaml.safe_load(text)["jobs"]["validate"]
    step = next(
        s for s in validation["steps"] if "model_benchmarks.py --refresh" in s.get("run", "")
    )
    assert "github.event_name == 'schedule'" in step["if"]
    assert "github.event_name == 'workflow_dispatch' && inputs.refresh_data" in step["if"]
    reader = next(s for s in validation["steps"] if "poppler-utils" in s.get("run", ""))
    assert reader["if"] == step["if"]
    assert validation["steps"].index(reader) < validation["steps"].index(step)
    assert "secrets." not in str(validation)
    assert text.count("--allowed-path 'blog/data/model_benchmarks.json'") == 1
    assert text.count("$root/blog/data/model_benchmarks.json") == 1
    assert text.count("cp /tmp/persist-input/blog/data/model_benchmarks.json") == 1
    assert (
        "scripts/model_benchmarks.py --check" in Path("scripts/rebuild_release_data.sh").read_text()
    )
    assert "tests/test_model_benchmarks.py" in Path(".github/workflows/ci.yml").read_text()


@pytest.mark.parametrize(
    "problem",
    [
        "timeout",
        "empty",
        "older",
        "future",
        "format",
        "wrong order",
        "NaN",
        "duplicate",
        "url",
        "markup",
    ],
)
def test_one_bad_board_never_overwrites_the_last_verified_rows(boards, problem):
    today = datetime.now(UTC).date() + timedelta(days=1)
    for key in ranks.ARENAS:
        boards[key] = public_arena(key, stamp=today.isoformat())

    def failing():
        candidate = deepcopy(boards["arena"])
        rows = candidate["rows"]
        if problem == "timeout":
            raise requests.Timeout()
        if problem == "empty":
            rows.clear()
        if problem == "older":
            candidate["as_of"] = "2000-01-01"
        if problem == "future":
            candidate["as_of"] = (today + timedelta(days=1)).isoformat()
        if problem == "format":
            candidate["as_of"] = candidate["as_of"].replace("-", "")
        if problem == "wrong order":
            rows.reverse()
        if problem == "NaN":
            rows[0]["score"] = float("nan")
        if problem == "duplicate":
            rows[1]["name"] = rows[0]["name"].upper()
        if problem == "url":
            rows[0]["url"] = "https://arena.ai.example.org/path"
        if problem == "markup":
            rows[0]["name"] = "<p>not a model</p>"
        return candidate

    sources = [
        (k, failing if k == "arena" else (lambda name=k: boards[name])) for k in ranks.SOURCES
    ]
    result = ranks.refresh(boards, today, sources)
    assert result["arena"] == dict(boards["arena"], retained=True)
    for key in result.keys() - {"arena"}:
        assert result[key] == dict(boards[key], checked=today.isoformat(), retained=False)
    # A rollback is detectable only when there is a previous edition.
    if problem != "older":
        with pytest.raises(ValueError, match="Missing initial"):
            ranks.refresh({}, today, [("arena", failing)])


def test_mmmu_uses_pro_overall_excludes_human_and_tool_runs_and_marks_author():
    def item(name, score, kind="proprietary", source=None):
        return {
            "info": {"name": name, "type": kind, "date": "2026-01-05"},
            "pro": {"overall": score, "source": source},
            "test": {"overall": "99.9"},
        }

    result = ranks.mmmu_scores(
        {
            "leaderboardData": [
                item("Human", 100, "human_expert"),
                item("A w/ tools", "97.7"),
                item("D w/ Python", "99.2"),
                item("E with code interpreter", "99.2"),
                item("Random", "93", "random_frequent"),
                item("A w/o tools", "80.1", source="author"),
                item("B", "84.3", "open_source"),
                item("C", "-"),
            ]
        }
    )
    assert result["rows"] == [
        dict(name="B", score=84.3, author=False, license="open_source", facets=[None] * 4),
        dict(name="A w/o tools", score=80.1, author=True, license="proprietary", facets=[None] * 4),
    ]


def test_asr_chinese_reorders_by_cer_and_keeps_parallel_results():
    f = {
        "headers": ["Rank", "Model", "Average ER ⬇️", "🇨🇳 Chinese"],
        "data": [
            [i, f'<a href="https://huggingface.co/hf/model-{i}">speaker{i}</a> NEW', i, v]
            for i, v in enumerate([7.01, 1.31, None, 1.31], 1)
        ],
    }
    data = {
        "components": [
            {
                "type": "dropdown",
                "props": {
                    "value": "latest",
                    "choices": [
                        ["Latest results (v1.2.3)", "latest"],
                        ["(v1.2.3 · 30-11-2026) text", "30-11-2026"],
                    ],
                },
            },
            {"type": "dataframe", "props": {"value": f}},
        ]
    }
    result = ranks.asr_scores(data, "asr-zh")
    assert result["as_of"] == "2026-11-30"
    assert [row["name"] for row in result["rows"]] == ["speaker2", "speaker4", "speaker1"]
    assert result["rows"][0]["score"] == 1.31
    assert result["rows"][0]["url"] == "https://huggingface.co/hf/model-2"
    with pytest.raises(ValueError):
        ranks.speech_scores(f, "Average WER ⬇️", "asr-en", ("2026-07-01", "v1.0.0"))


def test_helm_reads_accuracy_rather_than_latency():
    content = [
        {
            "title": n,
            "header": [{"value": "Model"}, {"value": "Mean win rate", "lower_is_better": False}],
            "rows": [[{"value": "A"}, {"value": a}], [{"value": "B"}, {"value": b}]],
        }
        for n, a, b in (("Efficiency", 0.9, 0.1), ("Accuracy", 0.82345, 0.85761))
    ]
    output = ranks.helm_scores(content, "v1.1.1", "2026-06-01")
    assert output["rows"] == [{"name": "B", "score": 85.76}, {"name": "A", "score": 82.34}]
    content[1]["header"][1]["value"] = "Cost"
    with pytest.raises(ValueError):
        ranks.helm_scores(content, "v1.1.1", "2026-06-01")


def test_arena_uses_the_visible_text_ranking_not_price_or_other_lists():
    rows = "".join(
        f'<li><span><b data-share-rank="true">{i}</b>'
        f'<a href="/leaderboard/chat/text/models/a-{i}">A {i}</a></span>'
        f'<span>{1500 - i:,}</span><span data-share-measure="cost">$0.10</span></li>'
        for i in range(1, 16)
    )
    page = (
        '<link rel="canonical" href="https://arena.ai/leaderboard/chat/text">'
        '<title>Text Arena</title><time datetime="2026-12-04T09:00:00Z"></time>'
        "2,000 votes 15 models Cost per task (P50)"
        f"<ol><li>not the scores</li></ol><ol>{rows}</ol>"
    )
    result = ranks.arena_scores(page)
    assert result["rows"][0]["score"] == 1499
    assert result["rows"][0]["p50_usd"] == 0.10
    assert ranks.arena_scores(page.replace("$0.10", "N/A", 1))["rows"][0]["p50_usd"] is None
    for old, new in (("task", "video"), ("P50", "P95"), ("$0.10", "¥0.10"), ("$0.10", "0.10")):
        with pytest.raises(ValueError):
            ranks.arena_scores(page.replace(old, new))
    cutoff = rows.rfind("<li>")
    short = page.replace(rows, rows[:cutoff])
    with pytest.raises(ValueError):
        ranks.arena_scores(short)
    assert len(ranks.arena_scores(short.replace("15 models", "14 models"))["rows"]) == 14
    with pytest.raises(ValueError):
        ranks.arena_scores(page.replace("Text Arena", "Vision Arena"))


@pytest.mark.parametrize(("key", "language"), [("tts-en", "🇬🇧 English"), ("tts-zh", "🇨🇳 Chinese")])
def test_tts_applies_the_language_filter_and_disables_cloning(monkeypatch, key, language):
    values = [
        "latest",
        None,
        35.3,
        10,
        ["🇬🇧 English"],
        ["dataset A", "dataset B"],
        False,
        [],
        "all",
    ]
    components = [
        {"type": "dropdown" if i == 0 else "input", "id": i, "props": {"value": v}}
        for i, v in enumerate(values)
    ]
    components[4]["props"]["choices"] = [[language, language]]
    components[0]["props"]["choices"] = [
        ["Latest results (v1.1.0)", "latest"],
        ["(v1.1.0 · data)", "01-12-2026"],
    ]
    config = {
        "components": components,
        "dependencies": [{"api_name": "_apply_deeplink", "inputs": list(range(9))}],
    }
    frame = {
        "headers": ["Rank", "Model", "Average ER ⬇️"],
        "data": [[1, '<a href="https://model.invalid/">A</a>', 1.2]],
    }

    def read(url, payload=None):
        if url == ranks.TTS + "/config":
            return json.dumps(config), None
        if url.endswith("/call/_apply_deeplink"):
            assert payload["data"][4:7] == [[language], values[5], False]
            return json.dumps({"event_id": "c" * 32}), None
        assert url.endswith("/call/_apply_deeplink/" + "c" * 32)
        return "event: generating\ndata: [null]\n\nevent: complete\ndata: " + json.dumps(
            [None] * 4 + [frame]
        ) + "\n", None

    monkeypatch.setattr(ranks, "read", read)
    assert ranks.fetch_tts(key)["rows"] == [{"name": "A", "score": 1.2}]
    components[6]["props"]["value"] = True
    with pytest.raises(ValueError):
        ranks.fetch_tts(key)


def test_official_references_require_approved_model_and_destination():
    name = "microsoft/azure-speech-09-2026"
    doc = ranks.DOCUMENTS[name]
    assert ranks.approved_reference("asr-zh", name, doc)
    for url in (
        doc + "&other=123",
        "https://huggingface.co/user/..",
        "https://huggingface.co.invalid/a/b",
    ):
        assert not ranks.approved_reference("asr-en", name, url)
    assert not ranks.approved_reference("asr-en", "different/model", doc)
    assert not ranks.approved_reference("helm", name, doc)
    assert not ranks.approved_reference("arena", name, "https://arena.ai/external")


def test_version_rollback_recovery_and_tasks_agree_with_snapshot(boards):
    tasks = yaml.safe_load(Path("blog/data/model_tasks.yaml").read_text())
    assert sorted(task["key"] for task in tasks) == sorted(boards)
    assert {task["key"] for task in tasks if task.get("lower")} == ranks.LOWER
    assert all(task["url"].startswith("https://") for task in tasks)
    assert len({t["group"] for t in tasks if t.get("feature")}) == 4
    for task in tasks:
        if task["key"] in ranks.ARENAS:
            assert task["url"] == ranks.arena_url(task["key"])
            assert not task["unit"]
        elif task["key"] in {"detection", "reward", "judge"}:
            assert task["unit"] == ""
        else:
            assert task["unit"] == "%"
    today = datetime.now(UTC).date() + timedelta(days=1)
    older = dict(boards["helm"], edition="v0.0.0", as_of=today.isoformat())

    def update(db, source):
        return ranks.refresh(db, today, [(k, (lambda key=k: source[key])) for k in ranks.SOURCES])

    stale = update(boards, dict(boards, helm=older))
    assert stale["helm"] == dict(boards["helm"], retained=True)
    assert update(stale, boards)["helm"] == dict(
        boards["helm"], checked=today.isoformat(), retained=False
    )


def test_organization_alone_does_not_raise_model_heat():
    import re

    names = yaml.safe_load(Path("blog/data/model_series.yaml").read_text())

    def series(text):
        return {
            model for model, pattern in names.items() if re.search(pattern, text.lower(), re.ASCII)
        }

    assert series("Anthropic and OpenAI report on Google, Meta and Mistral AI") == set()
    assert series("GPT-4o, GPT-5 and Claude Opus 4.6") == {"GPT", "Claude"}
    assert series("Qwen3-ASR vs Whisper") == {"Qwen", "Whisper"}


def test_arc_separates_standard_from_provider_adapter_and_baselines():
    def card(name, day, arc2, arc3):
        return (
            f'<table aria-label="{name} best result per benchmark">'
            "<tr><th>Date</th><th>ARC-AGI-2</th><th>ARC-AGI-3 · Standard</th>"
            "<th>ARC-AGI-3 · Provider adapter</th><th>Score</th></tr>"
            f"<tr><td>{day}</td><td>{arc2}</td><td>{arc3}</td><td>99%</td><td>92%</td></tr>"
            f'<a href="/results/test-model">Result</a></table>'
        )

    page = (
        "<title>ARC Prize - Leaderboard</title>"
        + card("Human Panel", "—", "100.0%", "95%")
        + card("A", "2026-12-09", "80.1%", "20.2%")
        + card("B", "2026-12-10", "79.1%", "35.1%")
        + card("C", "2026-12-11", "—", "18.1%")
    )
    v2 = ranks.arc_scores(page, "arc2")
    v3 = ranks.arc_scores(page, "arc3")
    assert [r["name"] for r in v2["rows"]] == ["A", "B"]
    assert v2["as_of"] == "2026-12-10"
    assert v3["as_of"] == "2026-12-11"
    assert v3["rows"][0] == {
        "name": "B",
        "score": 35.1,
        "url": "https://arcprize.org/results/test-model",
    }
    with pytest.raises(ValueError):
        ranks.arc_scores(page.replace(" · Standard", ""), "arc3")


def test_verified_swe_bench_compares_one_scaffold_and_keeps_status():
    base = {"name": "A (high)", "agent": "mini-SWE-agent", "resolved": 72.5, "date": "2026-05-07"}
    source = json.dumps(
        [
            {"name": "Test", "results": [dict(base, resolved=97)]},
            {
                "name": "Verified",
                "results": [
                    dict(base, checked=True),
                    dict(base, name="B", checked="false", resolved=69),
                    dict(base, name="C", agent="Other", resolved=92),
                    dict(base, warning="flags", resolved=81),
                ],
            },
        ]
    )
    page = (
        '<title>SWE-bench</title><script type="application/json" id="leaderboard-data">'
        + source
        + "</script>"
    )
    assert ranks.swe_scores(page)["rows"] == [
        {"name": "A (high)", "score": 72.5, "team_checked": True},
        {"name": "B", "score": 69, "team_checked": False},
    ]


def test_expanded_arena_matches_public_roster_and_distinguishes_same_name_runs():
    # Inputs represent the same public table in structured data and page state.
    from bs4 import BeautifulSoup

    def render(change=None):
        rows = [
            {
                "modelKey": f"run-{n}",
                "rank": n,
                "rating": 1300.5 - n,
                "modelDisplayName": "Test" if n >= 2 else "First",
            }
            for n in (1, 2, 3)
        ]
        roster = {
            "@type": "ItemList",
            "numberOfItems": 3,
            "url": ranks.arena_url("arena"),
            "itemListElement": [
                {
                    "name": r["modelDisplayName"],
                    "position": r["rank"],
                    "url": ranks.arena_url("arena") + "/models/" + r["modelKey"],
                }
                for r in rows
            ],
        }
        if change:
            rows[-1].update(change)
        payload = {
            "leaderboard": {
                "totalModels": len(rows),
                "entries": rows,
                "voteCutoffISOString": "2026-12-30T00:00:00Z",
            },
            "initialBattleCost": {
                "entries": [
                    {
                        "modelKey": "run-1",
                        "pricedSampleCount": 200,
                        "totalSampleCount": 240,
                        "medianUsd": 0.0121,
                    }
                ]
            },
        }
        js = json.dumps(payload, separators=(",", ":"))
        scripts = "".join(
            "<script>self.__next_f.push(" + json.dumps([1, part]) + ")</script>"
            for part in (js[:45], js[45:])
        )
        page = BeautifulSoup(
            '<script type="application/ld+json">' + json.dumps(roster) + "</script>" + scripts,
            "html.parser",
        )
        head = [
            {
                "name": "First",
                "url": ranks.arena_url("arena") + "/models/run-1",
                "score": 1300,
                "p50_usd": 0.01,
            }
        ]
        return ranks.expand_arena(page, "arena", head, "2026-12-30", 3)

    expanded = render()
    assert [row.get("record") for row in expanded] == [None, "run-2", "run-3"]
    assert [row["p50_usd"] for row in expanded] == [0.01, None, None]
    for edit in (
        {"modelKey": "../x"},
        {"isPublic": False},
        {"modelDisplayName": "New"},
        {"rank": 1},
    ):
        with pytest.raises(ValueError):
            render(edit)


def test_arena_cost_handles_unpriced_samples_and_display_precision():
    def rate(n, total, usd):
        return ranks.arena_cost(dict(pricedSampleCount=n, totalSampleCount=total, medianUsd=usd))

    assert rate(0, 340, 0) is None
    assert rate(4, 4, 0.02) is None
    assert rate(760, 4402, 0.067569375) is None
    assert rate(300, 400, 0.0021) == 0.01
    assert rate(300, 300, 0.075) == 0.07
    assert rate(120, 121, 0.125) == 0.13
    with pytest.raises(ValueError):
        rate(121, 120, 0.2)


def test_radar_schema_follows_exact_publishers_and_directions(boards):
    dims, arena = ranks.dims, ranks.arena_dimensions
    spec = yaml.safe_load(Path("blog/data/model_radar.yaml").read_text())
    assert set(spec) == set(boards) == set(dims.LENGTHS) | set(arena.AXES)
    for name, item in spec.items():
        groups = spec[item] if isinstance(item, str) else item
        axes = [axis for group in groups for axis in group["axes"]]
        if name in arena.AXES:
            assert len(axes) == len(arena.AXES[name])
        else:
            assert len(axes) == dims.LENGTHS[name]
        for labels in axes:
            assert 3 <= len(labels) <= 4
            assert all(isinstance(label, str) for label in labels[:3])
            assert 1 <= len(labels[0]) <= 6 and labels[1]
            if len(labels) == 4:
                assert labels[3] is True
        if name.startswith("asr-"):
            assert all(x[3] is True for x in axes)
        if name.startswith("tts-"):
            assert axes[0][3] is True and len(axes[1]) == 3
        if name == "superb":
            assert [x[0] for x in axes if x[-1] is True] == ["音素", "验证", "分离"]
    assert dict(zip(arena.LANGUAGES, (x[1] for x in spec["arena"][1]["axes"]), strict=True)) == {
        "chinese": "中文",
        "english": "英语",
        "japanese": "日语",
        "korean": "韩语",
        "german": "德语",
        "french": "法语",
        "spanish": "西班牙语",
        "russian": "俄语",
        "polish": "波兰语",
    }
    industry = dict(zip(arena.INDUSTRIES, (x[0] for x in spec["arena"][2]["axes"]), strict=True))
    assert industry["industry_entertainment_and_sports_and_media"] == "文娱"
    assert industry["industry_life_and_physical_and_social_science"] == "科学"
    assert [a[1] for panel in spec["helm"] for a in panel["axes"]] == list(dims.HELM)


def test_arena_dimensions_match_the_exact_roster_and_voting_date():
    arena = ranks.arena_dimensions
    board = public_arena("video", stamp="2026-12-21")
    rev = "c" * 40
    today = datetime.fromisoformat("2026-12-31").date()
    rows = [(r["name"], r["score"], "2026-12-22", "org", "MIT") for r in board["rows"]]
    charts = {key: {"overall": rows[:]} for key in arena.VIDEO}
    charts["image_to_video"]["overall"][1] = (*rows[1][:3], "different", "MIT")
    charts["video_edit"]["overall"].append(rows[2])
    charts["video_edit"]["overall"][3] = (*rows[3][:2], "2026-12-20", "org", "MIT")
    published = arena.dated_board("video", board, rev, charts, today)
    assert "arena_export" not in board
    assert published["as_of"] == "2026-12-21"
    assert published["arena_export"]["as_of"] == "2026-12-22"
    assert published["checked"] == board["checked"]
    data = arena.attach("video", published, rev, charts)
    assert data["rows"] == [
        ["org", "MIT", 1300, 1300, 1300],
        ["org", "MIT", 1299, None, 1299],
        ["org", "MIT", 1298, 1298, None],
        ["org", "MIT", 1297, 1297, None],
    ]
    published["breakdown"] = data
    ranks.validate_board("video", published, today)
    damaged = deepcopy(published)
    damaged["rows"][0]["score"] += 2
    with pytest.raises(ValueError):
        ranks.validate_board("video", damaged, today)
    for bad in (damaged, dict(board, as_of="2026-12-20")):
        with pytest.raises(ValueError):
            arena.dated_board("video", bad, rev, charts, today)
    with pytest.raises(ValueError):
        arena.dated_board("video", board, rev, charts, today - timedelta(days=10))


def test_refresh_reuses_unchanged_dimensions_after_web_costs_are_rechecked(boards, monkeypatch):
    arena = ranks.arena_dimensions
    today = datetime.now(UTC).date()
    last = deepcopy(boards)
    key = "video"
    if "cost_unit" not in last[key] or "breakdown" not in last[key]:
        pytest.skip("No matched video profile and cost data in this snapshot")
    last[key]["arena_export"] = ranks.arena_export.publication(
        key, last[key]["breakdown"]["revision"], last[key]["breakdown"]["as_of"], today.isoformat()
    )
    data = deepcopy(last)
    del data[key]["arena_export"], data[key]["breakdown"]
    data[key]["rows"][0]["p50_usd"] = 0.21
    monkeypatch.setattr(
        arena.source, "revision", lambda deadline: (_ for _ in ()).throw(TimeoutError())
    )
    arena.refresh(data, last, today)
    assert data[key]["arena_export"] == last[key]["arena_export"]
    assert data[key]["breakdown"] == last[key]["breakdown"]
    assert data[key]["rows"][0]["p50_usd"] == 0.21
    data[key]["rows"][0]["name"] += " (new)"
    data[key].pop("arena_export")
    arena.refresh(data, last, today)
    assert "breakdown" not in data[key] and "arena_export" not in data[key]


def test_mmmu_protocols_share_only_exact_records():
    info = dict(name="Specific V2", date="2026-03-31", type="proprietary")
    row = dict(info=info, pro=dict(overall="79", original="78", vision="80"))
    data = {
        "leaderboardData": [
            dict(row, validation=dict(overall="82", source="author"), test=dict(overall="83")),
            dict(row, info=dict(info, name="Specific V1"), test=dict(overall=0, source="author")),
        ]
    }
    out = ranks.mmmu_scores(data)
    assert [r["facets"] for r in out["rows"]] == [[80, 78, 82, None], [80, 78, None, 0]]
    assert [r["score"] for r in out["rows"]] == [79, 79]


def test_vbench_binds_the_requested_tab_and_column_names():
    dims = ranks.dims
    headings = [
        "Model (alphabetical order)",
        "Date",
        "Evaluated by",
        *reversed(dims.VIDEO["vbench"]),
    ]
    assert len(headings) == 11
    good = [
        "[Original](https://example.org)",
        "2026-03-07",
        "VBench Team",
        *[f"{v}%" for v in range(10, 18)],
    ]
    other = ["User", "2026-03-09", "Community", *["99%"] * 8]
    frame = {"headers": headings, "data": [other, good]}
    config = {
        "components": [
            {"id": 1, "type": "tabitem", "props": {"label": "VBench-Long"}},
            {"id": 2, "type": "dataframe", "props": {"value": {}}},
            {"id": 3, "type": "tabitem", "props": {"label": "VBench 1.0"}},
            {"id": 4, "type": "dataframe", "props": {"value": frame}},
        ],
        "layout": {
            "id": 0,
            "children": [
                {"id": 1, "children": [{"id": 2}]},
                {"id": 3, "children": [{"id": 4}]},
            ],
        },
    }
    assert dims.video("vbench", config) == (
        "2026-03-07",
        [{"name": "Original", "score": 17, "facets": [16, 15, 14, 13, 12, 11, 10]}],
    )
    good[-1] = "17 USD"
    with pytest.raises(ValueError):
        dims.video("vbench", config)
    good[-1] = "17%"
    headings[4] = headings[3]
    with pytest.raises(ValueError):
        dims.video("vbench", config)


def test_reject_unverified_papers_and_inconsistent_dimensions(boards, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("a changed document must not reach the PDF parser")

    monkeypatch.setattr(ranks.dims.subprocess, "run", forbidden)
    for key in ("facts", "superb"):
        with pytest.raises(ValueError):
            getattr(ranks.dims, key)(b"Changed report")
    board = boards["gemma4"]
    today = datetime.now(UTC).date()
    for values in ([1], [None] * 8, [False] * 8, [101] * 8, [float("nan")] * 8):
        altered = deepcopy(board)
        altered["rows"][0]["facets"] = values
        with pytest.raises(ValueError):
            ranks.validate_board("gemma4", altered, today)


def test_card_updates_do_not_create_an_extra_benchmark_observation():
    before = {"rows": [{"name": "One", "score": 91, "facets": [80, 82, 92]}]}
    after = deepcopy(before)
    after["rows"][0].update(weights=["mit", "auto", "b" * 40], card_day="2026-12-30")
    assert ranks.measurements(before) == ranks.measurements(after)
    after["rows"][0]["facets"][1] = 90
    assert ranks.measurements(before) != ranks.measurements(after)
