"""Find evidence about model weights in public publisher metadata."""

from __future__ import annotations

import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

HOST = "https://huggingface.co/"
MODEL = re.compile("[A-Za-z0-9_][A-Za-z0-9_-]{0,58}/[A-Za-z0-9_][A-Za-z0-9_.-]{0,95}")
EXTRA = "?" + "&".join(
    "expand%5B%5D=" + field
    for field in (
        "author",
        "private",
        "disabled",
        "sha",
        "gated",
        "safetensors",
        "tags",
        "siblings",
    )
)
WEIGHTS = re.compile(
    r"(?:pytorch_model|model)(?:-\d{5}-of-\d{5})?\.(?:bin|safetensors)"
    r"|tf_model\.h5|flax_model\.msgpack|[\w.-]+\.gguf"
)


def require(test, message):
    if not test:
        raise ValueError(message)


def checkpoint(data):
    """Require a published weight manifest or a recognized checkpoint, not a license tag alone."""
    total = (data.get("safetensors") or {}).get("total")
    files = {s["rfilename"] for s in data.get("siblings", [])}
    if any(
        WEIGHTS.fullmatch(name) and not re.search(r"mmproj|adapter|lora|projector", name, re.I)
        for name in files
    ):
        return True
    if "adapter_config.json" in files or "adapter_model.safetensors" in files:
        return False
    if type(total) is int and total > 0:
        return True
    # xAI publishes its original tensor shards and tensor-parallel checkpoints.
    # Match the publisher, layout and model exactly. Never download the weights.
    if data.get("id") == "xai-org/grok-1":
        return all(f"ckpt-0/tensor{i:05d}_000" in files for i in range(770))
    if data.get("id") == "xai-org/grok-2":
        return "pytorch_model-00000-TP-common.safetensors" in files and any(
            re.fullmatch(r"pytorch_model-\d{5}-TP-\d+\.safetensors", f) for f in files
        )
    return False


def weight_card(data):
    """Record a license only against public weights, never from the upstream base."""
    if not re.fullmatch(r"[a-f0-9]{40}", data.get("sha") or "") or not checkpoint(data):
        return None
    tags = [s.removeprefix("license:") for s in data.get("tags", []) if s.startswith("license:")]
    value = (
        tags[0] if len(tags) == 1 and re.fullmatch(r"[a-z0-9][a-z0-9.+_-]{0,60}", tags[0]) else ""
    )
    if data.get("gated") is not False and data.get("gated") not in ("auto", "manual"):
        return None
    return [value, data["gated"], data["sha"]]


def verify_weights(values):
    require(isinstance(values, list) and len(values) == 3, "bad weight record")
    name, gate, rev = values
    require(
        (name == "" or re.fullmatch("[a-z0-9][a-z0-9.+_-]{0,60}", name))
        and (gate is False or gate in ("auto", "manual"))
        and re.fullmatch("[a-f0-9]{40}", rev),
        "bad license or model revision",
    )


def google_card(key: str, name: str) -> str | None:
    """Exact instruction models and encoders in Google's published tables."""
    if key == "gemma4":
        version = re.fullmatch(r"Gemma 4 (31B|26B A4B|12B Unified|E4B|E2B)", name)
        if version:
            return "google/gemma-4-" + version[1].removesuffix(" Unified").replace(" ", "-") + "-it"
        if name == "Gemma 3 27B (no think)":
            return "google/gemma-3-27b-it"
    if key == "gemma3" and (size := re.fullmatch(r"Gemma 3 IT (27|12|4|1)B", name)):
        return "google/gemma-3-" + size[1] + "b-it"
    if key == "siglip":
        size = re.fullmatch(
            r"SigLIP 2( \(NaFlex\))? (B|L|So400m|g-opt)/(14|16|32) · (224|256|384|512|256 tokens)",
            name,
        )
        if size and bool(size[1]) == (size[4] == "256 tokens"):
            encoder = {"B": "base", "L": "large", "So400m": "so400m", "g-opt": "giant-opt"}[size[2]]
            return f"google/siglip2-{encoder}-patch{size[3]}-" + ("naflex" if size[1] else size[4])
    return None


def identifier(item):
    url = item.get("url", "")
    model = url.removeprefix(HOST)
    if model != url and ".." not in model and MODEL.fullmatch(model):
        return model
    return None


def lookup(boards, previous, today, read):
    """One fetch per exact public ID. Never fetch an article or a supplied URL."""
    stamp = today.isoformat()
    jobs = {}
    deadline = time.monotonic() + 60
    verified, prior = {}, {}
    snapshot = Path("blog/static/data/model-catalog.json")
    if snapshot.is_file():
        for data in json.loads(snapshot.read_bytes()).values():
            if data.get("checked") == stamp:
                verified.update(data.get("cards", {}))
    for b in previous.values():
        for item in b["rows"]:
            if model := identifier(item):
                if "weights" in item and (model not in prior or item["card_day"] > prior[model][0]):
                    prior[model] = (item["card_day"], item["weights"])
                if item.get("card_day") == stamp:
                    verified[model] = item.get("weights")
    for b in boards.values():
        if b["retained"]:
            continue
        for item in b["rows"]:
            if model := identifier(item):
                jobs.setdefault(model, []).append(item)

    def evidence(model):
        if model in verified:
            return stamp, verified[model]
        if time.monotonic() >= deadline:
            return prior.get(model)
        try:
            info = json.loads(read(HOST + "api/models/" + model + EXTRA)[0])
            if (
                info["id"] != model
                or info["author"] != model.split("/")[0]
                or info["private"] is not False
                or info["disabled"] is not False
            ):
                return None
            return stamp, weight_card(info)
        except (
            requests.RequestException,
            TypeError,
            KeyError,
            AttributeError,
            ValueError,
            TimeoutError,
        ) as exc:
            if getattr(exc, "status", None) in (401, 403, 404, 410):
                return None
            return prior.get(model)

    with ThreadPoolExecutor(max_workers=4) as pool:
        complete = 0
        for model, result in zip(jobs, pool.map(evidence, jobs), strict=True):
            for item in jobs[model]:
                if result is None:
                    # A link auto-generated by a leaderboard is not proof of an
                    # existing model card. Still retain the benchmark result.
                    item.pop("url", None)
                    item.pop("weights", None)
                    item.pop("card_day", None)
                    continue
                item["card_day"], card = result
                item.pop("weights", None)
                if card:
                    item["weights"] = card
                    complete += 1
    print(f"Weight metadata: {complete} rows with verified weight files")
