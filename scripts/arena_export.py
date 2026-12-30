"""Read only the publisher's public, ranked Arena export. Never supplies prices or profile ids."""

from __future__ import annotations

import json
import math
import re
import time
from datetime import date

import requests

# These categories were matched to published results and the historical seed.
# Agent Arena has a different metric and roster in the export. Do not mix them.
BOARDS = {
    "arena": ("text_style_control", "overall"),
    "arena-zh": ("text_style_control", "chinese"),
    "vision": ("vision_style_control", "overall"),
    "webdev": ("webdev", "overall"),
    "image": ("text_to_image", "overall"),
    "image-edit": ("image_edit", "overall"),
    "video": ("text_to_video", "overall"),
    "i2v": ("image_to_video", "overall"),
    "video-edit": ("video_edit", "overall"),
}
DATASET = "lmarena-ai/leaderboard-dataset"
FILTER = "https://datasets-server.huggingface.co/filter"
CATALOG = "https://huggingface.co/api/datasets/" + DATASET
PAGE = 100


def check(condition):
    if not condition:
        raise ValueError("Incomplete or inconsistent Arena export")


def _request(client, url, params, deadline):
    if time.monotonic() >= deadline:
        raise TimeoutError()
    with client.get(
        url,
        params=params,
        timeout=(3, 8),
        stream=True,
        allow_redirects=False,
        headers={"User-Agent": "AI-Stack/1.0 public rankings (+https://ai-stack.site/models/)"},
    ) as response:
        check(response.status_code == 200)
        body = bytearray()
        for chunk in response.iter_content(32768):
            if time.monotonic() >= deadline:
                raise TimeoutError()
            check(len(body) + len(chunk) <= 256 * 1024)
            body.extend(chunk)
        return json.loads(body), response.headers.get("X-Revision")


def read_json(client, url, params, deadline):
    try:
        return _request(client, url, params, deadline)
    except requests.Timeout:
        # A cold public filter can briefly time out. Retry a read at most
        # once and never turn a non-200 or an invalid page into a retry.
        if deadline - time.monotonic() < 12:
            raise
        return _request(client, url, params, deadline)


def session():
    client = requests.Session()
    client.auth = lambda request: request  # Do not send .netrc credentials.
    return client


def revision(deadline):
    with session() as client:
        record, _ = read_json(client, CATALOG, {}, deadline)
    check(record["id"] == DATASET and re.fullmatch("[a-f0-9]{40}", record["sha"]))
    return record["sha"]


def publication(key, rev, day, checked):
    subset, _ = BOARDS[key]
    check(re.fullmatch("[a-f0-9]{40}", rev))
    return {
        "as_of": day,
        "checked": checked,
        "url": f"https://huggingface.co/datasets/{DATASET}/tree/{rev}/{subset}",
    }


def fetch(key, rev, deadline):
    """Accept one complete, ordered release from a single known dataset revision."""
    subset, category = BOARDS[key]
    params = {
        "dataset": DATASET,
        "config": subset,
        "split": "latest",
        "where": f"\"category\"='{category}'",
        "length": PAGE,
    }
    scores = []
    stamp = total = first = None
    with session() as client:
        while total is None or len(scores) < total:
            params["offset"] = len(scores)
            data, version = read_json(client, FILTER, params, deadline)
            check(version == rev and data["partial"] is False)
            count = data["num_rows_total"]
            check(type(count) is int and 3 <= count <= 3000)
            if total is None:
                total = count
            page = data["rows"]
            check(
                count == total
                and data["num_rows_per_page"] == PAGE
                and isinstance(page, list)
                and len(page) == min(total - len(scores), PAGE)
            )
            for item in page:
                row = item["row"]
                name, rating, rank = row["model_name"], row["rating"], row["rank"]
                idx = item["row_idx"]
                check(type(idx) is int and idx >= 0)
                if not scores:
                    stamp = row["leaderboard_publish_date"]
                    check(date.fromisoformat(stamp).isoformat() == stamp)
                    first = idx
                check(
                    idx == first + len(scores)
                    and item["truncated_cells"] == []
                    and row["category"] == category
                    and row["leaderboard_publish_date"] == stamp
                    and type(rank) is int
                    and rank == len(scores) + 1
                    and isinstance(name, str)
                    and type(rating) in (int, float)
                    and math.isfinite(rating)
                    and 100 <= rating <= 4000
                )
                score = math.floor(rating + 0.5)
                check(not scores or score <= scores[-1][1])
                scores.append([name, score])
    return stamp, scores
