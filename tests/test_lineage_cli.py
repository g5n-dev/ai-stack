from __future__ import annotations

import json
import subprocess
from pathlib import Path

from scripts import build_lineage, verify_lineage


def _fixture_post() -> str:
    excerpt = " ".join(f"signal{index}" for index in range(100))
    return f"""---
title: CLI lineage
date: 2026-07-01T08:00:00Z
draft: false
source: fixture
external_url: https://example.com/cli-lineage
source_capture_mode: full_text
source_completeness: complete
source_is_truncated: false
source_published_at: 2026-07-01T08:00:00Z
timestamp_confidence: publisher
---

## 来源摘要/节选

> {excerpt}
"""


def test_git_first_seen_ignores_shallow_boundary_commits(
    tmp_path: Path, monkeypatch: object
) -> None:
    content = tmp_path / "blog" / "content"
    (content / "posts").mkdir(parents=True)
    calls: list[list[str]] = []

    def fake_run(command: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        return subprocess.CompletedProcess(command, 0, stdout="true\n", stderr="")

    monkeypatch.setattr(build_lineage, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(build_lineage.subprocess, "run", fake_run)

    assert build_lineage._git_first_seen(content) == {}
    assert calls == [["git", "rev-parse", "--is-shallow-repository"]]


def test_git_first_seen_uses_addition_history_in_complete_repository(
    tmp_path: Path, monkeypatch: object
) -> None:
    content = tmp_path / "blog" / "content"
    post = content / "posts" / "fixture.md"
    post.parent.mkdir(parents=True)
    calls: list[list[str]] = []

    def fake_run(command: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        if command[-1] == "--is-shallow-repository":
            return subprocess.CompletedProcess(command, 0, stdout="false\n", stderr="")
        return subprocess.CompletedProcess(
            command,
            0,
            stdout=(
                "__LINEAGE_COMMIT__2026-07-01T08:00:00+00:00\n"
                "blog/content/posts/fixture.md\n"
            ),
            stderr="",
        )

    monkeypatch.setattr(build_lineage, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(build_lineage.subprocess, "run", fake_run)

    assert build_lineage._git_first_seen(content) == {
        post.resolve(): "2026-07-01T08:00:00+00:00"
    }
    assert len(calls) == 2


def test_build_and_verify_cli_return_machine_readable_success(
    tmp_path: Path, capsys: object
) -> None:
    del capsys
    content = tmp_path / "content"
    posts = content / "posts"
    posts.mkdir(parents=True)
    post = posts / "cli.md"
    post.write_text(_fixture_post(), encoding="utf-8")
    internal = tmp_path / "data" / "lineage"
    public = tmp_path / "static" / "lineage"

    exit_code = build_lineage.main(
        [
            "--content-root",
            str(content),
            "--internal-output",
            str(internal),
            "--public-output",
            str(public),
            "--as-of",
            "2026-07-20T00:00:00Z",
            "--apply-post-metadata",
        ]
    )
    assert exit_code == 0
    assert "observation_id: obs_" in post.read_text(encoding="utf-8")

    verify_code = verify_lineage.main(
        [
            "--public-root",
            str(public),
            "--internal-root",
            str(internal),
            "--verify-hashes",
        ]
    )
    assert verify_code == 0


def test_build_cli_is_generate_only_without_explicit_apply(tmp_path: Path) -> None:
    content = tmp_path / "content"
    posts = content / "posts"
    posts.mkdir(parents=True)
    post = posts / "cli.md"
    original = _fixture_post()
    post.write_text(original, encoding="utf-8")

    assert (
        build_lineage.main(
            [
                "--content-root",
                str(content),
                "--internal-output",
                str(tmp_path / "internal"),
                "--public-output",
                str(tmp_path / "public"),
                "--as-of",
                "2026-07-20T00:00:00Z",
            ]
        )
        == 0
    )
    assert post.read_text(encoding="utf-8") == original


def test_verify_cli_fails_nonzero_after_tamper(tmp_path: Path) -> None:
    content = tmp_path / "content"
    posts = content / "posts"
    posts.mkdir(parents=True)
    (posts / "cli.md").write_text(_fixture_post(), encoding="utf-8")
    internal = tmp_path / "internal"
    public = tmp_path / "public"
    assert (
        build_lineage.main(
            [
                "--content-root",
                str(content),
                "--internal-output",
                str(internal),
                "--public-output",
                str(public),
                "--as-of",
                "2026-07-20T00:00:00Z",
            ]
        )
        == 0
    )
    index = json.loads((public / "index.json").read_text(encoding="utf-8"))
    (public / index["route_buckets"][0]["path"]).write_text("{}", encoding="utf-8")

    assert (
        verify_lineage.main(
            [
                "--public-root",
                str(public),
                "--internal-root",
                str(internal),
                "--verify-hashes",
            ]
        )
        == 2
    )


def test_verify_cli_rejects_persisted_exact_shingle_hashes(tmp_path: Path) -> None:
    content = tmp_path / "content"
    posts = content / "posts"
    posts.mkdir(parents=True)
    (posts / "cli.md").write_text(_fixture_post(), encoding="utf-8")
    internal = tmp_path / "internal"
    public = tmp_path / "public"
    assert (
        build_lineage.main(
            [
                "--content-root",
                str(content),
                "--internal-output",
                str(internal),
                "--public-output",
                str(public),
                "--as-of",
                "2026-07-20T00:00:00Z",
            ]
        )
        == 0
    )
    index_path = internal / "index.json"
    index = json.loads(index_path.read_text(encoding="utf-8"))
    reference = next(
        item
        for item in index["registry_buckets"]
        if json.loads((internal / item["path"]).read_text(encoding="utf-8"))["observations"]
    )
    shard_path = internal / reference["path"]
    shard = json.loads(shard_path.read_text(encoding="utf-8"))
    shard["observations"][0]["fingerprint"]["shingle_hashes"] = ["0123456789abcdef"]
    payload = (
        json.dumps(shard, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    )
    shard_path.write_text(payload, encoding="utf-8")
    reference["bytes"] = len(payload.encode("utf-8"))
    index_path.write_text(
        json.dumps(index, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )

    assert (
        verify_lineage.main(
            [
                "--public-root",
                str(public),
                "--internal-root",
                str(internal),
            ]
        )
        == 2
    )


def test_published_baseline_uses_commit_even_when_new_file_is_staged(
    tmp_path: Path, monkeypatch: object
) -> None:
    content = tmp_path / "blog" / "content"
    posts = content / "posts"
    posts.mkdir(parents=True)
    (posts / "已发布.md").write_text(_fixture_post())

    def git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    git("init", "--quiet")
    git("add", "blog/content")
    git("-c", "user.email=ci@example.com", "-c", "user.name=CI", "commit", "-m", "fixture")
    (posts / "新文章.md").write_text(_fixture_post().replace("cli-lineage", "second"))
    git("add", "blog/content")
    monkeypatch.setattr(build_lineage, "PROJECT_ROOT", tmp_path)
    assert build_lineage.published_posts(content) == frozenset({"posts/已发布.md"})
    old = (posts / "已发布.md").read_bytes()
    assert (
        build_lineage.main(
            [
                "--content-root",
                str(content),
                "--internal-output",
                str(tmp_path / "registry"),
                "--public-output",
                str(tmp_path / "public"),
                "--apply-post-metadata",
                "--new-posts-only",
            ]
        )
        == 0
    )
    assert (posts / "已发布.md").read_bytes() == old
    assert "observation_id:" in (posts / "新文章.md").read_text()
