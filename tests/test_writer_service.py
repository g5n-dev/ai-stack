"""Cheap lifecycle and integrity tests. No network or actual model weights."""

import hashlib
import json
import subprocess
import tarfile
import tempfile
import time
from pathlib import Path

import pytest
import yaml

from processor import writer_service as service
from processor.writing import BASE, FIELDS, REVISION, VERSION

ROOT = Path(__file__).resolve().parents[1]


def test_only_local_benchmarks_can_change_base_quantization(monkeypatch, tmp_path):
    assert service.WriterServer(None, budget=1).weights is service.WEIGHTS
    for name, variant in service.QUANTIZATIONS.items():
        assert name in variant.name and variant.url.endswith(variant.name)
        assert len(variant.sha256) == 64
    options = dict(budget=30, trial_quantization="Q4_K_M")
    with pytest.raises(service.WriterError, match="local"):
        service.WriterServer(None, **options)
    monkeypatch.setenv("CI", "true")
    with pytest.raises(service.WriterError, match="outside CI"):
        service.WriterServer(None, local=tmp_path, **options)
    monkeypatch.delenv("CI")
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    probe = service.WriterServer(None, local=tmp_path, **options)
    assert probe.weights == service.QUANTIZATIONS["Q4_K_M"]
    assert probe.starts == 0 and probe.process is None


@pytest.mark.parametrize("variable", ["CI", "GITHUB_ACTIONS"])
def test_only_offline_review_can_extend_an_individual_request(monkeypatch, tmp_path, variable):
    assert service.WriterServer(None, budget=240).request_timeout == 90
    with pytest.raises(service.WriterError, match="local"):
        service.WriterServer(None, budget=3600, request_timeout=300)
    monkeypatch.setenv(variable, "true")
    with pytest.raises(service.WriterError, match="outside CI"):
        service.WriterServer(None, budget=3600, request_timeout=300, local=tmp_path)
    for key in ("CI", "GITHUB_ACTIONS"):
        monkeypatch.delenv(key, raising=False)
    for value in (0, 601):
        with pytest.raises(service.WriterError, match="1-600"):
            service.WriterServer(None, budget=3600, request_timeout=value, local=tmp_path)
    server = service.WriterServer(None, budget=150, request_timeout=300, local=tmp_path)
    assert server.budget == 150 and server.request_timeout == 300


@pytest.mark.parametrize("task", ["guide", "feature", "diagram"])
def test_decoder_requires_the_same_fields_as_the_article_parser(task):
    grammar = service._grammar(task)
    root = grammar.splitlines()[0]
    assert root.startswith("root ::= ") and root.endswith(r' "\n"?')
    clauses = root.removeprefix("root ::= ").removesuffix(r' "\n"?').split(r' "\n" ')
    for label, clause in zip(FIELDS[task].values(), clauses, strict=True):
        assert clause.startswith(f'"{label}：" ')
    if task == "diagram":
        assert root.count(" point") == 3 and '" / "' in grammar
    elif task == "guide":
        assert root.count(' "？"') == 1 and root.count(' "。"') == 2
        assert "word{32,89}" in root and "0-9%" in grammar
    else:
        assert '"？"' in root and 'sentence ::= text "。"' in grammar
        assert 'sentence sentence' in root


def test_models_are_not_trained_or_shared_between_ci_runs():
    ci, deploy = [
        (ROOT / ".github/workflows" / name).read_text() for name in ("ci.yml", "deploy.yml")
    ]
    for workflow in (ci, deploy):
        assert "scripts/train_writer" not in workflow and "requirements-writer" not in workflow
        assert "scripts/export_writer" not in workflow and "actions/cache" not in workflow
        assert not any(key in workflow for key in ("--local ../", "huggingface-cli", "HF_TOKEN"))
    assert ci.count("scripts/check_writer.py") == 1 and "tests/test_writer*.py" in ci
    refresh = yaml.safe_load(deploy)["jobs"]["refresh"]["steps"]
    (generate,) = [s for s in refresh if "AI_STACK_WRITER" in s.get("env", {})]
    assert "scripts/generate_content.py" in generate["run"]
    assert "AI_STACK_REFRESH_DATA == 'true'" in generate["if"]
    assert (
        generate["env"]["AI_STACK_WRITER"]
        == "${{ vars.AI_STACK_WRITER == 'off' && 'off' || 'on' }}"
    )


@pytest.mark.parametrize("where", ["payload", "manifest", "weights", "path", "runtime"])
def test_release_rejects_modified_weights_and_runtime(tmp_path, where):
    path = tmp_path / service.ADAPTER
    payload = b"test" * 800_000
    path.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest()
    data = {
        "base": BASE,
        "revision": REVISION,
        "recipe": VERSION,
        "parameters": 1_597_440,
        "adapter": {"file": path.name, "bytes": len(payload), "sha256": digest},
        "weights_sha256": service.WEIGHTS.sha256,
        "runtime_sha256": service.RUNTIME.sha256,
    }
    meta = tmp_path / "manifest.json"
    meta.write_text(json.dumps(data))
    assert service.load_release(tmp_path) == (path, digest)
    if where == "payload":
        path.write_bytes(payload[::-1])
    elif where == "manifest":
        data["revision"] = "other"
    elif where == "path":
        data["adapter"]["file"] = "../other.gguf"
    else:
        data[where + "_sha256"] = "0" * 64
    meta.write_text(json.dumps(data))
    with pytest.raises(service.WriterError):
        service.load_release(tmp_path)


def test_offline_assets_are_verified_and_untrusted_symlinks_not_extracted(tmp_path):
    data = b"verified"
    asset = service.Asset("test.gguf", "unused", len(data), hashlib.sha256(data).hexdigest())
    path = tmp_path / asset.name
    path.write_bytes(data)
    assert service._asset(asset, tmp_path, time.monotonic() + 1, tmp_path) == path
    path.write_bytes(data[::-1])
    with pytest.raises(service.WriterError):
        service._asset(asset, tmp_path, time.monotonic() + 1, tmp_path)
    tar = tmp_path / "bad.tar.gz"
    with tarfile.open(tar, "w:gz") as archive:
        link = tarfile.TarInfo("llama-b13759/libllama.so")
        link.type = tarfile.SYMTYPE
        link.linkname = "../../test.gguf"
        archive.addfile(link)
    with pytest.raises(service.WriterError):
        service._unpack(tar, tmp_path)
    assert not (tmp_path / "llama-b13759/libllama.so").is_symlink()


def test_deadline_missing_assets_and_closed_context_do_not_restart(tmp_path):
    with pytest.raises(TimeoutError):
        service._remaining(time.monotonic() - 0.1)
    with service.WriterServer(None, local=tmp_path, budget=5) as server:
        with pytest.raises(service.WriterError):
            server([], "guide", 0)
        assert server.closed and not server.sock.parent.exists()
        with pytest.raises(service.WriterError, match="stopped"):
            server([], "guide", 0)
        assert server.starts == 0


@pytest.mark.parametrize("failure", ["", "timeout", "oversized", "error", "truncated", "invalid"])
def test_no_credentials_or_cache_and_cleanup_even_if_termination_times_out(
    tmp_path, monkeypatch, failure
):
    monkeypatch.setenv("ANTHROPIC_AUTH_TOKEN", "do not forward this")
    monkeypatch.setattr(service, "_asset", lambda a, *args: tmp_path / a.name)
    monkeypatch.setattr(service, "_unpack", lambda *args: tmp_path / "llama-server")
    monkeypatch.setattr(service.platform, "system", lambda: "Linux")
    monkeypatch.setattr(service.platform, "machine", lambda: "x86_64")
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path.parent))
    calls = []
    events = []

    class Child:
        def __init__(self, args, **kwargs):
            env = kwargs["env"]
            assert not set(env) - {"HOME", "PATH", "TMPDIR", "LD_LIBRARY_PATH", "LC_ALL"}
            assert "--offline" in args and "--no-webui" in args and "--lora" in args
            assert args[args.index("--host") + 1].endswith("writer.sock")
            assert Path(env["HOME"]).stat().st_mode & 0o077 == 0
            assert not kwargs.get("shell")
            events.append("spawn")

        def poll(self):
            return None

        def terminate(self):
            events.append("terminate")

        def wait(self, timeout):
            if events[-1] != "kill":
                raise subprocess.TimeoutExpired("fake", timeout)
            events.append("reaped")

        def kill(self):
            events.append("kill")

    def send(self, path, body, timeout):
        if path == "/health":
            return 200, b"{}"
        calls.append(path)
        assert not body["stream"] and not body["cache_prompt"]
        assert body["chat_template_kwargs"] == {"enable_thinking": False}
        assert "问题：" in body["grammar"] and body["temperature"] == 0
        if failure == "timeout":
            raise TimeoutError()
        if failure == "oversized":
            raise service.WriterError("oversized generation response")
        if failure == "error":
            return 500, b"refused"
        if failure == "invalid":
            return 200, b"[]"
        return 200, json.dumps(
            {
                "choices": [
                    {
                        "message": {"content": "answer"},
                        "finish_reason": "length" if failure else "stop",
                    }
                ],
                "usage": {"completion_tokens": 2},
            }
        ).encode()

    monkeypatch.setattr(service.subprocess, "Popen", Child)
    monkeypatch.setattr(service.WriterServer, "_send", send)
    with service.WriterServer(tmp_path / "adapter", budget=60) as server:
        if failure and failure != "truncated":
            with pytest.raises((service.WriterError, TimeoutError)):
                server([], "guide", 0)
            assert server.closed
        else:
            for i in range(2):
                assert server([], "guide", i) == ("" if failure else "answer")
            assert server.output_tokens == 4
    assert events == ["spawn", "terminate", "kill", "reaped"]
    assert server.starts == 1 and server.requests == len(calls)
    assert not server.sock.parent.exists()
