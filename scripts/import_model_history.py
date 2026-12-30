"""Rebuild the immutable 2026 seed from pinned, locally downloaded public tables.

This one-time offline import uses DuckDB. A site build needs only the resulting
compact tables and the current verified model_benchmarks.json snapshot.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import date
from pathlib import Path

from scripts.model_benchmarks import mmmu_scores, require

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs/benchmarks/model-history-20261230.json"


def checked(path: Path, expected: str) -> Path:
    require(hashlib.sha256(path.read_bytes()).hexdigest() == expected, "archive SHA mismatch")
    return path


def pack(key: str, dates: dict, output: Path) -> None:
    """One name dictionary. Each line is a date and ordered pairs of id, score."""
    names: dict[str, int] = {}
    frames = []
    for stamp, rows in sorted(dates.items()):
        require(date.fromisoformat(stamp).year == 2026, "wrong archive year")
        require(3 <= len(rows) <= 3000, "invalid frame size")
        values = []
        previous = 4000
        for name, score in rows:
            require(0 < len(name) <= 180 and name.strip() == name, "invalid model name")
            require(0 <= score <= previous, "unexpected score order")
            previous = score
            values.extend((names.setdefault(name, len(names)), score))
        frames.append([stamp, values])

    def encode(value: object) -> str:
        return json.dumps(value, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

    output.mkdir(parents=True, exist_ok=True)
    data = '{"names":' + encode(list(names)) + ',"frames":[\n'
    data += ",\n".join(map(encode, frames)) + "\n]}\n"
    (output / f"{key}.json").write_text(data, encoding="utf-8")
    print(key, len(names), "names,", len(frames), "observations")


def main() -> None:
    import duckdb

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="verified input files, not part of the site")
    parser.add_argument("--output", type=Path, default=ROOT / "data/model-history/2026")
    args = parser.parse_args()
    report = json.loads(REPORT.read_bytes())
    with duckdb.connect(config={"threads": 2}) as db:
        for key, meta in report["boards"].items():
            by_date: dict[str, list] = {}
            if key == "mmmu":
                for record in meta["earlier"]:
                    path = args.directory / (record["commit"] + ".json")
                    scores = mmmu_scores(json.loads(checked(path, record["sha256"]).read_bytes()))
                    by_date[scores["as_of"]] = [(r["name"], r["score"]) for r in scores["rows"]]
            elif "file" in meta:
                path = args.directory / (meta["file"].split("/")[0] + ".parquet")
                results = db.execute(
                    """SELECT leaderboard_publish_date, rank, model_name, rating
                    FROM read_parquet(?) WHERE category = ? AND leaderboard_publish_date >= ?
                    AND leaderboard_publish_date < ? ORDER BY 1, 2""",
                    [
                        str(checked(path, meta["sha256"])),
                        meta["category"],
                        "2026-01-01",
                        meta["current"],
                    ],
                )
                for stamp, rank, name, rating in results.fetchall():
                    rows = by_date.setdefault(stamp, [])
                    require(rank == len(rows) + 1, "missing or duplicate Arena position")
                    rows.append((name, math.floor(rating + 0.5)))
            if by_date:
                pack(key, by_date, args.output)


if __name__ == "__main__":
    main()
