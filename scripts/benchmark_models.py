#!/usr/bin/env python3
"""Compare warm board interactions and total reading data, including inline bytes.

Use benchmark_graph.py --route models for independent cold-load measurements.
The interaction timer separates the synchronous handler from the frame containing
the updated list. Keep network, animation preference and viewport the same.
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import statistics
import threading
from functools import partial
from pathlib import Path

from playwright.sync_api import Browser, sync_playwright

if __package__:
    from .benchmark_graph import Server, StaticFiles
else:
    from benchmark_graph import Server, StaticFiles

SORT = r"""async runs => {
  const controls = document.getElementById('rank-sort');
  const list = document.getElementById('rank-rows');
  const scores = JSON.parse(document.getElementById('rank-board').dataset.scores).arena.rows;
  const price = scores.map((r, i) => [r.p50_usd ?? Infinity, i + 1]);
  price.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const frame = () => new Promise(resolve => requestAnimationFrame(resolve));
  controls.scrollIntoView({block:"start", behavior:"instant"});
  await frame();
  const measured = [];
  for (let i = 0; i <= runs; i++) {
    for (const key of ['price', 'score']) {
      const button = controls.querySelector('[data-sort=' + key + ']');
      const expected = key === 'price' ? price[0][1] : 1;
      await frame();
      const start = performance.now();
      button.click();
      const handler = performance.now() - start;
      await frame();
      // Click inside a frame, then observe the next frame boundary.
      const elapsed = performance.now() - start;
      const first = list.querySelector('li:not([hidden]) button');
      if (Number(first?.dataset.position) !== expected || first.offsetHeight < 10
          || button.getAttribute("aria-pressed") !== "true") throw Error("sort did not apply");
      if (i > 0) measured.push({sort:key, handler_ms:handler, next_frame_ms:elapsed});
    }
  }
  return measured;
}"""


def reading_data(path: Path) -> dict[str, int]:
    """Charge the full inline index independently compressed, plus every cold preview."""
    html = (path / "models/index.html").read_bytes()
    slot = re.search(rb'<template id=(?:"rank-reading"|rank-reading)>[^<]+</template>', html)
    inline = slot.group() if slot else b""
    if not slot:
        remote = (path / "pagefind/catalog.json").read_bytes()
    else:
        payload = json.loads(inline.split(b">", 1)[1].split(b"<", 1)[0])
        name = payload["index"]["arena"][0] + ".json"
        remote = b"" if "preview" in payload else (path / "models/reading" / name).read_bytes()

    def size(data: bytes) -> int:
        return len(gzip.compress(data, compresslevel=6, mtime=0)) if data else 0

    return {
        "embedded": len(inline),
        "external": len(remote),
        "gzip_bytes": size(inline) + size(remote),
        "raw_bytes": len(inline) + len(remote),
    }


def sample(browser: Browser, path: Path, runs: int) -> dict:
    serve = partial(StaticFiles, directory=str(path.resolve()))
    with (
        Server(("127.0.0.1", 0), serve) as server,
        browser.new_context(
            viewport={"width": 393, "height": 840},
            device_scale_factor=2,
            is_mobile=True,
            has_touch=True,
            locale="zh-CN",
            reduced_motion="no-preference",
        ) as context,
    ):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        errors = []
        try:
            page = context.new_page()
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(f"http://127.0.0.1:{server.server_port}/models/", wait_until="networkidle")
            page.locator("#rank-links a").first.wait_for()
            values = page.evaluate(SORT, runs)
            if errors:
                raise RuntimeError(errors)
        finally:
            server.shutdown()

    return {
        "path": str(path),
        "reading": reading_data(path),
        "median": {
            name: round(statistics.median(row[name] for row in values), 2)
            for name in ("handler_ms", "next_frame_ms")
        },
        "samples": [
            {k: round(v, 2) if isinstance(v, float) else v for k, v in row.items()}
            for row in values
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", type=Path, nargs="+", help="Hugo public directories")
    parser.add_argument("--runs", type=int, default=15, help="pairs of cost/rank clicks per build")
    args = parser.parse_args()
    if args.runs < 1 or args.runs > 45:
        parser.error("use 1 to 45 pairs so browsers do not throttle frequent history updates")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            print(
                json.dumps(
                    {
                        "chromium": browser.version,
                        "pairs": args.runs,
                        "results": [sample(browser, root, args.runs) for root in args.paths],
                    },
                    indent=2,
                )
            )
        finally:
            browser.close()
