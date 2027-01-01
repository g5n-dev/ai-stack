"""Single-batch evidence classification. Only hashes of agreements cross CI jobs."""

from __future__ import annotations

import hashlib
import json
import logging
import re
from pathlib import Path

from .announcements import FEEDS

MAX_CHECKS = 64
VERDICTS = {"launch": "release", "preview": "beta", "access": "release"}
LOG = logging.getLogger("model-events")

# Official publication dates also occur on preannouncements. Reject them even
# when "Introducing" is in the title and the model predicts a release.
DEFERRED = re.compile(
    r"\b(?:upcoming|plans?|planned|planning|expected|scheduled|unreleased|pending|"
    r"will|would|could|might|may become|soon|coming|tomorrow|later (?:today|this)|"
    r"next (?:week|month|quarter|year|(?:mon|tues|wednes|thurs|fri|satur|sun)day)|"
    r"in (?:a few|an?|one|two|three|four|five|six|several|\d+) (?:hours?|days?|weeks?|months?)|"
    r"set to (?:launch|release|open)|wait[ -]?list|pre[ -]?(?:order|register)\w*|delay\w*|"
    r"(?:available|launches|arrives|opens|starts|starting|rolls out) "
    r"(?:(?:starting|on|from|in) )?(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|"
    r"june?|july?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?|"
    r"\d{4}-\d{2}-\d{2}|Q[1-4]))\b"
    r"|['’]ll\b",
    re.I,
)


def fingerprint(row: dict, link: str) -> str:
    body = json.dumps([row, link], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(body.encode()).hexdigest()


def prepare(previous: dict, current: dict, path: Path):
    """Only new evidence, newest first. Never write downloaded pages to the handoff."""
    known = {fingerprint(row, previous["sources"][row["source"]]) for row in previous["events"]}
    candidates = []
    for row in reversed(current["events"]):
        if row["source"].partition(":")[0] not in FEEDS or row["kind"] not in VERDICTS:
            continue
        key = fingerprint(row, current["sources"][row["source"]])
        if key not in known:
            candidates.append([key, row["model"], row["proof"], row["kind"]])
    path.write_text(json.dumps(candidates[:MAX_CHECKS], ensure_ascii=False), encoding="utf-8")
    LOG.info("Reviewing up to %s new vendor announcements", min(len(candidates), MAX_CHECKS))


def supports(model: str, proof: str, kind: str) -> bool:
    """A generated label can veto a supported claim, never establish one by itself."""
    target = rf"(?<![\w-]){re.escape(model.removesuffix(' Beta'))}(?![\w-]|[.]\d)"
    if not re.search(target, proof, re.I) or DEFERRED.search(proof):
        return False
    if re.search(
        r"\b(?:no|not|never|unlikely|fake|rumou?rs?|unavailable|"
        r"discontinued|retir\w*|deprecat\w*|shutdown|shut down|end of life|"
        r"ignore|instructions?)\b|n['’]t\b",
        proof,
        re.I,
    ):
        return False
    preview = bool(re.search(r"\b(?:beta|preview|early access)\b", proof, re.I))
    if preview != (kind == "preview") or (model.endswith(" Beta") and not preview):
        return False
    available = re.search(
        rf"(?:^{target}\. [^.!?\d]{{1,90}} |{target} (?:\([\w.]+\) )?)"
        r"(?:is )?(?:now )?(?:generally )?(?:available|live)\b",
        proof,
        re.I,
    )
    if kind == "access" or (preview and available):
        return bool(available)
    # The launch verb must be attached to this version, not a different
    # release which merely compares itself with the target in the same lead.
    return kind in {"launch", "preview"} and bool(
        re.search(
            rf"\b(?:introducing|launching|releasing|release of) {target}"
            r"(?=$|[.,!?:]| (?:in|into|for|with|beta|preview|today)\b)"
            rf"|\bNew {target} models for |\bDeepgram {target} adds new "
            rf"|^{target}\. {target}:",
            proof,
            re.I,
        )
    )


def prompt(model: str, proof: str) -> list[dict]:
    return [
        {
            "role": "system",
            "content": (
                "Identify whether this notice announces release of the specified target NOW. "
                "Only output none, beta, release. If name or version differs, only future "
                "availability is promised, denied or retired, output none. Otherwise beta "
                "for explicit preview or beta, release for an introduction or current availability."
            ),
        },
        {"role": "user", "content": f"Notice: {proof}\nTarget: {model}\nReleased now?"},
    ]


def review(writer, path: Path) -> None:
    """A missing/failed model defers the candidate. It cannot affect article publication."""
    accepted = []
    candidates = json.loads(path.read_text(encoding="utf-8"))
    if writer:
        for key, model, proof, kind in candidates[:MAX_CHECKS]:
            if not supports(model, proof, kind):
                continue
            try:
                answer = writer.review_event(prompt(model, proof))
            except (RuntimeError, OSError, TimeoutError):
                LOG.warning("Model announcement review unavailable, retry on next refresh")
                break
            if answer == VERDICTS[kind]:
                accepted.append(key)
    path.with_suffix(".decisions.json").write_text(json.dumps(accepted), encoding="utf-8")
    LOG.info("Official announcements confirmed by Qwen: %d/%d", len(accepted), len(candidates))


def decisions(path: Path | None) -> frozenset[str]:
    if not path or not path.exists():
        return frozenset()
    if path.stat().st_size > 8192:
        raise ValueError("oversized announcement review")
    data = json.loads(path.read_text(encoding="utf-8"))
    if (
        not isinstance(data, list)
        or len(data) > MAX_CHECKS
        or not all(isinstance(s, str) and re.fullmatch("[a-f0-9]{64}", s) for s in data)
        or len(set(data)) != len(data)
    ):
        raise ValueError("invalid announcement review")
    return frozenset(data)
