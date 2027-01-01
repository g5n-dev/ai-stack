"""Join versioned Arena sub-tables without changing any score, cost or position."""

from __future__ import annotations

import hashlib
import io
import json
import math
import re
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from urllib.parse import urlsplit

import requests

if __package__:
    from . import arena_export as source
else:
    import arena_export as source

CAPABILITIES = (
    "hard_prompts",
    "instruction_following",
    "math",
    "coding",
    "creative_writing",
    "multi_turn",
    "longer_query",
    "expert",
)
LANGUAGES = (
    "chinese",
    "english",
    "japanese",
    "korean",
    "german",
    "french",
    "spanish",
    "russian",
    "polish",
)
INDUSTRIES = tuple(
    "industry_" + key
    for key in (
        "software_and_it_services",
        "business_and_management_and_financial_operations",
        "medicine_and_healthcare",
        "legal_and_government",
        "writing_and_literature_and_language",
        "entertainment_and_sports_and_media",
        "life_and_physical_and_social_science",
        "mathematical",
    )
)
TEXT = CAPABILITIES + LANGUAGES + INDUSTRIES
VIDEO = ("text_to_video", "image_to_video", "video_edit")
AGENT = ("agent_capability", "agent_task_outcome", "agent_tool_efficiency")
GROUPS = {
    "arena": TEXT,
    "arena-zh": TEXT,
    "vision": (
        "diagram",
        "ocr",
        "entity_recognition",
        "homework",
        "creative_writing_vision",
        "humor",
        "english",
        "chinese",
    ),
    "image": (
        "3d_modeling",
        "art",
        "cartoon",
        "commercial_design",
        "photorealistic",
        "portraits",
        "text_rendering",
    ),
    "image-edit": ("overall", "multi_image_edit", "agentic", "multi_image_edit_agentic"),
    "webdev": ("overall", "webdev-html", "webdev-react"),
}
AXES = {
    **{k: tuple((source.BOARDS[k][0], c) for c in cats) for k, cats in GROUPS.items()},
    **{k: tuple((s, "overall") for s in VIDEO) for k in ("video", "i2v", "video-edit")},
    # Agent Index sub-tables use a separate protocol from the public landing
    # page. We never use them to recalculate the Agent Arena main score.
    "agent": tuple((s, c) for s in AGENT for c in ("chat", "code", "work")),
}
SUBSETS = {s for axes in AXES.values() for s, _ in axes}
REPO = f"https://huggingface.co/datasets/{source.DATASET}"
FILENAME = "latest-00000-of-00001.parquet"
ERRORS = (
    ImportError,
    ValueError,
    TypeError,
    TimeoutError,
    OSError,
    KeyError,
    IndexError,
    OverflowError,
    AttributeError,
    requests.RequestException,
)


def check(test):
    if not test:
        raise ValueError("invalid Arena dimensions")


def checked_download(client, url, size, deadline, cdn=False):
    check(time.monotonic() < deadline)
    with client.get(
        url,
        allow_redirects=False,
        stream=True,
        timeout=(4, 12),
        headers={"User-Agent": "AI-Stack/1.0 (https://ai-stack.site/models/)"},
    ) as res:
        if not cdn and res.status_code in (302, 307):
            location = res.headers["Location"]
            parts = urlsplit(location)
            check(
                parts.scheme == "https"
                and parts.netloc
                in ("us.aws.cdn.hf.co", "eu.aws.cdn.hf.co", "cas-bridge.xethub.hf.co")
                and parts.path.startswith("/xet-bridge-")
            )
            return checked_download(client, location, size, deadline, True)
        check(res.status_code == 200)
        buf = bytearray()
        for chunk in res.iter_content(65536):
            check(time.monotonic() < deadline and len(buf) + len(chunk) <= size)
            buf.extend(chunk)
        check(len(buf) == size)
    return bytes(buf)


def publication(subset, revision, deadline):
    check(subset in SUBSETS and re.fullmatch(r"[a-f0-9]{40}", revision))
    path = f"{subset}/{FILENAME}"
    with source.session() as client:
        index, _ = source.read_json(
            client, f"{source.CATALOG}/tree/{revision}/{subset}", {}, deadline
        )
        (meta,) = [item for item in index if item["path"] == path]
        size = meta["size"]
        check(0 < size == meta["lfs"]["size"] <= 4 * 1024 * 1024)
        url = f"{REPO}/resolve/{revision}/{path}"
        raw = checked_download(client, url, size, deadline)
        check(hashlib.sha256(raw).hexdigest() == meta["lfs"]["oid"])
    return extract(raw, subset)


def extract(raw, subset):
    import pyarrow.parquet as pq

    table = pq.ParquetFile(
        io.BytesIO(raw), thrift_string_size_limit=2**20, thrift_container_size_limit=5000
    )
    meta = table.metadata
    check(
        3 <= meta.num_rows <= 50000
        and meta.num_columns <= 40
        and sum(meta.row_group(i).total_byte_size for i in range(meta.num_row_groups))
        < 32 * 1024 * 1024
    )
    field = "index_score" if subset in AGENT else "rating"
    columns = [
        "model_name",
        "organization",
        "license",
        "leaderboard_publish_date",
        "category",
        "rank",
        field,
    ]
    data = table.read(columns=columns, use_threads=False)
    check(data.column_names == columns)
    categories = {}
    for row in data.to_pylist():
        key = row["category"]
        model = row["model_name"]
        stamp = row["leaderboard_publish_date"]
        value = row[field]
        check(isinstance(model, str) and date.fromisoformat(stamp).isoformat() == stamp)
        check(type(value) in (float, int) and math.isfinite(value) and 100 <= value <= 4000)
        rows = categories.setdefault(key, [])
        score = math.floor(value + 0.5)
        check(
            type(row["rank"]) is int
            and row["rank"] == len(rows) + 1
            and (not rows or (score <= rows[-1][1] and stamp == rows[0][2]))
        )
        rows.append((model, score, stamp, row["organization"], row["license"]))
    return categories


def basis(board):
    return hashlib.sha256(
        json.dumps(
            [[r["name"], r["score"]] for r in board["rows"]],
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode()
    ).hexdigest()


def attach(key, board, revision, tables):
    subset, category = source.BOARDS.get(key, ("agent_capability", "overall"))
    primary = tables[subset][category]
    stamp = primary[0][2]
    rows = board["rows"]
    if key == "agent":
        check(stamp == board["as_of"])
    else:
        check([(r["name"], r["score"]) for r in rows] == [(r[0], r[1]) for r in primary])
        check(stamp == board.get("arena_export", board)["as_of"])

    def index(series):
        seen = Counter(row[0] for row in series)
        return {r[0]: r for r in series if seen[r[0]] == 1 and r[2] == stamp}

    base = index(primary)
    axes = [index(tables[s][c]) for s, c in AXES[key]]
    counts = Counter(item["name"] for item in rows)
    output = []
    for row in rows:
        name = row["name"]
        same = base.get(name)
        # Duplicated configurations in either roster never inherit someone
        # else's language, license or task performance.
        if not same or counts[name] > 1:
            output.append(None)
            continue
        org, license_name = same[3:]
        values = [axis[name][1] if name in axis and axis[name][3] == org else None for axis in axes]
        output.append([org, license_name, *values])
    return {"revision": revision, "as_of": stamp, "basis": basis(board), "rows": output}


def validate(key, board, today):
    profile = board["breakdown"]
    check(set(profile) == {"revision", "as_of", "basis", "rows"})
    check(re.fullmatch(r"[a-f0-9]{40}", profile["revision"]) and profile["basis"] == basis(board))
    check(
        profile["as_of"] == board.get("arena_export", board)["as_of"]
        and date.fromisoformat(profile["as_of"]) <= today
    )
    rows = profile["rows"]
    check(isinstance(rows, list) and len(rows) == len(board["rows"]))
    check(sum(item is not None for item in rows) * 2 >= len(rows))
    for entry in rows:
        if entry is None:
            continue
        check(isinstance(entry, list) and len(entry) == 2 + len(AXES[key]))
        for value in entry[:2]:
            check(
                value is None
                or (
                    isinstance(value, str)
                    and value.isprintable()
                    and len(value) <= 100
                    and not set("<>{}").intersection(value)
                    and "://" not in value
                )
            )
        check(
            all(
                value is None or (type(value) is int and 100 <= value <= 4000)
                for value in entry[2:]
            )
        )


def dated_board(key, board, revision, tables, today):
    """Arena can publish the video data a day after the vote closes.

    Record that publication only when every name, score and position agrees.
    Neither the date of the vote nor the price verification changes here.
    """
    if key not in source.BOARDS or "cost_unit" not in board:
        return board
    subset, category = source.BOARDS[key]
    primary = tables[subset][category]
    published = primary[0][2]
    if subset in VIDEO and published != board["as_of"]:
        check(
            date.fromisoformat(published) == date.fromisoformat(board["as_of"]) + timedelta(days=1)
        )
    else:
        check(published == board["as_of"])
    check(board.get("arena_export", board)["as_of"] <= published <= today.isoformat())
    check([(r["name"], r["score"]) for r in board["rows"]] == [(r[0], r[1]) for r in primary])
    evidence = source.publication(key, revision, published, today.isoformat())
    return dict(board, arena_export=evidence)


def refresh(boards, previous, today):
    """Cache by exact model roster and revision. No sub-table can replace the primary ranking."""
    for key in AXES:
        prior = previous.get(key, {})
        old = prior.get("breakdown")
        current = boards[key]
        # A successful load of the web page renews costs, but does not undo
        # the matching signed-off publication that supplied the dimensions.
        if (
            old
            and "arena_export" in prior
            and "arena_export" not in current
            and "cost_unit" in current
            and current["as_of"] == prior["as_of"]
            and old["basis"] == basis(current)
        ):
            current["arena_export"] = prior["arena_export"]
        if (
            old
            and old["basis"] == basis(boards[key])
            and old["as_of"] == boards[key].get("arena_export", boards[key])["as_of"]
        ):
            boards[key]["breakdown"] = old
        else:
            boards[key].pop("breakdown", None)
    deadline = time.monotonic() + 75
    try:
        rev = source.revision(deadline)
    except ERRORS as exc:
        print(f"::warning::Arena comparison release unavailable ({type(exc).__name__})")
        return
    wanted = {
        k: axes for k, axes in AXES.items() if boards[k].get("breakdown", {}).get("revision") != rev
    }
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {
            s: pool.submit(publication, s, rev, deadline)
            for s in sorted({s for axes in wanted.values() for s, _ in axes})
        }
        for key, axes in wanted.items():
            try:
                data = {s: jobs[s].result() for s in {a[0] for a in axes}}
                board = dated_board(key, boards[key], rev, data, today)
                profile = attach(key, board, rev, data)
                result = dict(board, breakdown=profile)
                validate(key, result, today)
                boards[key] = result
                print(f"Arena {key}: {len(axes)} dimensions at {rev[:10]}")
            except ERRORS as exc:
                print(f"::warning::Arena {key} dimensions unavailable ({type(exc).__name__})")
