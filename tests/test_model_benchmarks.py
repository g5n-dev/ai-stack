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


def test_snapshot_and_validation_are_offline(monkeypatch, boards):
    monkeypatch.setattr(
        ranks, "read", lambda *args, **kw: pytest.fail("offline test made HTTP request")
    )
    ranks.verify(boards, datetime.now(UTC).date())
    assert len(boards) == 19
    for key, board in boards.items():
        assert 3 <= len(board["rows"]) <= 3000
        if key in ranks.ARENAS:
            assert board["cost_unit"] == ranks.cost_unit(key)
            assert all("p50_usd" in row for row in board["rows"])
    assert {k for k in boards if k.startswith(("asr-", "tts-"))} == ranks.LOWER


def test_snapshot_advances_without_nesting_or_trusting_a_remote_previous(boards):
    today = datetime.now(UTC).date() + timedelta(days=1)
    first = deepcopy(boards["arena"])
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
    board = boards["arena"]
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
    board = boards["arena"]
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
        dict(name="B", score=84.3, author=False),
        dict(name="A w/o tools", score=80.1, author=True),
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
