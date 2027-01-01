"""Collect public model IDs and explicitly separate publisher and channel records."""

from __future__ import annotations

import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

import requests

from scripts import model_access
from scripts import model_submissions as submissions
from scripts.model_benchmarks import number, read, require

FILE = Path("blog/static/data/model-catalog.json")
SPECS = Path("blog/data/model_sizes.json")
PUBLISHERS = (
    "Qwen",
    "deepseek-ai",
    "moonshotai",
    "zai-org",
    "MiniMaxAI",
    "tencent",
    "ByteDance-Seed",
    "XiaomiMiMo",
    "baidu",
    "meta-llama",
    "mistralai",
    "google",
    "microsoft",
    "nvidia",
    "openai",
    "apple",
    "facebook",
    "allenai",
    "ibm-granite",
    "CohereLabs",
    "internlm",
    "01-ai",
    "baichuan-inc",
    "stepfun-ai",
    "OpenGVLab",
    "Wan-AI",
    "FunAudioLLM",
    "fishaudio",
    "nari-labs",
    "stabilityai",
    "black-forest-labs",
    "Lightricks",
    "HuggingFaceTB",
    "BAAI",
    "ByteDance",
    "hexgrad",
    "IndexTeam",
    "inclusionAI",
    "TencentARC",
    "openbmb",
    "perplexity-ai",
    "NousResearch",
    "Skywork",
    "xai-org",
)
CHANNEL = "OpenRouter"
DIRECTORY = "https://openrouter.ai/api/v1/models"
HUB = "https://huggingface.co/api/models"
ID = re.compile(r"[A-Za-z0-9_~-][A-Za-z0-9_.~-]{0,59}/[A-Za-z0-9_~-][A-Za-z0-9_.:~-]{0,159}")


def publisher(author, *, details=False):
    require(author in PUBLISHERS, "unknown organization")
    # File lists can be much larger than the card metadata. Keep the same
    # bounded response size even for publishers with many checkpoint shards.
    batch = 250 if details else 1000
    base = f"{HUB}?author={author}&limit={batch}&expand%5B%5D=createdAt"
    if details:
        base += "".join(
            "&expand%5B%5D=" + s for s in ("gated", "safetensors", "sha", "tags", "siblings")
        )
    cards = {}
    url = base
    result = []
    for _ in range(12):
        body, link = read(url, pagination=True)
        page = json.loads(body)
        require(isinstance(page, list) and page, "empty model list")
        for record in page:
            model = record["id"]
            result.append(model)
            if details and (data := model_access.weight_card(record)):
                cards[model] = data
        if not link:
            return (sorted(result), dict(sorted(cards.items()))) if details else sorted(result)
        # Parse only the continuation value. Never follow a response URL.
        parts = urlsplit(link)
        require(
            parts.scheme == "https"
            and parts.netloc == "huggingface.co"
            and parts.path == "/api/models",
            "wrong catalog host",
        )
        params = parse_qs(parts.query)
        require(params["author"] == [author] and len(params["cursor"]) == 1, "wrong page")
        cursor = params["cursor"][0]
        require(re.fullmatch(r"[a-zA-Z0-9=_+./-]{1,1200}", cursor), "bad cursor")
        url = base + "&cursor=" + quote(cursor, safe="")
    raise ValueError("publisher pagination limit")


def per_million(value):
    require(
        type(value) is str
        and re.fullmatch(r"(?:-1|0|[0-9]+(?:\.[0-9]{1,15})?(?:[eE]-?\d{1,2})?)", value),
        "invalid USD token cost",
    )
    cost = Decimal(value)
    if cost == -1:
        return None  # variable-price routing, not a negative or free API
    return float(cost * 1000000)


def router():
    data = json.loads(read(DIRECTORY)[0])["data"]
    result = []
    for item in data:
        price = item["pricing"]
        record = {
            "id": item["id"],
            "context": item["context_length"],
            "input": per_million(price["prompt"]),
            "output": per_million(price["completion"]),
        }
        if price.get("overrides"):
            record["tiered"] = True
        # A router alias may change its backend. Its metadata cannot establish
        # the license or availability of any one checkpoint.
        if "is_open_weight" in item and not item["id"].startswith(("~", "openrouter/")):
            require(type(item["is_open_weight"]) is bool, "ambiguous route availability")
            record["open_weight"] = item["is_open_weight"]
        if price.get("request"):
            record["request"] = float(price["request"])
        result.append(record)
    return sorted(result, key=lambda v: v["id"])


def validate(name, sheet, today):
    require(
        set(sheet) - ({"cards"} if name in PUBLISHERS else set())
        == {"items", "checked", "retained"}
        and type(sheet["retained"]) is bool,
        "invalid sheet",
    )
    stamp = date.fromisoformat(sheet["checked"])
    require(stamp.isoformat() == sheet["checked"] and stamp <= today, "invalid catalog date")
    rows = sheet["items"]
    require(
        isinstance(rows, list) and 0 < len(rows) <= 12000, "empty or excessive number of models"
    )
    ids = set()
    for row in rows:
        if name == CHANNEL:
            require(
                {"id", "input", "output", "context"}
                <= set(row)
                <= {"id", "input", "output", "context", "tiered", "request", "open_weight"},
                "invalid channel keys",
            )
            require(type(row["context"]) is int and 0 < row["context"] <= 1_000_000_000, "context")
            for k in ("input", "output", "request"):
                if k in row and row[k] is not None:
                    number(row[k], 100000)
            require("tiered" not in row or row["tiered"] is True, "invalid flag")
            if "open_weight" in row:
                require(
                    type(row["open_weight"]) is bool
                    and not row["id"].startswith(("~", "openrouter/")),
                    "unverified routing alias",
                )
            model = row["id"]
        else:
            require(
                name in PUBLISHERS and type(row) is str and row.startswith(name + "/"),
                "wrong organization",
            )
            model = row
        require(
            ID.fullmatch(model) and model not in ids and ".." not in model,
            "bad or duplicate model ID",
        )
        ids.add(model)
    if "cards" in sheet:
        require(isinstance(sheet["cards"], dict) and set(sheet["cards"]) <= ids, "unlisted license")
        for evidence in sheet["cards"].values():
            model_access.verify_weights(evidence)


def listed(snapshot):
    return {model for author in PUBLISHERS for model in snapshot[author]["items"]}


def verify(snapshot, today):
    require(
        set(snapshot) - {submissions.SHEET} == set(PUBLISHERS) | {CHANNEL}, "missing catalog source"
    )
    for name, sheet in snapshot.items():
        if name != submissions.SHEET:
            validate(name, sheet, today)
    if submissions.SHEET in snapshot:
        submissions.validate(snapshot[submissions.SHEET], today, listed(snapshot))


def verify_specs(specs, today):
    """Reviewed card revisions are static. Never lift specs from a sibling model."""
    require(isinstance(specs, dict) and specs, "no model specifications")
    fields = {"size", "active", "backbone", "prefill", "decode", "component", "ngram", "mtp"}
    flags = {"per_step", "approximate", "language_decoder", "visual_generation"}
    for model, spec in specs.items():
        for ref in (model, spec.get("source", model)):
            require(
                ID.fullmatch(ref)
                and ".." not in ref
                and ref.split("/")[0] == model.split("/")[0] in PUBLISHERS,
                "unknown model card",
            )
        require(re.fullmatch(r"[0-9a-f]{40}", spec["revision"]), "missing card revision")
        stamp = date.fromisoformat(spec["checked"])
        require(stamp.isoformat() == spec["checked"] and stamp <= today, "bad card date")
        require(
            set(spec) <= fields | flags | {"revision", "checked", "source"},
            "unexpected card annotation",
        )
        for flag in flags & set(spec):
            require(spec[flag] is True, "bad card qualifier")
        quantities = fields & set(spec)
        require(
            quantities
            in (
                {"size"},
                {"active"},
                {"size", "active"},
                {"backbone", "prefill", "decode"},
                {"backbone", "active", "ngram", "mtp"},
                {"component"},
            ),
            "unclear parameter counts",
        )
        if spec.get("visual_generation"):
            require("component" in spec, "visual generation requires a component count")
        for key in quantities:
            value = spec[key]
            require(
                re.fullmatch(r"\d{1,5}(?:\.\d{1,6})?[MBT]", value) and float(value[:-1]) > 0,
                "invalid parameter specification",
            )


def refresh(previous, today, *, with_requests=False):
    result = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = {
            author: pool.submit(publisher, author, details=True)
            if with_requests
            else pool.submit(publisher, author)
            for author in PUBLISHERS
        }
        jobs[CHANNEL] = pool.submit(router)
        for name, job in jobs.items():
            try:
                items, cards = (
                    job.result() if with_requests and name != CHANNEL else (job.result(), {})
                )
                sheet = {"items": items, "checked": today.isoformat(), "retained": False}
                if cards:
                    sheet["cards"] = cards
                validate(name, sheet, today)
                if name in previous:
                    require(
                        len(sheet["items"]) * 2 >= len(previous[name]["items"]), "truncated catalog"
                    )
                print(f"Model catalog {name}: {len(sheet['items'])} entries")
            except (
                ValueError,
                TypeError,
                KeyError,
                IndexError,
                AttributeError,
                InvalidOperation,
                OverflowError,
                requests.RequestException,
            ) as exc:
                if name not in previous:
                    raise ValueError(f"No initial model directory for {name}") from exc
                sheet = dict(previous[name], retained=True)
                print(
                    f"::warning::{name} catalog retained from {sheet['checked']} "
                    f"({type(exc).__name__})"
                )
            result[name] = sheet
    if with_requests:
        rows = submissions.refresh(previous.get(submissions.SHEET, {}), listed(result), today)
        if rows:
            result[submissions.SHEET] = {"items": rows}
    elif submissions.SHEET in previous:
        result[submissions.SHEET] = previous[submissions.SHEET]
    verify(result, today)
    return result


def serialize(snapshot):
    """One model per line so a change to any price or ID is reviewable."""

    def encode(value):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)

    sections = []
    for name, data in snapshot.items():
        rows = ",\n    ".join(encode(item) for item in data["items"])
        metadata = encode({k: v for k, v in data.items() if k not in ("items", "cards")})
        prefix = metadata[:-1] + ("," if metadata != "{}" else "")
        if "cards" in data:
            pairs = ",\n    ".join(encode(k) + ":" + encode(v) for k, v in data["cards"].items())
            prefix += '"cards":{\n    ' + pairs + "\n  },"
        sections.append(f'  {encode(name)}:{prefix}"items":[\n    {rows}\n  ]}}')
    return "{\n" + ",\n".join(sections) + "\n}\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument("--check", action="store_true")
    options.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    today = datetime.now(UTC).date()
    verify_specs(json.loads(SPECS.read_bytes()), today)
    previous = {}
    if FILE.exists() or args.check:
        previous = json.loads(FILE.read_bytes())
        verify(previous, today)
    if args.refresh:
        result = refresh(previous, today, with_requests=True)
        if result != previous:
            temp = FILE.with_suffix(".tmp")
            temp.write_text(serialize(result), encoding="utf-8")
            temp.replace(FILE)
    else:
        print(
            f"Verified {len(previous)} sources and "
            f"{sum(len(s['items']) for s in previous.values())} catalog entries."
        )


if __name__ == "__main__":
    main()
