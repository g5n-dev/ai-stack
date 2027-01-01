"""Read the named fields of official comparison tables. No upstream markup in the release."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import subprocess
from datetime import date
from email.utils import parsedate_to_datetime

from bs4 import BeautifulSoup

ENDPOINTS = {
    "bert": "https://raw.githubusercontent.com/google-research/bert/master/README.md",
    "cmteb": "https://raw.githubusercontent.com/FlagOpen/FlagEmbedding/master/research/C_MTEB/README.md",
    "hear": "https://hearbenchmark.com/leaderboard.csv",
    "superb": "https://arxiv.org/pdf/2105.01051v4",
    "vbench": "https://vchitect-vbench-leaderboard.hf.space/config",
    "reward": "https://allenai-reward-bench.hf.space/config",
    "vision": "https://docs.pytorch.org/vision/stable/models.html",
    "gemma4": "https://gemma.ai/models/gemma-4/model-card/",
    "gemma3": "https://gemma.ai/models/gemma-3/",
    "siglip": "https://raw.githubusercontent.com/google-research/big_vision/main/big_vision/configs/proj/image_text/README_siglip2.md",
    "facts": "https://storage.googleapis.com/deepmind-media/FACTS/FACTS_benchmark_suite_paper.pdf",
}
# Endpoint, edition and minimum complete population. Some model cards
# intentionally cover a small set of sizes, not an open competition.
TASKS = {
    "bert": ("bert", "Google BERT · GLUE", 4),
    "cmteb": ("cmteb", "C-MTEB Classification", 12),
    "hear": ("hear", "HEAR · Speech Commands", 30),
    "superb": ("superb", "SUPERB Table 2", 15),
    "gemma4": ("gemma4", "Gemma 4", 6),
    "gemma3": ("gemma3", "Gemma 3 IT", 4),
    "siglip": ("siglip", "SigLIP 2", 15),
    "facts": ("facts", "FACTS Table 1", 15),
    "vbench": ("vbench", "VBench", 60),
    "vbench2": ("vbench", "VBench 2.0", 10),
    "vbench-i2v": ("vbench", "VBench I2V", 18),
    "vbench-long": ("vbench", "VBench Long", 40),
    "reward": ("reward", "RewardBench 2", 50),
    "judge": ("reward", "RewardBench 2 Generative", 14),
    "imagenet": ("vision", "ImageNet-1K", 100),
    "kinetics": ("vision", "Kinetics-400", 10),
    "detection": ("vision", "COCO Box", 9),
}
# Accompany an observation with comparable *published* sub-scores. The order
# of the source table may change. Match the column headings, never their indices.
VIDEO = {
    "vbench": (
        "Total Score",
        "subject consistency",
        "background consistency",
        "motion smoothness",
        "dynamic degree",
        "aesthetic quality",
        "imaging quality",
        "overall consistency",
    ),
    "vbench2": (
        "Total Score",
        "Creativity Score",
        "Commonsense Score",
        "Controllability Score",
        "Human Fidelity Score",
        "Physics Score",
    ),
    "vbench-i2v": (
        "Total Score",
        "Video-Text Camera Motion",
        "Video-Image Subject Consistency",
        "Video-Image Background Consistency",
        "Motion Smoothness",
        "Dynamic Degree",
        "Imaging Quality",
    ),
}
VIDEO["vbench-long"] = VIDEO["vbench"]
VIDEO_TABS = {
    "vbench": "VBench 1.0",
    "vbench2": "VBench 2.0",
    "vbench-long": "VBench-Long",
    "vbench-i2v": "VBench-I2V",
}
REWARD = ("Score", "Factuality", "Precise IF", "Math", "Safety", "Focus", "Ties")
GEMMA = {
    "gemma4": (
        "MMLU Pro",
        "AIME 2026 no tools",
        "LiveCodeBench v6",
        "GPQA Diamond",
        "BigBench Extra Hard",
        "MMMLU",
        "MMMU Pro",
        "MATH-Vision",
    ),
    "gemma3": (
        "MMLU (Pro)",
        "LiveCodeBench",
        "Bird-SQL (dev)",
        "Math",
        "HiddenMath",
        "MBPP",
        "HumanEval",
        "GSM8K",
    ),
}
SPEECH = {
    "asr-en": (
        "AMI-Cleaned",
        "Earnings22-Cleaned-AA-chunked",
        "Gigaspeech-Cleaned",
        "SPGISpeech",
        "URGENT24",
        "Voice Arena Monsoon",
        "Voxpopuli-AA-Cleaned",
        "Private (scripted)",
        "Private (conversational)",
    ),
    "asr-long": ("Earnings21", "Earnings22", "CORAAL"),
    "asr-zh": (
        "🇨🇳 Chinese",
        "🇩🇪 German",
        "🇮🇹 Italian",
        "🇪🇸 Spanish",
        "🇵🇹 Portuguese",
        "🇮🇳 Hindi",
        "🇰🇷 Korean",
        "🇫🇷 French*",
        "🇳🇱 Dutch",
        "🇦🇲 Armenian",
        "🇵🇰 Urdu",
        "🇻🇳 Vietnamese",
        "🇹🇷 Turkish",
        "🇵🇱 Polish",
        "🇳🇵 Nepali",
        "🇵🇭 Filipino",
    ),
    "tts-en": ("Average ER ⬇️", "Average RTFx ⬆️", "UTMOS (en) ⬆️", "# languages"),
    "tts-zh": ("Average ER ⬇️", "Average RTFx ⬆️", "# languages"),
}
BERT = ("SST-2", "MNLI-m", "MNLI-mm", "QNLI(v2)", "RTE", "WNLI")
CMTEB = (
    "TNews",
    "IFlyTek",
    "MultilingualSentiment",
    "JDReview",
    "OnlineShopping",
    "Waimai",
    "AmazonReviewsClassification (zh)",
    "MassiveIntentClassification (zh-CN)",
    "MassiveScenarioClassification (zh-CN)",
)
HEAR = (
    "Speech commands full",
    "Speech commands 5h",
    "CREMA-D",
    "GTZAN Music/Speech",
    "Libricount",
    "VoxLingua107 top 10",
)
ARC = ("ARC-AGI-1", "ARC-AGI-2", "ARC-AGI-3 · Standard", "ARC-AGI-3 · Provider adapter")
HELM = (
    "NarrativeQA - F1",
    "NaturalQuestions (open-book) - F1",
    "NaturalQuestions (closed-book) - F1",
    "OpenbookQA - EM",
    "MMLU - EM",
    "MATH - Equivalent (CoT)",
    "GSM8K - EM",
    "LegalBench - EM",
    "MedQA - EM",
    "WMT 2014 - BLEU-4",
)
MMMU = ("artDesign", "business", "science", "healthMedicine", "humanSocialSci", "techEng")

# A radar may also include a resource axis. The corresponding unit and
# direction must follow the raw dimension (not the ordering of the main task).
LENGTHS = {
    "bert": len(BERT),
    "cmteb": len(CMTEB),
    "hear": len(HEAR),
    "superb": 7,
    "arc2": len(ARC),
    "arc3": len(ARC),
    "helm": len(HELM),
    "swe": 3,
    "mmmu": 4,
    "mmmu-test": len(MMMU),
    **{k: len(v) - 1 for k, v in VIDEO.items()},
    **{k: len(v) for k, v in GEMMA.items()},
    **{k: len(v) for k, v in SPEECH.items()},
    "facts": 4,
    "siglip": 3,
    "reward": 6,
    "judge": 6,
    "imagenet": 4,
    "kinetics": 4,
    "detection": 3,
}
LIMITS = {
    # ASR insertions can take word error rates over 100 percent.
    **{k: (1000,) * len(fields) for k, fields in SPEECH.items() if k.startswith("asr-")},
    "swe": (100, 1000000, 1000000),
    "tts-en": (100, 1000000, 5, 10000),
    "tts-zh": (100, 1000000, 10000),
    "imagenet": (100, 100, 100000, 100000),
    "kinetics": (100, 100, 100000, 100000),
    "detection": (100, 100000, 100000),
}
OBSERVED = {"reward", "judge", "siglip", "cmteb"}


def decimal(value, suffix=""):
    if value in (None, "", "-", "NA", "nan", "N/A", "—"):
        return None
    if not isinstance(value, str) or not re.fullmatch(
        r"\d{1,6}(?:\.\d{1,9})?" + re.escape(suffix), value.strip()
    ):
        raise ValueError("unknown numeric unit")
    return float(value.strip().removesuffix(suffix))


def frames(config):
    return (c["props"]["value"] for c in config["components"] if c["type"] == "dataframe")


def dimensions(row, headers, fields):
    if len(row) != len(headers) or any(headers.count(s) != 1 for s in fields):
        raise ValueError("incomplete sub-score table")
    return [row[headers.index(s)] for s in fields]


def speech_dimensions(key, data, headings):
    fields = SPEECH[key]
    values = dimensions(data, headings, fields)
    return [
        None
        if value in ("NA", "", "—", "-")
        else decimal(value)
        if field == "# languages" and isinstance(value, str)
        else value
        for field, value in zip(fields, values, strict=True)
    ]


def scores(key, payload, today):
    """Return the date, raw ordering and all published numeric units."""
    body, stamp = payload
    if key in VIDEO:
        return video(key, json.loads(body))
    if key in ("reward", "judge"):
        return today, reward(json.loads(body), key)
    if key == "superb":
        return "2021-10-15", superb(body)
    if key == "hear":
        return hear(body)
    if key == "bert":
        return "2020-03-11", classification(body, BERT, "SST-2")
    if key == "cmteb":
        return today, classification(body, CMTEB, "Avg")
    if key == "facts":
        return "2025-12-11", facts(body)
    if key == "siglip":
        return today, siglip(body)
    soup = BeautifulSoup(body, "html.parser")
    day = parsedate_to_datetime(stamp).date().isoformat()
    if key in GEMMA:
        return day, gemma(soup, key)
    return day, torchvision(soup, key)


def video(key, config):
    fields = VIDEO[key]
    # VBench 1.0 and VBench-Long have identical headings. Bind the data
    # frame to its named tab instead of relying on the display order.
    components = {c["id"]: c for c in config["components"]}

    def matching(node, active=False):
        item = components.get(node["id"], {})
        if item.get("type") == "tabitem":
            label = re.sub(r"^[^A-Za-z]+", "", item["props"]["label"]).strip()
            active = label == VIDEO_TABS[key]
        if active and item.get("type") == "dataframe":
            yield item["props"]["value"]
        for child in node.get("children", []):
            yield from matching(child, active)

    (frame,) = matching(config["layout"])
    headers = frame["headers"]
    if headers[0] not in ("Model Name (clickable)", "Model (alphabetical order)"):
        raise ValueError("unexpected VBench layout")
    rows = []
    dates = []
    for entry in frame["data"]:
        if entry[headers.index("Evaluated by")].strip() != "VBench Team":
            continue
        raw = entry[0].strip()
        hit = re.fullmatch(r"\[([^\[\]]+)\]\([^<>]*\)", raw)
        name = (hit[1] if hit else raw).strip()
        values = [decimal(v, "%") for v in dimensions(entry, headers, fields)]
        if values[0] is None:
            continue
        dates.append(date.fromisoformat(entry[headers.index("Date")].strip()).isoformat())
        rows.append(dict(name=name, score=values[0], facets=values[1:]))
    return max(dates), rows


def reward(config, key):
    frame = next(
        t for t in frames(config) if "RBv1" in t["headers"] and "Precise IF" in t["headers"]
    )
    rows = []
    for entry in frame["data"]:
        kind = entry[frame["headers"].index("Model Type")]
        if kind not in ("Generative", "Seq. Classifier", "Custom Classifier"):
            raise ValueError("unknown judge type")
        if (kind == "Generative") != (key == "judge"):
            continue
        mark = BeautifulSoup(entry[frame["headers"].index("Model")], "html.parser")
        name = mark.find("a").get_text(strip=True)
        values = dimensions(entry, frame["headers"], REWARD)
        row = dict(name=name, score=values[0], facets=values[1:])
        # RewardBench marks unverified, independently submitted results with *.
        if "*" in mark.get_text(strip=True):
            continue
        if mark.a.get("href") == "https://huggingface.co/" + name and re.fullmatch(
            r"[\w.-]+/[\w.-]+", name, re.ASCII
        ):
            row["url"] = mark.a["href"]
        rows.append(row)
    return rows


def tables(soup):
    for table in soup.select("table"):
        yield [
            [" ".join(c.stripped_strings) for c in tr.select("th,td")] for tr in table.select("tr")
        ]


def gemma(soup, key):
    fields = GEMMA[key]
    data = next(
        t
        for t in tables(soup)
        if t
        and any(r and r[0] == fields[0] for r in t)
        and (key == "gemma4" or "Gemma 3 IT 1B" in t[0])
    )
    names = data[0][1 if key == "gemma4" else 2 :]
    header = "Gemma 4 " if key == "gemma4" else "Gemma 3 IT "
    if not all(
        s.startswith(header) or (key == "gemma4" and s == "Gemma 3 27B (no think)") for s in names
    ):
        raise ValueError("unknown comparison model")
    marks = {r[0]: r for r in data[1:] if r}
    if any(len(marks[s]) != len(data[0]) for s in fields):
        raise ValueError("incomplete Google model table")
    rows = []
    for i, name in enumerate(names, start=len(data[0]) - len(names)):
        values = [decimal(marks[s][i], "%" if key == "gemma4" else "") for s in fields]
        rows.append(dict(name=name, score=values[0], facets=values))
    return rows


def siglip(body):
    keys = ("Model", "ViT", "Res", "Download", "INet 0-shot", "COCO  T→I", "COCO  I→T")
    raw = [
        [c.strip() for c in line.split("|")[1:-1]]
        for line in body.splitlines()
        if line.startswith("|")
    ]
    if tuple(raw[0]) != keys:
        raise ValueError("unknown SigLIP protocol")
    rows = []
    for model, vit, res, _, a, b, c in raw[2:]:
        if model not in ("SigLIP 2", "SigLIP 2 (NaFlex)"):
            raise ValueError("unexpected encoder")
        name = f"{model} {vit} · {res}" if res != "var." else f"{model} {vit} · 256 tokens"
        rows.append(dict(name=name, score=decimal(a), facets=[decimal(v) for v in (a, b, c)]))
    return rows


def torchvision(soup, key):
    dataset = {"imagenet": "IMAGENET1K", "kinetics": "KINETICS400", "detection": "COCO"}[key]
    metrics = ["Box MAP"] if key == "detection" else ["Acc@1", "Acc@5"]
    headers = ["Weight", *metrics, "Params", "GFLOPS", "Recipe"]
    data = next(
        t for t in tables(soup) if len(t) > 1 and t[0] == headers and "." + dataset + "_" in t[1][0]
    )
    rows = []
    for record in data[1:]:
        name = record[0]
        if "." + dataset + "_" not in name:
            raise ValueError("mixed evaluation datasets")
        values = [decimal(v) for v in record[1 : 1 + len(metrics)]]
        if values[0] is None:
            continue
        size = decimal(record[-3], "M")
        rows.append(
            dict(
                name=name,
                score=values[0],
                size_b=size / 1000,
                facets=[*values, size, decimal(record[-2])],
            )
        )
    return rows


def paper_table(pdf, page, digest):
    # Only pass reviewed paper editions to the text extractor. This is a
    # versioned publication, not a live leaderboard.
    if hashlib.sha256(pdf).hexdigest() != digest:
        raise ValueError("unreviewed paper revision")
    try:
        content = subprocess.run(
            ["pdftotext", "-f", page, "-l", page, "-layout", "-", "-"],
            input=pdf,
            capture_output=True,
            timeout=12,
            check=True,
        ).stdout.decode()
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError("paper table unavailable") from exc
    return content.splitlines()


def facts(pdf):
    lines = paper_table(
        pdf, "2", "f079762c7a3ce79e725e79fa009fa3afd63eb3cbf77f6507c1f9901640752cb7"
    )
    start = next(
        i
        for i, s in enumerate(lines)
        if s.split()
        == ["#", "Model", "FACTS", "Score", "Grounding", "Multimodal", "Parametric", "Search"]
    )
    rows = []
    for i, line in enumerate(lines[start + 1 : start + 16], 1):
        position, rest = line.strip().split(None, 1)
        name, score, *cells = re.split(r"\s{2,}", rest.strip())
        if int(position) != i or len(cells) != 4:
            raise ValueError("unexpected FACTS row")
        rows.append(
            dict(name=name, score=decimal(score), facets=[decimal(s.split("±")[0]) for s in cells])
        )
    return rows


def superb(pdf):
    lines = paper_table(
        pdf, "4", "14df0906b7c31f5b947c95cfcf39e5b6737af385ef5b8283f31e4027caa1d47c"
    )
    start = next(
        i for i, s in enumerate(lines) if s.split()[:6] == ["PR", "KS", "IC", "SID", "ER", "ASR"]
    )
    rows = []
    for line in lines[start + 2 : start + 17]:
        name, *values = line.strip().rsplit(None, 12)
        name = re.sub(r" \[\d+\]$", "", name)
        # Identity, commands, intent, emotion, phonemes, speaker verification and diarization.
        # Preserve the published FBANK baseline (8.5E-4 percent).
        scores = [float(values[i]) for i in (3, 1, 2, 4, 0, 10, 11)]
        rows.append(dict(name=name, score=scores[0], facets=scores))
    if rows[0]["name"] != "FBANK" or rows[-1]["name"] != "HuBERT Large":
        raise ValueError("unexpected SUPERB table")
    return rows


def hear(body):
    data = csv.DictReader(io.StringIO(body))
    if any(data.fieldnames.count(key) != 1 for key in ("Model", "Submission Date", *HEAR)):
        raise ValueError("unrecognized HEAR comparison")
    rows = []
    days = []
    for entry in data:
        day = entry["Submission Date"]
        if day != "HEAR 2021":
            days.append(date.fromisoformat(day).isoformat())
        scores = [round(float(entry[k]) * 100, 5) if entry[k] else None for k in HEAR]
        if scores[0] is not None:
            rows.append(dict(name=entry["Model"].strip(), score=scores[0], facets=scores))
    return max(days), rows


def classification(body, fields, metric):
    lines = body.splitlines()

    def cells(line):
        return [item.strip().replace("**", "") for item in line.strip().strip("|").split("|")]

    start = next(
        i
        for i, s in enumerate(lines)
        if s.startswith("|") and fields[0] in cells(s) and "Model" in cells(s)
    )
    headers = cells(lines[start])
    rows = []
    for line in lines[start + 2 :]:
        if not line.startswith("|"):
            break
        entry = cells(line)
        label = entry[headers.index("Model")]
        match = re.fullmatch(r"\[([^\]]+)\]\(https://huggingface.co/([\w.-]+/[\w.-]+)\)", label)
        name = match[2] if match else label
        if fields == BERT and not name.startswith("BERT-"):
            raise ValueError("unknown BERT model")
        values = dimensions(entry, headers, fields)
        rows.append(
            dict(
                name=name,
                score=decimal(entry[headers.index(metric)]),
                facets=[decimal(v) for v in values],
            )
        )
        if match:
            rows[-1]["url"] = "https://huggingface.co/" + name
    return rows
