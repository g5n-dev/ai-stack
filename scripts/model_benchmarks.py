"""Read public score tables during a data refresh. All builds verify the saved copy offline."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from email.utils import parsedate_to_datetime
from pathlib import Path

import requests
from bs4 import BeautifulSoup

if __package__:
    from . import arena_dimensions, arena_export, model_access
    from . import model_dimensions as dims
else:
    import arena_dimensions
    import arena_export
    import model_access
    import model_dimensions as dims

SOURCE_ERRORS = (
    ValueError,
    RecursionError,
    TypeError,
    KeyError,
    IndexError,
    AttributeError,
    StopIteration,
    OverflowError,
    TimeoutError,
    requests.RequestException,
)

FILE = Path("blog/data/model_benchmarks.json")
LIMIT = 15
HELM = "https://storage.googleapis.com/crfm-helm-public/lite/benchmark_output/releases"
HELM_CONFIG = "https://crfm.stanford.edu/helm/lite/latest/config.js"
# Fixed routes and page-specific title markers keep the tasks independent,
# even when a publisher serves the generic landing page with a 200 status.
ARENAS = {
    "arena": ("chat/text", "Text Arena"),
    "arena-zh": ("chat/text/chinese", "Best LLM for Chinese"),
    "vision": ("chat/vision", "Vision Arena"),
    "image": ("image/text-to-image", "Text-to-Image"),
    "image-edit": ("image/image-edit/single-image", "Best AI for Single-Image Editing"),
    "video": ("video/text-to-video", "Text-to-Video"),
    "i2v": ("video/image-to-video", "Image-to-Video"),
    "video-edit": ("video/video-edit", "Video Edit Arena"),
    "webdev": ("code/webdev", "WebDev Arena"),
    "agent": ("agent", "Agent Arena"),
}
ARC = "https://arcprize.org/leaderboard"
SWE = "https://www.swebench.com/"
MMMU = "https://mmmu-benchmark.github.io/leaderboard_data.json"
ASR = "https://hf-audio-open-asr-leaderboard.hf.space"
TTS = "https://hf-audio-open-tts-leaderboard.hf.space"
FIXED = {
    "mmmu": "MMMU-Pro",
    "mmmu-test": "MMMU Test",
    "arc2": "ARC-AGI-2",
    "arc3": "ARC-AGI-3 Standard",
    "swe": "SWE-bench Verified",
    **{key: item[1] for key, item in dims.TASKS.items()},
}
LOWER = set(dims.SPEECH)
SOURCES = (*ARENAS, *FIXED, "helm", *dims.SPEECH)
VERSION = r"v[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}"
CARD = re.compile(r"https://huggingface\.co/[\w-]+/[\w.-]+", re.ASCII)
PROFILE = re.compile(r"[\w-]+(?:\.[\w-]+)*", re.ASCII)
ARC_PROFILE = re.compile(r"https://arcprize\.org/results/[a-zA-Z0-9_-]+")

# The source may include arbitrary links. Use an external reference only
# when both its label and its exact destination match a reviewed pair.
# New models are ranked even when they have no reviewed external reference.
DOCUMENTS = {
    "Chance Vision 1.5": "https://www.chance.vision/",
    "Chance Vision 1.5 Pro": "https://www.chancevision.ai",
    "GPT-5.1 Thinking": "https://openai.com/index/gpt-5-1-for-developers/",
    "GPT-5.2 Thinking w/o tools": "https://openai.com/index/introducing-gpt-5-2/",
    "GPT-5.4 Thinking w/o tools": "https://openai.com/index/introducing-gpt-5-4/",
    "GPT-5.5 w/o tools": "https://openai.com/index/introducing-gpt-5-5/",
    "GPT-5.6 Sol w/o tools": "https://openai.com/index/gpt-5-6/",
    "GPT-5.6 Terra w/o tools": "https://openai.com/index/gpt-5-6/",
    "Gemini 3.0 Deep-Think": "https://storage.googleapis.com/deepmind-media/gemini/gemini_3_deep_think_model_evaluation.pdf",
    "Gemini 3.0 Flash": "https://blog.google/products/gemini/gemini-3-flash/",
    "Gemini 3.0 Pro": "https://blog.google/products/gemini/gemini-3/#gemini-3",
    "Gemini 3.1 Pro Thinking (High)": "https://deepmind.google/models/gemini/pro/",
    "Gemini 3.5 Flash": "https://deepmind.google/models/model-cards/gemini-3-5-flash/",
    "Muse Spark Thinking": "https://ai.meta.com/blog/introducing-muse-spark-msl/",
    "Sonaflow/bessel-consensus3-r1": "https://besselaudio.com/model-card",
    "assemblyai/assemblyai-stt-3-7": "https://www.assemblyai.com/docs/getting-started/models#assemblyai-stt-3-7",
    "iMed-6 Horus": "https://arxiv.org/abs/2503.21836",
    "kiefer/sophea-asr-k2": "https://platform.sophea.ai/docs",
    "microsoft/azure-speech-09-2026": "https://learn.microsoft.com/en-us/azure/ai-services/speech-service/llm-speech?tabs=new-foundry%2Cmacos%2Cwindows&pivots=programming-language-rest",
    "modulate/multilingual": "https://docs.modulate.ai/api-reference/stt/batch-multilingual-vfast",
    "openai/gpt-transcribe": "https://platform.openai.com/docs/guides/speech-to-text",
    "oruk/oruk-flagship": "https://oruk.ai/docs#models",
    "p99lab/audrey-1": "https://www.p99lab.com/docs/audrey",
    "speechmatics/melia-1": "https://docs.speechmatics.com/speech-to-text/batch/quickstart",
    "sprag/symphony": "https://sprag.ai/models/symphony",
}


def arena_url(key):
    return "https://arena.ai/leaderboard/" + ARENAS[key][0]


def approved_reference(key, name, url):
    if not isinstance(url, str) or not url:
        return False
    if key in ARENAS:
        prefix = arena_url(key) + "/models/"
        return url.startswith(prefix) and bool(PROFILE.fullmatch(url[len(prefix) :]))
    if key in ("arc2", "arc3"):
        return bool(ARC_PROFILE.fullmatch(url))
    if ref := model_access.google_card(key, name):
        return url == model_access.HOST + ref
    if key in ("reward", "judge", "cmteb"):
        return bool(
            CARD.fullmatch(url)
            and url == "https://huggingface.co/" + name
            and not url.endswith(("/..", "/."))
        )
    if key in LOWER and CARD.fullmatch(url):
        return not url.endswith(("/..", "/."))
    return (key in LOWER or key in ("mmmu", "mmmu-test")) and url == DOCUMENTS.get(name)


class SourceStatus(ValueError):
    def __init__(self, status):
        self.status = int(status)
        super().__init__("unexpected response")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(url, *, payload=None, pagination=False, binary=False):
    """No credentials, source-supplied URLs, redirects or unbounded downloads."""
    started = time.monotonic()
    with requests.Session() as client:
        # Keep the runner’s TLS trust store and proxy settings, never use .netrc.
        client.auth = lambda request: request
        with client.request(
            "GET" if payload is None else "POST",
            url,
            json=payload,
            timeout=(5, 20),
            stream=True,
            allow_redirects=False,
            headers={"User-Agent": "AI-Stack/1.0 public rankings (+https://ai-stack.site/models/)"},
        ) as response:
            if response.status_code != 200:
                raise SourceStatus(response.status_code)
            body = bytearray()
            for chunk in response.iter_content(65536):
                require(time.monotonic() - started < 32, "slow response")
                require(len(body) + len(chunk) <= 8 * 1024 * 1024, "response too large")
                body.extend(chunk)
            if pagination:
                return body.decode("utf-8"), response.links.get("next", {}).get("url")
            return (bytes(body) if binary else body.decode("utf-8")), response.headers.get(
                "Last-Modified"
            )


def number(value, limit=100, *, minimum=0):
    require(type(value) in (int, float) and math.isfinite(value), "invalid number")
    require(minimum <= value <= limit, "score out of range")
    return value


def table(key, rows, as_of, edition, **extra):
    # Preserve the publisher's order when the displayed precision hides a tie.
    rows.sort(key=lambda item: item["score"], reverse=key not in LOWER)
    return {
        "as_of": as_of,
        "edition": edition,
        "rows": rows,
        **extra,
    }


def helm_scores(data, version, day):
    group = next(g for g in data if g["title"] == "Accuracy")
    columns = [item["value"] for item in group["header"]]
    require(columns[:2] == ["Model", "Mean win rate"], "unknown HELM metric")
    require(group["header"][1].get("lower_is_better") is False, "HELM direction changed")
    rows = []
    for cells in group["rows"]:
        if cells[1].get("value") is not None:
            row = {"name": cells[0]["value"], "score": round(number(cells[1]["value"], 1) * 100, 2)}
            if set(dims.HELM) <= set(columns):
                details = dims.dimensions(cells, columns, dims.HELM)
                require(
                    all(
                        group["header"][columns.index(h)]["lower_is_better"] is False
                        for h in dims.HELM
                    ),
                    "HELM dimensions changed",
                )
                row["facets"] = [
                    None if cell.get("value") is None else round(number(cell["value"], 1) * 100, 4)
                    for cell in details
                ]
            rows.append(row)
    return table("helm", rows, day, version)


def fetch_helm():
    config, _ = read(HELM_CONFIG)
    version = re.search(r'window\.RELEASE\s*=\s*"(' + VERSION + r')"', config)
    require(version, "no HELM release")
    raw, modified = read(f"{HELM}/{version[1]}/groups/core_scenarios.json")
    day = parsedate_to_datetime(modified).date().isoformat()
    return helm_scores(json.loads(raw), version[1], day)


def cost_unit(key):
    if key in ("video", "i2v", "video-edit"):
        return "video"
    if key in ("image", "image-edit"):
        return "image"
    return "task"


def arena_payload(page):
    """Read the published View all data as JSON. Never run upstream JavaScript."""
    marker = "self.__next_f.push("
    chunks = []
    for script in page.select("script:not([src])"):
        text = script.get_text().strip()
        if text.startswith(marker):
            values, _ = json.JSONDecoder().raw_decode(text[len(marker) :])
            if values[0] == 1:
                require(isinstance(values[1], str), "bad Arena data chunk")
                chunks.append(values[1])
    return "".join(chunks)


def arena_section(payload, key):
    tag = '"' + key + '":'
    require(payload.count(tag + "{") == 1, "ambiguous Arena source")
    start = payload.index(tag + "{") + len(tag)
    return json.JSONDecoder().raw_decode(payload, start)[0]


def arena_cost(entry):
    # Keep the public board's two decimal places and one-cent display floor.
    # Suppress thin samples, including unpriced tasks with zero placeholders.
    if entry is None:
        return None
    priced, total = entry["pricedSampleCount"], entry["totalSampleCount"]
    require(type(priced) is int and type(total) is int and 0 <= priced <= total, "bad samples")
    if priced < 100 or priced * 2 < total:
        return None
    usd = number(entry["medianUsd"], 100000)
    if usd <= 0:
        return None
    shown = Decimal.from_float(max(usd, 0.01)).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
    return float(shown)


def expand_arena(page, key, visible, day, count):
    # The JSON-LD list is the public roster. Only keep an entry if its name,
    # position and profile agree with the corresponding score in View all.
    records = [
        json.loads(node.get_text()) for node in page.select('script[type="application/ld+json"]')
    ]
    lists = [v for v in records if isinstance(v, dict) and v.get("@type") == "ItemList"]
    if not lists and count == len(visible):
        return visible
    require(len(lists) == 1 and lists[0]["url"] == arena_url(key), "wrong public roster")
    roster = lists[0]["itemListElement"]
    payload = arena_payload(page)
    agent = key == "agent"
    data = arena_section(payload, "snapshot" if agent else "leaderboard")
    scores = data["rows" if agent else "entries"]
    total = data["modelCount" if agent else "totalModels"]
    require(
        len(scores) == len(roster) == lists[0]["numberOfItems"] == total <= 3000
        and (not count or count == total),
        "incomplete public roster",
    )
    require(data["lastUpdated" if agent else "voteCutoffISOString"][:10] == day, "wrong date")
    costs = arena_section(payload, "costStats" if agent else "initialBattleCost")["entries"]
    field = "contenderName" if agent else "modelKey"
    by_model = {v[field]: v for v in costs}
    require(len(costs) == len(by_model), "ambiguous cost")
    copies = Counter(x["name"].casefold() for x in roster)
    rows = []
    for pos, (card, result) in enumerate(zip(roster, scores, strict=True), 1):
        require(card["position"] == result["rank"] == pos, "Arena rank mismatch")
        name = card["name"]
        require(name == result["model" if agent else "modelDisplayName"], "Arena name mismatch")
        require(result.get("isPublic", True) is True, "model outside public roster")
        token = result[field]
        url = arena_url(key) + "/models/" + token
        # The Chinese subcategory omits profile URLs from its JSON-LD.
        require(card.get("url", url if key == "arena-zh" else None) == url, "profile mismatch")
        require(approved_reference(key, name, url), "unsafe profile")
        value = 1000 * (1 + result["avgScore"]["value"]) if agent else result["rating"]
        row = {
            "name": name,
            "score": math.floor(number(value, 4000) + 0.5),
            "p50_usd": arena_cost(by_model.get(token)),
            "url": url,
        }
        if agent and result["releaseType"] in ("pre_release", "co_release"):
            row["preliminary"] = True
        if pos <= len(visible):
            require(row == visible[pos - 1], "Arena display mismatch")
        if copies[name.casefold()] > 1:
            row["record"] = token
        rows.append(row)
    return rows


def arena_scores(html, key="arena"):
    page = BeautifulSoup(html, "html.parser")
    title = ARENAS[key][1]
    require(title in page.title.get_text(), "wrong Arena page")
    require(page.select_one("link[rel=canonical]")["href"] == arena_url(key), "wrong Arena board")
    dates = {t["datetime"][:10] for t in page.select("time[datetime]")}
    require(len(dates) == 1, "ambiguous Arena date")
    text = page.get_text(" ", strip=True)
    unit = cost_unit(key)
    require(f"Cost per {unit} (P50)" in text, "Arena cost basis changed")
    # First check the server-rendered portion. Video Edit may have fewer than
    # fifteen models. Require every visible record before expanding the table.
    count = re.search(r"\bvotes\s+(\d+) models\b", text)
    available = int(count[1]) if count else LIMIT
    require(available >= 3, "incomplete Arena board")
    rows = []
    for listing in page.select("ol"):
        entries = listing.find_all("li", recursive=False)
        if len(entries) < min(available, LIMIT) or not listing.select_one("[data-share-rank]"):
            continue
        for rank, item in enumerate(entries[:LIMIT], start=1):
            cells = item.find_all("span", recursive=False)
            require(int(cells[0].select_one("[data-share-rank]").text) == rank, "invalid rank")
            model = cells[0].find("a", href=True)
            url = "https://arena.ai" + model["href"]
            require(approved_reference(key, "", url), "unexpected model link")
            score = int(cells[1].get_text(strip=True).replace(",", ""))
            field = cells[2]
            require(field.get("data-share-measure") == "cost", "missing cost column")
            raw_price = field.get_text(strip=True)
            price = None
            if raw_price not in ("N/A", "—", "-"):
                require(re.fullmatch(r"\$\d{1,5}\.\d{2,6}", raw_price), "unknown cost format")
                price = number(float(raw_price[1:]), 100000)
            rows.append(
                {
                    "p50_usd": price,
                    "name": model.get_text(" ", strip=True),
                    "score": score,
                    "url": url,
                    **({"preliminary": True} if "Preliminary" in item.get_text() else {}),
                }
            )
        break
    require(len(rows) == min(available, LIMIT), "published Arena count mismatch")
    rows = expand_arena(page, key, rows, next(iter(dates)), available if count else None)
    require(
        all(a["score"] >= b["score"] for a, b in zip(rows, rows[1:], strict=False)), "Arena order"
    )
    return table(key, rows, dates.pop(), title, cost_unit=unit, size=len(rows))


def arc_scores(html, key):
    # Each visible card contains the system's best result in each protocol.
    # Never read the generic "Score" column; it follows the current UI selection.
    page = BeautifulSoup(html, "html.parser")
    require("ARC Prize" in page.title.get_text(), "wrong reasoning board")
    column = {"arc2": "ARC-AGI-2", "arc3": "ARC-AGI-3 · Standard"}[key]
    rows = []
    dates = []
    for card in page.select('table[aria-label$=" best result per benchmark"]'):
        name = card["aria-label"].removesuffix(" best result per benchmark")
        headings = [x.get_text(" ", strip=True) for x in card.select("th")]
        cells = [x.get_text(" ", strip=True) for x in card.select("td")]
        require(len(cells) == len(headings), "ambiguous ARC row")
        score = cells[headings.index(column)]
        stamp = cells[headings.index("Date")]
        if score == "—" or stamp == "—" or name.startswith("Human "):
            continue
        require(re.fullmatch(r"\d+(?:\.\d+)?%", score), "ARC units")
        row = {"name": name, "score": number(float(score[:-1]))}
        if set(dims.ARC) <= set(headings):
            values = dims.dimensions(cells, headings, dims.ARC)
            row["facets"] = [dims.decimal(value, "%") for value in values]
        link = card.select_one('a[href^="/results/"]')
        if link and approved_reference(key, name, "https://arcprize.org" + link["href"]):
            row["url"] = "https://arcprize.org" + link["href"]
        rows.append(row)
        dates.append(date.fromisoformat(stamp))
    # Multiple efforts sometimes share a system label. Keep the best result on this task.
    unique = {}
    for row in rows:
        name = row["name"]
        if name not in unique or row["score"] > unique[name]["score"]:
            unique[name] = row
    return table(key, list(unique.values()), max(dates).isoformat(), FIXED[key])


def swe_scores(html):
    # Compare Verified runs with the same agent family. The model's effort
    # setting and release identifier remain part of the displayed label.
    page = BeautifulSoup(html, "html.parser")
    require("SWE-bench" in page.title.get_text(), "wrong SWE-bench page")
    data = json.loads(page.select_one("script#leaderboard-data[type='application/json']").string)
    results = next(group["results"] for group in data if group["name"] == "Verified")
    rows = []
    dates = []
    for result in results:
        if result.get("agent") != "mini-SWE-agent" or result.get("warning"):
            continue
        rows.append(
            {
                "name": result["name"],
                "score": number(result["resolved"]),
                "team_checked": result.get("checked") is True,
            }
        )
        if {"instance_calls", "instance_cost", "os_model"} <= result.keys():
            require(type(result["os_model"]) is bool, "SWE model access flag")
            rows[-1]["license"] = "open_source" if result["os_model"] else "non_open"
            rows[-1]["facets"] = [
                rows[-1]["score"],
                result["instance_calls"],
                result["instance_cost"],
            ]
        dates.append(date.fromisoformat(result["date"]))
    return table("swe", rows, max(dates).isoformat(), FIXED["swe"])


def mmmu_scores(data, key="mmmu"):
    require(key in ("mmmu", "mmmu-test"), "unknown MMMU task")
    rows = []
    dates = []
    for item in data["leaderboardData"]:
        info, scores = item["info"], item.get("test" if key == "mmmu-test" else "pro") or {}
        if info["type"] not in ("open_source", "proprietary"):
            continue
        if scores.get("overall") in (None, "", "-"):
            continue
        # Exclude explicitly tool-assisted runs; keep the original model label.
        if re.search(r"\b(?:w/|with)\s+(?:tools?|python|code interpreter)\b", info["name"], re.I):
            continue
        require(scores.get("source") in (None, "author"), "unknown MMMU attribution")
        require(type(scores["overall"]) in (int, float, str), "invalid accuracy")
        score = number(float(scores["overall"]))
        row = {"name": info["name"], "score": score, "author": scores.get("source") == "author"}
        row["license"] = info["type"]
        # Only the exact same record can supply another protocol. Keep the
        # two Pro modes distinct from the original validation and test sets.
        fields = dims.MMMU if key == "mmmu-test" else ("vision", "original")
        row["facets"] = [
            dims.decimal(str(scores[field])) if scores.get(field) is not None else None
            for field in fields
        ]
        if key == "mmmu":
            for split in ("validation", "test"):
                sibling = item.get(split) or {}
                # These supplementary results are explicitly author-reported.
                # Do not silently change their attribution if a source changes.
                value = sibling.get("overall") if sibling.get("source") == "author" else None
                row["facets"].append(dims.decimal(str(value)) if value is not None else None)
        if info.get("size") not in (None, "", "-"):
            require(re.fullmatch(r"\d+(?:\.\d+)?B", info["size"]), "unknown MMMU size unit")
            row["size_b"] = number(float(info["size"][:-1]), 100000)
        if approved_reference("mmmu", row["name"], info.get("link")):
            row["url"] = info["link"]
        rows.append(row)
        dates.append(date.fromisoformat(info["date"]))
    return table(key, rows, max(dates).isoformat(), FIXED[key])


def release(config):
    latest = next(
        c["props"]["choices"]
        for c in config["components"]
        if c["type"] == "dropdown" and c["props"].get("value") == "latest"
    )
    version = re.fullmatch(r"Latest results \((" + VERSION + r")\)", latest[0][0])
    require(version and latest[1][0].startswith("(" + version[1] + " "), "unknown HF release")
    return datetime.strptime(latest[1][1], "%d-%m-%Y").date().isoformat(), version[1]


def speech_scores(frame, metric, key, stamp, **info):
    headings = frame["headers"]
    require([h.lower() for h in headings[:2]] == ["rank", "model"], "unrecognized HF table")
    column = headings.index(metric)
    rows = []
    for rank, data in enumerate(frame["data"], start=1):
        if data[column] in ("", "NA", None, "-"):
            continue
        score = number(data[column])
        if key != "asr-zh":
            # Chinese uses the individual language column, not multilingual rank.
            require(
                rank == data[0] and (not rows or rows[-1]["score"] <= score),
                "unexpected speech rank or order",
            )
        link = BeautifulSoup(data[1], "html.parser").find("a", href=True)
        require(link, "missing model label")
        row = {"name": link.get_text(" ", strip=True), "score": score}
        if set(dims.SPEECH[key]) <= set(headings):
            row["facets"] = dims.speech_dimensions(key, data, headings)
        if key.startswith("tts-") and "License" in headings:
            value = data[headings.index("License")]
            if value:
                row["license"] = BeautifulSoup(value, "html.parser").get_text(strip=True)
        if "Size (B)" in headings:
            size = data[headings.index("Size (B)")]
            if size not in (None, "", "-", "NA"):
                row["size_b"] = number(size, 100000)
        if approved_reference(key, row["name"], link["href"]):
            row["url"] = link["href"]
        rows.append(row)
    return table(key, rows, *stamp, **info)


def asr_scores(config, key):
    frames = [c["props"]["value"] for c in config["components"] if c["type"] == "dataframe"]
    if key == "asr-zh":
        frame = next(
            t for t in frames if "Average ER ⬇️" in t["headers"] and "🇨🇳 Chinese" in t["headers"]
        )
        return speech_scores(frame, "🇨🇳 Chinese", key, release(config))
    marker = "CORAAL" if key == "asr-long" else "AMI-Cleaned"
    frame = next(t for t in frames if "Average WER ⬇️" in t["headers"] and marker in t["headers"])
    return speech_scores(frame, "Average WER ⬇️", key, release(config))


def fetch_tts(key="tts-en", config=None):
    # The public Open TTS page fills its English results on load. Read only
    # the score frame from that UI call; no synthesis, voting or media requests.
    if config is None:
        config = json.loads(read(TTS + "/config")[0])
    event = next(x for x in config["dependencies"] if x.get("api_name") == "_apply_deeplink")
    controls = {x["id"]: x for x in config["components"]}
    values = [controls[k]["props"].get("value") for k in event["inputs"]]
    version, _, size, _, languages, datasets, clone, _, category = values
    require(
        version == "latest"
        and languages == ["🇬🇧 English"]
        and clone is False
        and category == "all",
        "changed TTS defaults",
    )
    require(
        isinstance(datasets, list)
        and 2 <= len(datasets) <= 24
        and all(isinstance(s, str) and len(s) <= 64 for s in datasets),
        "TTS datasets",
    )
    endpoint = TTS + "/gradio_api/call/_apply_deeplink"
    if key == "tts-zh":
        languages = ["🇨🇳 Chinese"]
        choices = controls[event["inputs"][4]]["props"]["choices"]
        require(any(item[1] == languages[0] for item in choices), "missing Chinese selector")
    params = ["latest", "", number(size, 1000), 10, languages, datasets, False, [], "all"]
    event_id = json.loads(read(endpoint, payload={"data": params})[0])["event_id"]
    require(re.fullmatch("[a-f0-9]{32}", event_id), "invalid event")
    result = read(endpoint + "/" + event_id)[0]
    event = result.split("event: complete\n", 1)
    require(len(event) == 2, "incomplete score response")
    line = next(x for x in event[1].splitlines() if x.startswith("data: ["))
    cells = json.loads(line[6:])
    frame = cells[4].get("value", cells[4])
    return speech_scores(frame, "Average ER ⬇️", key, release(config), datasets=len(datasets))


def ranking_snapshot(key, board, *, by_name=False):
    """Flat observation. Prefer stable profile ids when both pages have them."""
    use_ids = key in ARENAS and not (by_name or exported(board))
    return {
        "as_of": board["as_of"],
        "edition": board["edition"],
        "source": "archive" if key in ARENAS and not use_ids else "snapshot",
        "rows": (
            [[r["url"].rsplit("/", 1)[1], r["score"]] for r in board["rows"]]
            if use_ids
            else observation_names(board)
        ),
    }


def previous_period(key, board, last):
    # A retry, a newer check time, or a changed price isn't a new ranking.
    # A corrected table on the same date still compares to the original baseline.
    if last.get("datasets") != board.get("datasets"):
        return None
    if last["edition"] != board["edition"]:
        # HF minor versions may change the scoring protocol or corpus. Patch
        # releases preserve it. A new HELM release needs a fresh baseline.
        if (
            key not in LOWER
            or last["edition"].rsplit(".", 1)[0] != board["edition"].rsplit(".", 1)[0]
        ):
            return None
    if last["as_of"] == board["as_of"]:
        return last.get("previous")
    return ranking_snapshot(key, last, by_name=exported(board))


def archive_week(stamp):
    """Group by calendar year, then Monday. Retain the last December release
    even when its week ends in January.
    """
    day = date.fromisoformat(stamp)
    return day.year, day - timedelta(days=day.weekday())


def closed_weeks(last, current, baseline):
    """Retain the last published result per closed calendar week.

    Keep the ongoing and previous calendar years for the annual chart.
    The immediate comparison is already stored in previous, never duplicate it.
    """
    week = archive_week(current["as_of"])
    latest = {}
    for item in [*last.get("past_weeks", []), last.get("previous"), baseline]:
        if item:
            bucket = archive_week(item["as_of"])
            if bucket[0] >= week[0] - 1 and bucket < week:
                latest[bucket] = item
    return [v for v in latest.values() if v != baseline]


def minimum(key):
    if key in ARENAS:
        return 3
    return dims.TASKS[key][2] if key in dims.TASKS else LIMIT


def validate_previous(key, board, old=None):
    """Validate the bounded numeric history, never consume upstream HTML/links."""
    if old is None:
        old = board["previous"]
    require(
        isinstance(old, dict) and set(old) == {"source", "edition", "as_of", "rows"},
        "invalid comparison",
    )
    stamp = old["as_of"]
    require(
        date.fromisoformat(stamp).isoformat() == stamp and stamp < board["as_of"],
        "invalid comparison date",
    )
    archive = old["source"] == "archive"
    require(archive or old["source"] == "snapshot", "unknown comparison source")
    if key in LOWER or key == "helm":
        require(re.fullmatch(VERSION, old["edition"]), "invalid comparison version")
        require(
            tuple(map(int, old["edition"][1:].split(".")))
            <= tuple(map(int, board["edition"][1:].split("."))),
            "reversed comparison version",
        )
    else:
        require(old["edition"] == board["edition"], "wrong comparison metric")
    rows = old["rows"]
    require(
        isinstance(rows, list) and minimum(key) <= len(rows) <= 3000,
        "invalid comparison size",
    )
    seen = set()
    last = None
    for row in rows:
        require(isinstance(row, list) and len(row) == 2, "invalid comparison result")
        name, value = row
        require(
            isinstance(name, str)
            and name
            and name == name.strip()
            and name.isprintable()
            and len(name) <= 180
            and "://" not in name
            and not any(c in name for c in "<>{}"),
            "invalid comparison model",
        )
        if key in ARENAS:
            require(archive or PROFILE.fullmatch(name), "invalid comparison profile")
            require(type(value) is int and value >= 100, "invalid comparison rating")
        # Publisher archives only have names. Ambiguous labels are excluded
        # from movement in the browser, not paired by row order.
        require((archive and key in ARENAS) or name.casefold() not in seen, "duplicate comparison")
        seen.add(name.casefold())
        score = number(value, 4000 if key in ARENAS else 100)
        if last is not None:
            require(last <= score if key in LOWER else last >= score, "unsorted comparison")
        last = score
    require(rows[0][1] != rows[-1][1], "flat comparison")


def exported(board):
    """The export contains only display names and scores, never web profiles or prices."""
    return "arena_export" in board and "cost_unit" not in board


def validate_export(key, board, today):
    evidence = board["arena_export"]
    require(key in arena_export.BOARDS and isinstance(evidence, dict), "unknown score export")
    stamp, checked, url = evidence["as_of"], evidence["checked"], evidence["url"]
    require(isinstance(url, str), "invalid export url")
    path, _, _ = url.rpartition("/")
    rev = path.rpartition("/")[2]
    require(
        date.fromisoformat(stamp).isoformat() == stamp
        and date.fromisoformat(checked).isoformat() == checked
        and board["as_of"] <= stamp <= checked <= today.isoformat(),
        "invalid export dates",
    )
    require(
        evidence == arena_export.publication(key, rev, stamp, checked),
        "wrong export evidence",
    )
    if exported(board):
        require(checked == board["checked"], "inconsistent release")
        if "previous" in board:
            require(board["previous"]["source"] == "archive", "unresolved profile comparison")


def observation_names(board):
    return [[row["name"], row["score"]] for row in board["rows"]]


def archive_record(day, position):
    # A link may distinguish duplicate display names within this publication.
    # This is not a profile id, and must never link two versions across dates.
    return f"export-{day}-{position}"


def apply_export(key, board, rev, published, pairs, today):
    """Reconcile an official publication, keeping votes and publication dates distinct."""
    stamp = today.isoformat()
    prior = board.get("arena_export", {}).get("as_of", board["as_of"])
    require(prior <= published <= stamp, "stale export")
    evidence = arena_export.publication(key, rev, published, stamp)
    existing = observation_names(board)
    if existing == pairs:
        if "breakdown" in board and board["breakdown"]["as_of"] != published:
            board = dict(board)
            del board["breakdown"]
        # E.g. video may be published a day after voting closes. This is
        # still only one observation. Never renew the cost check from scores.
        if exported(board):
            return dict(board, arena_export=evidence, checked=stamp, retained=False)
        return dict(board, arena_export=evidence)

    require(published > prior, "same-day conflict")
    require(len(pairs) * 2 >= len(existing), "unexpected export truncation")
    old = Counter(name.casefold() for name, _ in existing)
    names = Counter(name.casefold() for name, _ in pairs)
    require((names & old).total() * 2 >= len(existing), "unrelated export")
    rows = []
    for pos, (name, score) in enumerate(pairs, 1):
        row = {"name": name, "score": score}
        if names[name.casefold()] > 1:
            row["record"] = archive_record(published, pos)
        rows.append(row)
    result = {
        "edition": board["edition"],
        "as_of": published,
        "checked": stamp,
        "size": len(rows),
        "rows": rows,
        "retained": False,
        "arena_export": evidence,
    }
    # The feed has no profile ids. Resolve the old observation by display
    # name while we still have the page. Never match an ambiguous row.
    baseline = ranking_snapshot(key, board, by_name=True)
    result["previous"] = baseline
    history = closed_weeks(board, result, baseline)
    if history:
        # Resolve a prior closed week only if every profile is known.
        lookup = {r["url"].rsplit("/", 1)[1]: r["name"] for r in board["rows"] if "url" in r}
        for i, point in enumerate(history):
            if point["source"] == "snapshot" and all(k in lookup for k, _ in point["rows"]):
                history[i] = dict(
                    point, source="archive", rows=[[lookup[k], n] for k, n in point["rows"]]
                )
        result["past_weeks"] = history
    return result


def reconcile_exports(boards, today):
    """Only live refresh calls this. Isolate failures, cap requests and share the revision."""
    pending = [key for key in arena_export.BOARDS if boards[key]["retained"]]
    if not pending:
        return
    deadline = time.monotonic() + 40
    try:
        rev = arena_export.revision(deadline)
    except SOURCE_ERRORS as exc:
        print(f"::warning::Arena export index unavailable ({type(exc).__name__})")
        return

    def reconcile(key):
        current = boards[key]
        previous = current.get("arena_export")
        # Avoid redownloading the same verified release several times a day.
        if previous and previous == arena_export.publication(
            key, rev, previous["as_of"], today.isoformat()
        ):
            return dict(current, retained=not exported(current))
        published, rows = arena_export.fetch(key, rev, deadline)
        if published < current.get("arena_export", current)["as_of"]:
            print(f"Arena export {key}: older publication, holding {current['as_of']}")
            return current
        result = apply_export(key, current, rev, published, rows, today)
        validate_board(key, result, today)
        return result

    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {key: pool.submit(reconcile, key) for key in pending}
        for key, job in jobs.items():
            try:
                result = job.result()
            except SOURCE_ERRORS as exc:
                print(f"::warning::Arena export {key} unavailable ({type(exc).__name__})")
                continue
            if result is not boards[key]:
                boards[key] = result
                mode = "scores only" if exported(result) else "matched"
                print(f"Arena export {key}: {len(result['rows'])} {mode} at {rev[:10]}")


def validate_board(key, board, today):
    fields = {"edition", "as_of", "checked", "rows", "retained"}
    if "previous" in board:
        fields.add("previous")
        validate_previous(key, board)
    if "past_weeks" in board:
        fields.add("past_weeks")
        history = board["past_weeks"]
        require(isinstance(history, list) and 1 <= len(history) <= 108, "invalid weekly history")
        require("previous" in board, "missing recent comparison")
        latest = archive_week(board["previous"]["as_of"])
        for point in reversed(history):
            require(isinstance(point, dict), "invalid weekly observation")
            validate_previous(key, board, point)
            week = archive_week(point["as_of"])
            require(week < latest, "duplicate or unsorted week")
            latest = week
    if key in ARENAS:
        fields.add("size")
        if "breakdown" in board:
            fields.add("breakdown")
            arena_dimensions.validate(key, board, today)
        if "arena_export" in board:
            fields.add("arena_export")
            validate_export(key, board, today)
        if not exported(board):
            fields.add("cost_unit")
            require(board["cost_unit"] == cost_unit(key), "wrong cost denominator")
        require(type(board["size"]) is int and 3 <= board["size"] <= 3000, "bad list size")
    if key.startswith("tts-"):
        fields.add("datasets")
        require(
            type(board["datasets"]) is int and 2 <= board["datasets"] <= 24, "TTS dataset count"
        )
    require(set(board) == fields and type(board["retained"]) is bool, "unknown board fields")
    for key_date in ("as_of", "checked"):
        stamp = board[key_date]
        require(date.fromisoformat(stamp).isoformat() == stamp, "noncanonical date")
    require(
        date.fromisoformat(board["as_of"]) <= date.fromisoformat(board["checked"]) <= today,
        "invalid source dates",
    )
    if key in FIXED or key in ARENAS:
        expected = FIXED[key] if key in FIXED else ARENAS[key][1]
        require(board["edition"] == expected, "unknown task")
    else:
        require(re.fullmatch(VERSION, board["edition"]), "unknown version")
    rows = board["rows"]
    require(
        isinstance(rows, list)
        and (len(rows) == board["size"] if key in ARENAS else minimum(key) <= len(rows) <= 3000),
        "incomplete result",
    )
    names = set()
    copies = Counter(row["name"].casefold() for row in rows)
    profiles = set()
    previous = None
    for position, row in enumerate(rows, 1):
        allowed = {"name", "score"}
        if key in dims.LENGTHS:
            allowed.add("facets")
            facets = row.get("facets")
            length = dims.LENGTHS[key]
            require(isinstance(facets, list) and len(facets) == length, "missing dimensions")
            limits = dims.LIMITS.get(key, (100,) * length)
            for index, (value, limit) in enumerate(zip(facets, limits, strict=True)):
                if value is not None:
                    # RewardBench 2 Ties is margin-weighted. The official
                    # data contains negative values. Never clamp them to zero.
                    if key in ("reward", "judge") and index == dims.REWARD.index("Ties") - 1:
                        number(value, limit, minimum=-1)
                    else:
                        number(value, limit)
            if key not in ("mmmu", "mmmu-test"):
                require(any(value is not None for value in facets), "empty dimensions")
            if key in (
                *dims.GEMMA,
                "bert",
                "superb",
                "hear",
                "swe",
                "siglip",
                "imagenet",
                "kinetics",
                "detection",
                "asr-zh",
                "tts-en",
                "tts-zh",
            ):
                require(facets[0] == row["score"], "inconsistent primary score")
        if "license" in row and key in ("mmmu", "mmmu-test", "swe", "tts-en", "tts-zh"):
            allowed.add("license")
            if key in ("mmmu", "mmmu-test"):
                require(row["license"] in ("open_source", "proprietary"), "unknown MMMU access")
            elif key == "swe":
                require(row["license"] in ("open_source", "non_open"), "unknown SWE access")
            else:
                require(
                    re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 ._+-]{0,60}", row["license"]),
                    "invalid license",
                )
        if "size_b" in row and (
            key in LOWER or key in ("mmmu", "mmmu-test", "imagenet", "kinetics", "detection")
        ):
            allowed.add("size_b")
            require(number(row["size_b"], 100000) > 0, "bad size")
        if key in ("mmmu", "mmmu-test"):
            allowed.add("author")
            require(type(row["author"]) is bool, "missing attribution")
        if key == "swe":
            allowed.add("team_checked")
            require(type(row["team_checked"]) is bool, "missing verification flag")
        if exported(board):
            require("url" not in row, "unknown Arena profile")
            if copies[row["name"].casefold()] > 1:
                allowed.add("record")
                expected_id = archive_record(board["as_of"], position)
                require(row.get("record") == expected_id, "ambiguous export row")
        elif key in ARENAS:
            allowed.add("p50_usd")
            if row["p50_usd"] is not None:
                require(number(row["p50_usd"], 100000) > 0, "unpriced sample")
            require(row["url"] not in profiles, "duplicate Arena profile")
            profiles.add(row["url"])
            if copies[row["name"].casefold()] > 1:
                allowed.add("record")
                require(row["record"] == row["url"].rsplit("/", 1)[-1], "ambiguous model")
        if key in ARENAS and not exported(board) and "preliminary" in row:
            allowed.add("preliminary")
            require(row["preliminary"] is True, "invalid status")
        if "card_day" in row:
            allowed.add("card_day")
            require(
                model_access.identifier(row)
                and date.fromisoformat(row["card_day"]) <= today
                and row["card_day"] <= board["checked"],
                "unverified weight reference",
            )
            if "weights" in row:
                model_access.verify_weights(row["weights"])
                allowed.add("weights")
        if "url" in row:
            require(approved_reference(key, row["name"], row["url"]), "unsupported external link")
            allowed.add("url")
        require(set(row) == allowed, "unknown row fields")
        name = row["name"]
        require(
            name
            and name == name.strip()
            and name.isprintable()
            and len(name) <= 120
            and not any(c in name for c in "<>{}")
            and "://" not in name,
            "bad model name",
        )
        identity = row.get("record", name).casefold()
        require(identity not in names, "duplicate model")
        names.add(identity)
        score = number(row["score"], 4000 if key in ARENAS else 100)
        if key in ARENAS:
            require(type(score) is int and score >= 100, "bad Arena score")
        if previous is not None:
            require((previous <= score if key in LOWER else previous >= score), "wrong sort order")
        previous = score
    require(rows[0]["score"] != rows[-1]["score"], "flat scoreboard")
    if key in ARENAS and not exported(board):
        require(any(row["p50_usd"] is not None for row in rows), "blank cost column")


def verify(boards, today):
    require(set(boards) == set(SOURCES), "incomplete source set")
    for key in SOURCES:
        validate_board(key, boards[key], today)


def suite(key, payload, today):
    day, rows = dims.scores(key, payload, today.isoformat())
    for row in rows:
        if model := model_access.google_card(key, row["name"]):
            row["url"] = model_access.HOST + model
    return table(key, rows, day, FIXED[key])


def collect():
    # Reuse each public source response for all its metrics. Each table has
    # its own validation/fallback, even for two columns from the same page.
    sources = {
        "helm": fetch_helm,
        "mmmu": lambda: json.loads(read(MMMU)[0]),
        "swe": lambda: swe_scores(read(SWE)[0]),
        "arc": lambda: read(ARC)[0],
        "asr": lambda: json.loads(read(ASR + "/config")[0]),
        "tts": lambda: json.loads(read(TTS + "/config")[0]),
        **{
            "suite:" + src: (lambda k=src: read(dims.ENDPOINTS[k], binary=k in ("facts", "superb")))
            for src in dims.ENDPOINTS
        },
        **{name: (lambda k=name: arena_scores(read(arena_url(k))[0], k)) for name in ARENAS},
    }
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = {name: pool.submit(fetch) for name, fetch in sources.items()}
        for key in SOURCES:
            if key in ("mmmu", "mmmu-test"):
                yield key, lambda name=key: mmmu_scores(jobs["mmmu"].result(), name)
            elif key.startswith("asr-"):
                yield key, lambda name=key: asr_scores(jobs["asr"].result(), name)
            elif key.startswith("tts-"):
                yield key, lambda name=key: fetch_tts(name, jobs["tts"].result())
            elif key in ("arc2", "arc3"):
                yield key, lambda name=key: arc_scores(jobs["arc"].result(), name)
            elif key in dims.TASKS:
                yield (
                    key,
                    lambda name=key: suite(
                        name,
                        jobs["suite:" + dims.TASKS[name][0]].result(),
                        datetime.now(UTC).date(),
                    ),
                )
            else:
                yield key, jobs[key].result


def measurements(board):
    # Re-verifying a weight card or discovering a new documentation URL does
    # not constitute another benchmark observation.
    return [(r["name"], r["score"], r.get("facets")) for r in board["rows"]]


def refresh(previous, today, sources):
    result = {}
    for key, fetch in sources:
        try:
            board = dict(fetch(), checked=today.isoformat(), retained=False)
            # Only our last validated snapshot can supply a comparison.
            board.pop("previous", None)
            board.pop("past_weeks", None)
            if (
                key in dims.OBSERVED
                and key in previous
                and measurements(board) == measurements(previous[key])
            ):
                board["as_of"] = previous[key]["as_of"]
            validate_board(key, board, today)
            if key in previous:
                last = previous[key]
                require(board["as_of"] >= last["as_of"], "older upstream snapshot")
                require(len(board["rows"]) * 2 >= len(last["rows"]), "unexpected source truncation")
                if key in LOWER or key == "helm":

                    def release_number(data):
                        return tuple(map(int, data["edition"][1:].split(".")))

                    require(release_number(board) >= release_number(last), "older upstream version")
                baseline = previous_period(key, board, last)
                if baseline is not None:
                    board["previous"] = baseline
                    history = closed_weeks(last, board, baseline)
                    if history:
                        board["past_weeks"] = history
            print(
                f"Model board {key}: {len(board['rows'])} rows {board['edition']} {board['as_of']}"
            )
        except SOURCE_ERRORS as exc:
            # No upstream text, cookies, headers or markup enter CI logs or output.
            if key not in previous:
                raise ValueError(f"Missing initial trusted snapshot for {key}") from exc
            board = dict(previous[key], retained=True)
            reason = f"HTTP {exc.status}" if isinstance(exc, SourceStatus) else type(exc).__name__
            print(f"::warning::{key} retained from {board['checked']} ({reason})")
        result[key] = board
    verify(result, today)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument(
        "--refresh", action="store_true", help="Fetch only official public leaderboards."
    )
    options.add_argument("--check", action="store_true", help="Check the committed copy offline.")
    args = parser.parse_args()
    today = datetime.now(UTC).date()
    boards = {}
    if FILE.exists() or args.check:
        boards = json.loads(FILE.read_bytes())
        verify(boards, today)
    if args.refresh:
        result = refresh(boards, today, collect())
        reconcile_exports(result, today)
        arena_dimensions.refresh(result, boards, today)
        model_access.lookup(result, boards, today, read)
        verify(result, today)
        if result != boards:
            temp = FILE.with_suffix(".tmp")
            temp.write_text(
                json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                encoding="utf-8",
            )
            temp.replace(FILE)
    else:
        print(f"{len(boards)} boards, {sum(len(b['rows']) for b in boards.values())} results.")


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        AttributeError,
        OverflowError,
        OSError,
    ) as e:
        sys.exit(f"Model benchmark validation failed ({type(e).__name__}).")
