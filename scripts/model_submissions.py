"""Review public model requests during the regular, read-only catalogue refresh."""

from __future__ import annotations

import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from pathlib import Path

from scripts.model_access import verify_weights, weight_card
from scripts.model_benchmarks import SOURCE_ERRORS, SourceStatus, read, require

SHEET = "Reviewed"
ISSUES = "https://api.github.com/repos/g5n-dev/ai-stack/issues"
HUB = "https://huggingface.co/api/models/"
FIELDS = (
    "author",
    "private",
    "sha",
    "pipeline_tag",
    "createdAt",
    "disabled",
    "gated",
    "safetensors",
    "siblings",
    "tags",
)
OWNER_ID = 25024102  # g5n-dev. Never rely on the editable display name.
MODEL = re.compile(r"[a-zA-Z0-9_][a-zA-Z0-9_-]{0,58}/[a-zA-Z0-9_][a-zA-Z0-9_.-]{0,95}")
COMMAND = re.compile(r"/approve-model ([^@\s]+)@([a-f0-9]{24})")
MAX_REQUESTS = 80


def valid(model):
    return (
        isinstance(model, str)
        and MODEL.fullmatch(model)
        and not model.endswith((".", "-"))
        and ".." not in model
        and "--" not in model
    )


def issue_model(issue):
    """Only accept an unambiguous GitHub Issue Forms field, never an arbitrary URL."""
    title, body = issue.get("title"), issue.get("body")
    if (
        issue.get("state") != "open"
        or "pull_request" in issue
        or not isinstance(title, str)
        or not title.startswith("[模型收录]")
        or not isinstance(body, str)
    ):
        return None
    sections = re.split(r"(?m)^### ([^\n]+)\n", body.replace("\r\n", "\n"))
    fields = list(zip(sections[1::2], sections[2::2], strict=True))
    models = [value.strip() for label, value in fields if label == "模型 ID"]
    proof = [value.strip() for label, value in fields if label == "发布方证明"]
    if (
        len(models) != 1
        or len(proof) != 1
        or not re.fullmatch(r"https://[^\s<>]{3,2048}", proof[0])
    ):
        return None
    model = models[0].removeprefix("https://huggingface.co/")
    return model if valid(model) else None


def positive(value):
    return type(value) is int and 0 < value < 2**53


def intake(get):
    pending = {}
    for page in range(1, 4):
        url = f"{ISSUES}?state=open&sort=created&direction=asc&per_page=100&page={page}"
        issues = get(url)
        require(isinstance(issues, list) and len(issues) <= 100, "unexpected issue response")
        for issue in issues:
            model = issue_model(issue)
            if not model:
                continue
            n = issue["number"]
            require(
                positive(n) and n not in pending and issue["url"] == f"{ISSUES}/{n}",
                "unexpected application origin",
            )
            require(type(issue["comments"]) is int and issue["comments"] >= 0, "bad comment count")
            pending[n] = (model, issue["comments"])
            require(len(pending) <= MAX_REQUESTS, "submission review limit")
        if len(issues) < 100:
            return pending
    raise ValueError("incomplete issues listing")


def approval(n, model, count, get):
    if not count:
        return None
    require(count <= 100, "oversized discussion")
    address = f"{ISSUES}/{n}"
    comments = get(address + "/comments?per_page=100")
    require(isinstance(comments, list) and len(comments) == count, "incomplete discussion")
    decision = None
    for row in sorted(comments, key=lambda record: record["id"]):
        require(row["issue_url"] == address and positive(row["id"]), "comment origin")
        if (row.get("user") or {}).get("id") != OWNER_ID:
            continue
        body = (row.get("body") or "").strip()
        grant = COMMAND.fullmatch(body)
        if grant:
            decision = (row["id"], grant[2]) if grant[1] == model else None
        elif body == "/revoke-model":
            decision = None
    return decision


def card(model, get):
    require(valid(model), "invalid model identifier")
    # Never send Issue text, credentials, arbitrary links or a redirect to a third party.
    data = get(HUB + model + "?" + "&".join("expand%5B%5D=" + field for field in FIELDS))
    if (
        data.get("private") is not False
        or data.get("disabled") is not False
        or data.get("id") != model
        or data.get("author") != model.split("/")[0]
    ):
        return None
    item = {
        "id": model,
        "repository": data["_id"],
        "revision": data["sha"],
        "created": datetime.fromisoformat(data["createdAt"]).date().isoformat(),
    }
    weights = weight_card(data)
    if weights:
        item["weights"] = weights
    if data.get("pipeline_tag"):
        item["task"] = data["pipeline_tag"]
    return item


def validate_item(row, today):
    fields = {"id", "issue", "approval", "repository", "revision", "created", "checked", "retained"}
    require(
        isinstance(row, dict) and fields <= set(row) <= fields | {"task", "weights"},
        "invalid application fields",
    )
    require(
        valid(row["id"]) and positive(row["issue"]) and positive(row["approval"]),
        "bad request identifier",
    )
    require(
        re.fullmatch("[a-f0-9]{24}", row["repository"])
        and re.fullmatch("[a-f0-9]{40}", row["revision"]),
        "invalid public revision",
    )
    if "weights" in row:
        verify_weights(row["weights"])
        require(row["revision"] == row["weights"][2], "mismatched revision")
    if "task" in row:
        require(re.fullmatch("[a-z][a-z0-9-]{0,70}", row["task"]), "invalid task")
    require(type(row["retained"]) is bool, "bad retention flag")
    created, checked = (date.fromisoformat(row[key]) for key in ("created", "checked"))
    require(
        created.isoformat() == row["created"]
        and checked.isoformat() == row["checked"]
        and created <= checked <= today,
        "invalid review date",
    )


def validate(sheet, today, existing):
    require(
        set(sheet) == {"items"}
        and isinstance(sheet["items"], list)
        and 0 < len(sheet["items"]) <= MAX_REQUESTS,
        "bad request sheet",
    )
    seen = set()
    for row in sheet["items"]:
        validate_item(row, today)
        require(
            row["id"] not in existing and row["id"] not in seen and row["issue"] not in seen,
            "duplicate submission",
        )
        seen.update([row["id"], row["issue"]])


def notification(lines):
    """Show fixed-format receipts only in Actions. No comments, tokens or raw Issue text."""
    if not lines or not os.getenv("GITHUB_STEP_SUMMARY"):
        return
    summary = Path(os.environ["GITHUB_STEP_SUMMARY"])
    with summary.open("a", encoding="utf-8") as output:
        print(
            "### 模型收录核验\n\n请核实官网与发布方归属，再由仓库所有者在对应申请下单独评论。\n",
            file=output,
        )
        for n, status in sorted(lines):
            print(
                f"- [申请 #{n}](https://github.com/g5n-dev/ai-stack/issues/{n}) · {status}",
                file=output,
            )


def refresh(previous, existing, today, get=None):
    """Preflight unapproved requests, track approved repositories, forget withdrawn ones."""
    deadline = time.monotonic() + 90
    if get is None:

        def get(url):
            require(time.monotonic() < deadline, "submission refresh budget")
            return json.loads(read(url)[0])

    old = {r["issue"]: r for r in previous.get("items", []) if r["id"] not in existing}
    try:
        pending = intake(get)
    except SOURCE_ERRORS as exc:
        print(f"::warning::Model request list unavailable ({type(exc).__name__})")
        return [dict(r, retained=True) for r in old.values()]

    def review(n):
        model, count = pending[n]
        if model in existing:
            return None, "已通过发布方目录收录"
        last = old.get(n)
        if last and last["id"] != model:
            last = None
        try:
            grant = approval(n, model, count, get)
            if last and grant != (last["approval"], last["repository"]):
                last = None
            try:
                item = card(model, get)
            except SourceStatus as exc:
                if exc.status in (301, 302, 307, 308, 401, 403, 404, 410):
                    return None, "模型已迁移或未公开"
                raise
            if not item:
                return None, "发布方或公开状态不符"
            repo = item["repository"]
            if not grant or grant[1] != repo:
                require(re.fullmatch("[a-f0-9]{24}", repo), "invalid repository")
                return None, f"待核对 · `/approve-model {model}@{repo}`"
            row = dict(
                item,
                issue=n,
                approval=grant[0],
                checked=today.isoformat(),
                retained=False,
            )
            validate_item(row, today)
            return row, "通过 · 跟踪已核验的发布方仓库"
        except SOURCE_ERRORS as exc:
            print(f"::warning::Request #{n} unavailable ({type(exc).__name__})")
            if last:
                return dict(last, retained=True), "暂时沿用上次核验结果"
            return None, "暂未取得可核验数据"

    results = {}
    lines = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        for n, (row, status) in zip(pending, pool.map(review, pending), strict=True):
            if row is not None:
                results.setdefault(row["id"], row)
            lines.append((n, status))
    notification(lines)
    print(f"Model requests: {len(pending)} applications, {len(results)} tracked")
    return [results[k] for k in sorted(results)]
