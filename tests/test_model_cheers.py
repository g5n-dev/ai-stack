"""The existing monitoring job owns the registry. Visitors only react on GitHub."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest

from scripts import model_cheers as m
from scripts import ops_alert

FIXTURE = {"issue": 684, "comments": {"Kimi": 71, "GPT": 72, "GLM": 73, "Seed": 74}}


def row(key: int, owner: int = m.AUTHOR_ID, body: str = "not for publication", n: object = 0):
    return {
        "id": key,
        "issue_url": m.API + m.ISSUE,
        "user": {"id": owner},
        "body": body,
        "reactions": {"heart": n, "total_count": 999},
    }


def test_public_registry_and_fresh_candidates_are_consistent():
    registry = json.loads(m.REGISTRY.read_bytes())
    assert registry["issue"] == 684
    ids = list(registry["comments"].values())
    assert len(set(ids)) == len(ids) >= 40
    assert all(type(i) is int and 0 < i < 2**53 for i in ids)
    assert registry["comments"]["GPT"] == 8228834695
    result = subprocess.run(
        ["node", str(m.ROOT / "scripts/find_cheer_series.mjs")], check=True, capture_output=True
    )
    candidates = json.loads(result.stdout)
    assert len(candidates) == len(set(candidates))
    assert set(registry["comments"]) <= set(candidates)
    assert all(
        m.SAFE_NAME.fullmatch(name) for name in m.missing(registry, {"extra": {}}, candidates)
    )


def test_only_trusted_receipts_contribute_and_replies_never_escape():
    template = m.comment("Polaris")
    rows = [
        row(71, n=0),
        row(72, n=14),
        row(72, n=80),
        row(73, owner=5432, n=1),
        row(74, n=True),
        row(75, m.ACTIONS_ID, template, 2),
        row(76, m.AUTHOR_ID, m.comment("Super"), 999),
        row(77, m.ACTIONS_ID, m.comment("polaris"), 1000),
        row(78, m.ACTIONS_ID, m.comment("Gem") + " xx", 999),
        row(79, m.ACTIONS_ID, m.comment("Kimi"), 999),
        row(80, 555, m.comment("Alpha"), 999),
        {**row(81, m.ACTIONS_ID, m.comment("Beta")), "issue_url": m.API + m.ISSUE + "0"},
        row(82, m.ACTIONS_ID, m.comment("迭代"), -1),
        row(83, m.ACTIONS_ID, [], 1),
        row(2**53, m.ACTIONS_ID, m.comment("Huge"), 2),
        {"issue_url": m.API + m.ISSUE, "id": 1, "user": "invalid"},
        None,
    ]
    result = m.collect(FIXTURE, lambda path: rows)
    assert result == {"extra": {"Polaris": 75, "迭代": 82}, "counts": {"71": 0, "72": 14, "75": 2}}
    assert m.missing(
        FIXTURE, result, ["gpt", "Polaris", "Aries", "aries", "bad [x]", "迭代", "狮子"]
    ) == ["Aries", "狮子"]


def test_pagination_and_incomplete_threads_fail_closed():
    pages = []

    def get(path):
        pages.append(path)
        return [None] * 100 if len(pages) == 1 else [row(72, n=9)]

    assert m.collect(FIXTURE, get)["counts"] == {"72": 9}
    assert pages[-1].endswith("direction=asc&page=2")
    with pytest.raises(ValueError, match="before extending"):
        m.collect(FIXTURE, lambda path: [None] * 100)
    with pytest.raises(ValueError, match="Unexpected GitHub response"):
        m.collect(FIXTURE, lambda path: {"message": "rate limited"})
    with pytest.raises(ValueError, match="issue"):
        m.collect({"issue": 123}, get)


@pytest.mark.parametrize("label", ["ab", "Team\nX", "@user", "a/b", "[bad](url)", "A" * 25])
def test_untrusted_labels_cannot_become_comments(label):
    with pytest.raises(ValueError, match="Unsafe series"):
        m.comment(label)


def test_snapshot_keeps_last_verified_total_on_outage(tmp_path: Path, monkeypatch):
    path = tmp_path / "counts.json"
    monkeypatch.setattr(m, "collect", lambda _: {"counts": {"71": 0}, "extra": {}})
    m.snapshot_file(FIXTURE, path)
    before = json.loads(path.read_bytes())
    assert before["counts"] == {"71": 0} and set(before) == {"counts", "as_of", "extra"}

    def outage(_):
        raise TimeoutError("no response")

    monkeypatch.setattr(m, "collect", outage)
    m.snapshot_file(FIXTURE, path)
    monkeypatch.setattr(m, "collect", lambda _: {"counts": {}, "extra": {}})
    m.snapshot_file(FIXTURE, path)
    assert json.loads(path.read_bytes()) == before


def test_monitor_provisions_at_most_three_without_writing_again(monkeypatch):
    receipts = []
    env = {
        "GITHUB_REPOSITORY": m.REPO,
        "GITHUB_ACTIONS": "true",
        "GITHUB_WORKFLOW_REF": f"{m.REPO}/.github/workflows/monitoring.yml@refs/heads/main",
        "GITHUB_REF": "refs/heads/main",
        "GITHUB_EVENT_NAME": "schedule",
    }

    class FakeApi:
        def request(self, verb, path, payload=None):
            if verb == "GET":
                assert path.startswith(m.ISSUE + "/comments?")
                return receipts
            assert verb == "POST" and path == m.ISSUE + "/comments"
            assert set(payload) == {"body"}
            receipts.append(row(91 + len(receipts), m.ACTIONS_ID, payload["body"]))
            return receipts[-1]

    def discover(command, **kwargs):
        assert command[0] == "node" and kwargs["env"] == {"PATH": os.environ["PATH"]}
        return subprocess.CompletedProcess(
            command, 0, stdout=b'["Kimi","Alpha","Alpha","Beta","Gamma","Delta","@person"]'
        )

    monkeypatch.setattr(ops_alert, "GhCliApi", FakeApi)
    monkeypatch.setattr(m.subprocess, "run", discover)
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    for key in env:
        monkeypatch.setenv(key, "pull_request")
        with pytest.raises(ValueError, match="monitor"):
            m.synchronize(FIXTURE)
        monkeypatch.setenv(key, env[key])
    assert not receipts
    for count in [3, 4, 4]:
        m.synchronize(FIXTURE)
        assert len(receipts) == count
    assert [m.bot_name(r) for r in receipts] == ["Alpha", "Beta", "Gamma", "Delta"]
