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
