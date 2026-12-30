"""Equal-window, channel-standardized comparisons of canonical event shares."""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping
from datetime import datetime, timedelta
from math import sqrt
from typing import Any

MIN_CHANNEL_EVENTS = 3
MIN_PERIOD_EVENTS = 12


def comparison_basis(
    events: Iterable[Mapping[str, Any]], *, cutoff: datetime, duration: timedelta
) -> dict[str, Any]:
    """Include even untagged events in the population. Count each canonical ID once."""
    start = cutoff - duration
    previous_start = start - duration
    periods: dict[str, dict[str, Any]] = {}
    seen = set()
    for name in ("previous", "current"):
        periods[name] = {
            "total": 0,
            "days": set(),
            "sources": Counter(),
            "topics": defaultdict(Counter),
        }
    for event in events:
        identity = event["event_id"]
        if identity != event["canonical_event_id"] or identity in seen:
            continue
        occurred = datetime.fromisoformat(event["occurred_at"])
        if not previous_start <= occurred <= cutoff:
            continue
        seen.add(identity)
        current = occurred >= start
        period = periods["current" if current else "previous"]
        offset = occurred - (start if current else previous_start)
        period["total"] += 1
        period["days"].add(min(duration.days - 1, offset.days))
        period["sources"][event["source"]] += 1
        for topic in set(event["topics"]):
            period["topics"][topic][event["source"]] += 1
    for period in periods.values():
        period["active_days"] = len(period.pop("days"))
    return {"days": duration.days, **periods}


def public_basis(basis: Mapping[str, Any], cutoff: str) -> dict[str, Any]:
    return {
        "as_of": cutoff,
        **{
            name: {field: basis[name][field] for field in ("total", "active_days")}
            for name in ("current", "previous")
        },
    }


def compare_topic(topic: str, basis: Mapping[str, Any]) -> dict[str, Any]:
    """Weight each source identically across periods by its smaller sample size.

    A 1 pp floor and a pooled two-proportion noise band limit directional labels.
    This is a descriptive guard against small samples, not a significance claim.
    """
    now, prior = basis["current"], basis["previous"]
    sources = now["sources"] & prior["sources"]
    matched = {s: n for s, n in sorted(sources.items()) if n >= MIN_CHANNEL_EVENTS}
    weight = sum(matched.values())
    details = []
    for source in matched:
        details.append(
            {
                "name": source,
                "current": now["topics"].get(topic, {}).get(source, 0),
                "current_total": now["sources"][source],
                "previous": prior["topics"].get(topic, {}).get(source, 0),
                "previous_total": prior["sources"][source],
            }
        )
    empty = {
        "state": "insufficient",
        "current_pct": None,
        "previous_pct": None,
        "delta_pp": None,
        "threshold_pp": None,
        "channels": details,
    }
    if min(now["total"], prior["total"]) < MIN_PERIOD_EVENTS:
        return {**empty, "reason": "sample"}
    if min(now["active_days"], prior["active_days"]) * 2 < basis["days"]:
        return {**empty, "reason": "coverage"}
    if weight < MIN_PERIOD_EVENTS:
        return {**empty, "reason": "overlap"}
    current_hits = sum(row["current"] for row in details)
    previous_hits = sum(row["previous"] for row in details)
    if current_hits < 3:
        return {**empty, "reason": "support"}

    current = previous = variance = 0.0
    for row in details:
        nc, np = row["current_total"], row["previous_total"]
        w = min(nc, np) / weight
        current += w * row["current"] / nc
        previous += w * row["previous"] / np
        pooled = (row["current"] + row["previous"]) / (nc + np)
        variance += w**2 * pooled * (1 - pooled) * (1 / nc + 1 / np)
    delta = 100 * (current - previous)
    threshold = max(1.0, 196 * sqrt(variance))
    state = "steady"
    # An observed zero followed by at least 3 matched events is a reappearance
    # or first appearance. It is a count observation, not a claim of rapid growth.
    if not sum(prior["topics"].get(topic, {}).values()):
        state = "new"
    elif delta > threshold and previous_hits:
        state = "rising"
    elif delta < -threshold:
        state = "cooling"
    return {
        "state": state,
        "reason": "matched",
        "channels": details,
        "current_pct": round(current * 100, 4),
        "previous_pct": round(previous * 100, 4),
        "delta_pp": round(delta, 4),
        "threshold_pp": round(threshold, 4),
    }
