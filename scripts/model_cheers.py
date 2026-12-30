"""Read pinned reactions into a Pages snapshot. Only the existing monitor
can provision a new series. No write token enters the build or a browser.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "blog/data/model_cheers.json"
OUTPUT = ROOT / "blog/data/model_cheer_counts.json"
REPO = "g5n-dev/ai-stack"
ISSUE = f"/repos/{REPO}/issues/684"
API = "https://api.github.com"
AUTHOR_ID = 25024102
ACTIONS_ID = 41898282
SAFE_NAME = re.compile(r"(?:OpenAI o|Yi|[A-Za-z]{3,24}|[\u3400-\u9fff]{2,12})\Z")
MARKER = "<!-- ai-stack-cheer:v2:"
MAX_NEW = 3


def comment(name: str) -> str:
    if not SAFE_NAME.fullmatch(name):
        raise ValueError("Unsafe series")
    return (
        f"**{name}**　｜　给这条评论点 ❤️ 支持这个系列。\n\n"
        "[返回 AI Stack 模型榜单](https://ai-stack.site/models/)\n\n"
        f"{MARKER}{name} -->"
    )


def bot_name(row: dict[str, Any]) -> str | None:
    body = row.get("body")
    if not isinstance(body, str) or len(body) > 350 or MARKER not in body:
        return None
    name = body.rsplit(MARKER, 1)[-1].removesuffix(" -->")
    if SAFE_NAME.fullmatch(name) and body == comment(name):
        return name
    return None


def anonymous(endpoint: str) -> list[Any]:
    request = Request(API + endpoint, headers={"Accept": "application/vnd.github+json"})
    with urlopen(request, timeout=6) as response:
        body = response.read(2_000_001)
    if len(body) > 2_000_000:
        raise ValueError("GitHub response too large")
    return json.loads(body)


def collect(registry: dict[str, Any], get: Callable[[str], object] = anonymous) -> dict[str, Any]:
    """Retain integers only. An absent reaction count is unknown, never zero."""
    if registry.get("issue") != 684:
        raise ValueError("Unexpected issue")
    pinned = set(registry["comments"].values())
    known = {label.lower() for label in registry["comments"]}
    extra: dict[str, int] = {}
    counts: dict[str, int] = {}
    seen: set[int] = set()
    for page in range(1, 11):
        path = f"{ISSUE}/comments?per_page=100&sort=created&direction=asc&page={page}"
        rows = get(path)
        if not isinstance(rows, list):
            raise ValueError("Unexpected GitHub response")
        for item in rows:
            if not isinstance(item, dict) or item.get("issue_url") != API + ISSUE:
                continue
            key = item.get("id")
            author = item.get("user")
            if (
                type(key) is not int
                or not 0 < key < 2**53
                or key in seen
                or not isinstance(author, dict)
            ):
                continue
            seen.add(key)
            if key in pinned:
                if author.get("id") != AUTHOR_ID:
                    continue
            else:
                if author.get("id") != ACTIONS_ID:
                    continue
                name = bot_name(item)
                if not name or name.lower() in known:
                    continue
                known.add(name.lower())
                extra[name] = key
            reactions = item.get("reactions")
            hearts = reactions.get("heart") if isinstance(reactions, dict) else None
            if type(hearts) is int and 0 <= hearts < 2**53:
                counts[str(key)] = hearts
        if len(rows) < 100:
            return {"counts": counts, "extra": extra}
    # Never post on the basis of an incomplete or truncated listing.
    raise ValueError("Cheer thread needs review before extending the registry")


def missing(registry: dict[str, Any], snapshot: dict[str, Any], candidates: list[str]) -> list[str]:
    existing = {label.lower() for label in (*registry["comments"], *snapshot["extra"])}
    result = []
    for name in candidates:
        if name.lower() in existing or not SAFE_NAME.fullmatch(name):
            continue
        existing.add(name.lower())
        result.append(name)
    return result


def synchronize(registry: dict[str, Any]) -> None:
    if (
        os.environ.get("GITHUB_ACTIONS") != "true"
        or os.environ.get("GITHUB_WORKFLOW_REF")
        != f"{REPO}/.github/workflows/monitoring.yml@refs/heads/main"
        or os.environ.get("GITHUB_REPOSITORY") != REPO
        or os.environ.get("GITHUB_REF") != "refs/heads/main"
        or os.environ.get("GITHUB_EVENT_NAME") not in {"schedule", "workflow_dispatch"}
    ):
        raise ValueError("Provisioning is limited to this repository's main monitor")
    # Reuse the monitor's REST adapter. It sends JSON via stdin and never
    # echoes the token, user-written comments or the full API response.
    if __package__:
        from .ops_alert import GhCliApi
    else:
        from ops_alert import GhCliApi

    api = GhCliApi()
    snapshot = collect(registry, lambda path: api.request("GET", path))
    result = subprocess.run(
        ["node", str(ROOT / "scripts/find_cheer_series.mjs")],
        check=True,
        timeout=10,
        capture_output=True,
        env={"PATH": os.environ["PATH"]},
    )
    pending = missing(registry, snapshot, json.loads(result.stdout))
    print(f"New series pending: {len(pending)}")
    for name in pending[:MAX_NEW]:
        # A failed or ambiguous write is never blindly retried. The next
        # serialized run starts by checking every existing comment again.
        reply = api.request("POST", ISSUE + "/comments", {"body": comment(name)})
        if (
            not isinstance(reply, dict)
            or reply.get("issue_url") != API + ISSUE
            or not isinstance(reply.get("user"), dict)
            or reply["user"].get("id") != ACTIONS_ID
            or type(reply.get("id")) is not int
            or not 0 < reply["id"] < 2**53
            or bot_name(reply) != name
        ):
            raise ValueError("Unexpected comment receipt")
        print(f"Registered {name} as comment {int(reply['id'])}")


def snapshot_file(registry: dict[str, Any], output: Path = OUTPUT) -> None:
    try:
        snapshot = collect(registry)
    except (OSError, ValueError) as exc:
        print(f"GitHub cheer snapshot unavailable ({type(exc).__name__})", file=sys.stderr)
        return
    print(f"GitHub cheers: {len(snapshot['counts'])} public totals")
    if not snapshot["counts"]:
        return
    snapshot["as_of"] = datetime.now(UTC).isoformat(timespec="seconds")
    temp = output.with_suffix(".tmp")
    temp.write_text(json.dumps(snapshot, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sync", action="store_true", help="Provision on main in the monitor")
    args = parser.parse_args()
    registry = json.loads(REGISTRY.read_bytes())
    if args.sync:
        synchronize(registry)
    else:
        snapshot_file(registry)
