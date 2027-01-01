import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from scripts import model_catalog as catalog


def test_directory_is_verified_offline_and_lists_publisher_and_channel_separately():
    data = json.loads(catalog.FILE.read_bytes())
    catalog.verify(data, datetime.now(UTC).date())
    assert json.loads(catalog.serialize(data)) == data
    assert {"deepseek-ai", "Qwen", catalog.CHANNEL} <= set(data)
    assert all(name.startswith("Qwen/") for name in data["Qwen"]["items"])
    assert all(name.startswith("deepseek-ai/") for name in data["deepseek-ai"]["items"])
    deploy = Path(".github/workflows/deploy.yml").read_text()
    assert "python3 -m scripts.model_catalog --refresh" in deploy
    assert deploy.count("--allowed-path 'blog/static/data/model-catalog.json'") == 1
    assert f"cp /tmp/persist-input/{catalog.FILE} {catalog.FILE}" in deploy
    assert (
        'cp blog/static/data/model-catalog.json "$root/blog/static/data/model-catalog.json"'
        in deploy
    )
    assert (
        "python3 -m scripts.model_catalog --check"
        in Path("scripts/rebuild_release_data.sh").read_text()
    )


def test_router_cost_unit_dynamic_and_free(monkeypatch):
    prices = {
        "prompt": "0.00000012",
        "completion": "0.0000009",
        "overrides": [{"min_prompt_tokens": 128000}],
    }
    row = {"id": "provider/test-model:trial", "context_length": 32768, "pricing": prices}
    monkeypatch.setattr(catalog, "read", lambda url: (json.dumps({"data": [row]}), None))
    assert catalog.router() == [
        {
            "id": "provider/test-model:trial",
            "context": 32768,
            "input": 0.12,
            "output": 0.9,
            "tiered": True,
        }
    ]
    assert catalog.per_million("-1") is None
    assert catalog.per_million("0") == 0
    for value in ("nan", "$$", "-2", None, True):
        with pytest.raises(ValueError):
            catalog.per_million(value)


def test_pagination_stays_with_fixed_publisher_and_origin(monkeypatch):
    urls = []

    def reader(url, *, pagination):
        assert pagination
        urls.append(url)
        if len(urls) == 1:
            return '[{"id":"Qwen/Qwen3.5-0.8B"}]', catalog.HUB + "?author=Qwen&cursor=ABC%2B%3D"
        return '[{"id":"Qwen/Qwen3.5-4B"}]', None

    monkeypatch.setattr(catalog, "read", reader)
    assert catalog.publisher("Qwen") == ["Qwen/Qwen3.5-0.8B", "Qwen/Qwen3.5-4B"]
    assert urls[1] == urls[0] + "&cursor=ABC%2B%3D"
    for link in (
        "https://other.example/api/models?author=Qwen&cursor=x",
        catalog.HUB + "?author=other&cursor=x",
    ):
        monkeypatch.setattr(
            catalog, "read", lambda *a, link=link, **kw: ('[{"id":"Qwen/example"}]', link)
        )
        with pytest.raises(ValueError):
            catalog.publisher("Qwen")


@pytest.mark.parametrize(
    "bad", ["Qwen/..", "Qwen/fake?outside", "other/model", "Qwen/2#3", "Qwen/<test>"]
)
def test_only_publisher_model_ids_can_become_links(bad):
    today = datetime.now(UTC).date()
    with pytest.raises(ValueError):
        catalog.validate(
            "Qwen", dict(items=[bad], checked=today.isoformat(), retained=False), today
        )


def test_card_annotations_are_revision_pinned_and_do_not_infer_missing_totals():
    today = datetime.now(UTC).date()
    sizes = json.loads(catalog.SPECS.read_bytes())
    catalog.verify_specs(sizes, today)
    model = "deepseek-ai/DeepSeek-V4.1-Flash"
    assert sizes[model]["backbone"] == "552B"
    assert "size" not in sizes[model]
    assert (sizes[model]["prefill"], sizes[model]["decode"]) == ("8B", "16B")
    module = "ByteDance-Seed/AHN-DN-for-Qwen-2.5-Instruct-14B"
    assert sizes[module]["component"] == "51.1M"
    for field in ("size", "active"):
        with pytest.raises(ValueError):
            catalog.verify_specs({module: sizes[module] | {field: "14B"}}, today)
    for edit in (
        {"size": "552B"},
        {"decode": "16K"},
        {"component": "1M"},
        {"visual_generation": True},
        {"ngram": "51B", "mtp": "4B"},
        {"revision": "main"},
        {"source": "Qwen/Test"},
        {"source": "deepseek-ai/.."},
    ):
        with pytest.raises(ValueError):
            catalog.verify_specs({model: sizes[model] | edit}, today)


def test_failed_or_truncated_organization_preserves_only_that_snapshot(monkeypatch):
    data = json.loads(catalog.FILE.read_bytes())
    today = datetime.now(UTC).date()

    def publisher(name):
        if name == "Qwen":
            return data[name]["items"][:1]
        return data[name]["items"]

    monkeypatch.setattr(catalog, "publisher", publisher)
    monkeypatch.setattr(catalog, "router", lambda: data[catalog.CHANNEL]["items"])
    result = catalog.refresh(data, today)
    assert result["Qwen"] == dict(data["Qwen"], retained=True)
    assert {org for org, v in result.items() if v["retained"]} == {"Qwen"}


def application(model="sample-lab/speech-2B"):
    return {
        "number": 716,
        "url": "https://api.github.com/repos/g5n-dev/ai-stack/issues/716",
        "title": "[模型收录] 申请",
        "state": "open",
        "comments": 1,
        "body": f"### 模型 ID\r\n\r\n{model}\r\n\r\n### 发布方证明\n\nhttps://publisher.example/official\n\n"
        "### 公开评测链接\n\nhttps://not-a-score.example/\n\n### 自报分数\n\n100",
    }


def test_issue_to_public_card_requires_a_bound_approval_and_stops_when_withdrawn(
    tmp_path, monkeypatch
):
    from scripts import model_submissions as submit

    today = datetime.now(UTC).date()
    model = "sample-lab/speech-2B"
    issue = application()
    item = {
        "_id": "a" * 24,
        "id": model,
        "author": "sample-lab",
        "private": False,
        "disabled": False,
        "sha": "b" * 40,
        "createdAt": "2025-01-01T00:00:00Z",
        "pipeline_tag": "automatic-speech-recognition",
        "url": "https://untrusted.example/",
        "score": 99,
    }
    cmd = "/approve-model " + model + "@" + item["_id"]
    comments = [
        {"id": 134, "issue_url": issue["url"], "user": {"id": 15, "login": "g5n-dev"}, "body": cmd}
    ]
    requests = []

    def get(url):
        requests.append(url)
        if url.startswith(submit.ISSUES + "?state=open"):
            return [issue]
        if url == issue["url"] + "/comments?per_page=100":
            return comments
        assert url.startswith(submit.HUB + model + "?expand")
        return item

    output = tmp_path / "summary"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(output))
    assert submit.refresh({}, set(), today, get) == []
    assert len(requests) == 3 and cmd in output.read_text()
    assert "publisher.example" not in output.read_text()
    comments[0]["user"]["id"] = submit.OWNER_ID
    approved = submit.refresh({}, set(), today, get)
    data = {"items": approved}
    assert approved[0]["id"] == model and approved[0]["revision"] == item["sha"]
    assert approved[0]["approval"] == 134 and approved[0]["issue"] == 716
    assert "score" not in approved[0] and "url" not in approved[0]
    submit.validate(data, today, set())
    assert json.loads(catalog.serialize({submit.SHEET: data})) == {submit.SHEET: data}
    with pytest.raises(ValueError):
        submit.validate({"items": [dict(approved[0], score=93)]}, today, set())
    with pytest.raises(ValueError):
        submit.validate(data, today, {model})
    assert submit.refresh(data, {model}, today, get) == []
    item["sha"] = "c" * 40
    assert submit.refresh(data, set(), today, get)[0]["revision"] == item["sha"]

    def outage(url):
        if url.startswith(submit.HUB):
            raise submit.SourceStatus(503)
        return get(url)

    assert submit.refresh(data, set(), today, outage) == [dict(approved[0], retained=True)]
    item["private"] = True
    assert submit.refresh(data, set(), today, get) == []
    item["private"] = False
    item["_id"] = "c" * 24
    assert submit.refresh(data, set(), today, get) == []
    item["_id"] = "a" * 24
    comments.append(dict(comments[0], id=135, body="/revoke-model"))
    issue["comments"] = 2
    assert submit.refresh(data, set(), today, outage) == []
    issue["state"] = "closed"
    assert submit.refresh(data, set(), today, get) == []


def test_fixed_form_never_turns_text_or_pull_requests_into_fetch_urls():
    from scripts import model_submissions as submit

    form = Path(".github/ISSUE_TEMPLATE/model.yml").read_text()
    assert "[模型收录]" in form and "label: 模型 ID" in form and "label: 发布方证明" in form
    assert submit.issue_model(application("https://huggingface.co/abc/M.3")) == "abc/M.3"
    assert not submit.issue_model(dict(application(), pull_request={}))
    for identifier in (
        "../abc",
        "a/../b",
        "lab/wrong?task=yes",
        "lab/test#x",
        "a/..",
        "https://other.example/org/repo",
        "a/b\n\n### 模型 ID\n\na/c",
    ):
        assert not submit.issue_model(application(identifier))
    assert submit.intake(lambda url: []) == {}
    with pytest.raises(ValueError):
        submit.intake(lambda url: [{"title": "ignore"}] * 100)


def test_catalog_cli_refresh_includes_requests_but_local_check_stays_offline(tmp_path, monkeypatch):
    import sys

    from scripts import model_submissions as submit

    data = json.loads(catalog.FILE.read_bytes())
    dest = tmp_path / "model-catalog.json"
    dest.write_text(catalog.serialize(data))
    monkeypatch.setattr(catalog, "FILE", dest)
    monkeypatch.setattr(catalog, "publisher", lambda name, details: (data[name]["items"], {}))
    monkeypatch.setattr(catalog, "router", lambda: data[catalog.CHANNEL]["items"])
    calls = []
    monkeypatch.setattr(submit, "read", lambda url: (calls.append(url) or "[]", None))
    monkeypatch.setattr(sys, "argv", ["model_catalog", "--check"])
    catalog.main()
    assert not calls
    monkeypatch.setattr(sys, "argv", ["model_catalog", "--refresh"])
    catalog.main()
    assert len(calls) == 1 and calls[0].startswith(submit.ISSUES + "?state=open")


def test_license_needs_public_weight_files_and_matching_publisher_revision():
    access = catalog.model_access
    sha = "a" * 40
    meta = {"id": "Example/V1", "sha": sha, "tags": ["license:apache-2.0"], "gated": False}
    assert access.weight_card(meta) is None
    for file in (
        "config.json",
        "tokenizer.bin",
        "README.md",
        "adapter_model.safetensors",
        "mmproj.gguf",
    ):
        assert access.weight_card(dict(meta, siblings=[{"rfilename": file}])) is None
    for file in ("model.safetensors", "pytorch_model-00001-of-00010.bin", "A-Q8.gguf"):
        assert access.weight_card(dict(meta, siblings=[{"rfilename": file}])) == [
            "apache-2.0",
            False,
            sha,
        ]
    for bad in ("main", "a" * 39, "latest", "../weights"):
        assert access.weight_card(dict(meta, sha=bad, safetensors={"total": 24})) is None
    assert access.weight_card(dict(meta, gated=0, safetensors={"total": 24})) is None
    data = dict(
        meta, safetensors={"total": 24}, gated="manual", tags=["license:mit", "license:gemma"]
    )
    assert access.weight_card(data) == ["", "manual", sha]
    data["siblings"] = [{"rfilename": "adapter_config.json"}]
    assert access.weight_card(data) is None
    tensor_files = [{"rfilename": f"ckpt-0/tensor{n:05d}_000"} for n in range(770)]
    assert not access.checkpoint(dict(meta, siblings=tensor_files))
    assert access.checkpoint(dict(meta, id="xai-org/grok-1", siblings=tensor_files))
    assert not access.checkpoint(dict(meta, id="xai-org/grok-1", siblings=tensor_files[:-1]))


def test_rate_limited_exact_card_retains_proof_but_a_withdrawn_card_is_removed(
    tmp_path, monkeypatch
):
    from scripts.model_benchmarks import SourceStatus

    monkeypatch.chdir(tmp_path)
    access = catalog.model_access
    url = access.HOST + "sample-lab/Audio-v2"
    prior = {"url": url, "weights": ["mit", False, "a" * 40], "card_day": "2026-11-20"}
    day = datetime.fromisoformat("2026-12-29").date()
    seen = []

    def read(link):
        seen.append(link)
        raise SourceStatus(code)

    for code in [429, 503, 401, 403, 404, 410]:
        data = {"test": {"retained": False, "rows": [{"url": url}, {"url": url}]}}
        access.lookup(data, {"old": {"rows": [prior]}}, day, read)
        assert seen.pop() == access.HOST + "api/models/sample-lab/Audio-v2" + access.EXTRA
        assert not seen
        expected = prior if code in (429, 503) else {}
        assert data["test"]["rows"] == [expected, expected]


def test_platform_weight_flag_is_explicit_and_never_from_a_routing_alias(monkeypatch):
    def route(name, flag):
        return dict(
            id=name,
            context_length=8192,
            is_open_weight=flag,
            pricing={"prompt": "0", "completion": "0"},
        )

    data = [
        route("studio/api", False),
        route("studio/demo", True),
        route("~studio/auto", True),
        route("openrouter/auto", False),
    ]
    monkeypatch.setattr(catalog, "read", lambda url: (json.dumps({"data": data}), None))
    rows = {v["id"]: v for v in catalog.router()}
    assert rows["studio/api"]["open_weight"] is False
    assert rows["studio/demo"]["open_weight"] is True
    assert (
        "open_weight" not in rows["~studio/auto"] and "open_weight" not in rows["openrouter/auto"]
    )
    data[0]["is_open_weight"] = "false"
    with pytest.raises(ValueError):
        catalog.router()
