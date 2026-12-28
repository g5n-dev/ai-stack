#!/usr/bin/env python3
"""Measure cold, interactive /scenarios/ loads from one or more Hugo outputs.

The target is a painted diagram with verified history, a selected topic and a
usable focus target. A loading indicator, a text fallback or a graph painted
before its co-occurrences arrive does not count. Run offline after both builds.
"""

from __future__ import annotations

import argparse
import gzip
import json
import statistics
import threading
from contextlib import ExitStack
from functools import cache, partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from playwright.sync_api import Browser, sync_playwright


@cache
def compressed_file(path: Path) -> tuple[bytes, bool]:
    body = path.read_bytes()
    compress = path.suffix in {".css", ".js", ".json", ".html", ".svg"}
    return (gzip.compress(body, compresslevel=6, mtime=0) if compress else body, compress)


class StaticFiles(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args: object) -> None:
        pass

    def do_GET(self) -> None:
        path = Path(self.translate_path(self.path))
        if path.is_dir():
            path /= "index.html"
        if not path.is_file():
            self.send_error(404)
            return
        body, compressed = compressed_file(path)
        self.send_response(200)
        self.send_header("Content-Type", self.guess_type(str(path)))
        self.send_header("Content-Length", str(len(body)))
        if compressed:
            self.send_header("Content-Encoding", "gzip")
        self.end_headers()
        self.wfile.write(body)


class Server(ThreadingHTTPServer):
    request_queue_size = 128


MEASURE = """(() => {
  function check() {
    const graph = window.graphSignals?.model;
    const selected = document.querySelector('#signal-list button[aria-pressed="true"]');
    if (graph?.overlaps && graph.points?.length && selected) {
      const draw = performance.now();
      requestAnimationFrame(() => {
        const ready = performance.now();
        const entries = [...performance.getEntriesByType("navigation"),
                         ...performance.getEntriesByType("resource")];
        const sum = key => entries.reduce((total, item) => total + item[key], 0);
        window.graphSample = {draw_ms: draw, ready_ms: ready, requests: entries.length,
          encoded_bytes: sum("encodedBodySize"), decoded_bytes: sum("decodedBodySize")};
      });
    } else requestAnimationFrame(check);
  }
  requestAnimationFrame(check);
})();"""


def sample(browser: Browser, url: str, rtt: int) -> dict[str, float]:
    context = browser.new_context(
        viewport={"width": 1440, "height": 900}, locale="zh-CN", reduced_motion="no-preference"
    )
    errors = []
    try:
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        cdp = context.new_cdp_session(page)
        cdp.send("Network.enable")
        if rtt:
            cdp.send("Network.emulateNetworkConditions", {
                "offline": False, "latency": rtt, "downloadThroughput": 5_000_000 / 8,
                "uploadThroughput": 1_000_000 / 8,
            })
        # Observe before parsing starts, including on warm local servers.
        # A page-side timeout cannot fire if the browser suspends animation
        # frames. Bound the whole wait on the Playwright side instead.
        page.add_init_script(MEASURE)
        page.goto(url, wait_until="commit")
        result = page.wait_for_function("() => window.graphSample", polling=100, timeout=20_000).json_value()
        if errors:
            raise RuntimeError(errors)
        return result
    finally:
        context.close()


def measure(paths: list[Path], runs: int, rtt: int) -> dict[str, Any]:
    if runs < 1 or rtt < 0:
        raise ValueError("runs must be positive and latency must be non-negative")
    samples = [[] for _ in paths]
    urls = []
    with sync_playwright() as playwright, ExitStack() as stack:
        browser = playwright.chromium.launch()
        stack.callback(browser.close)
        version = browser.version
        for path in paths:
            if not (path / "scenarios/index.html").is_file():
                raise FileNotFoundError(path / "scenarios/index.html")
            serve = partial(StaticFiles, directory=str(path.resolve()))
            server = stack.enter_context(Server(("127.0.0.1", 0), serve))
            threading.Thread(target=server.serve_forever, daemon=True).start()
            stack.callback(server.shutdown)
            urls.append(f"http://127.0.0.1:{server.server_port}/scenarios/")
        # Discard one warmup per server to remove initial compression time.
        # Every load, even warmup, gets a fresh browser context and HTTP cache.
        indices = list(range(len(paths)))
        for cycle in range(runs + 1):
            for i in (indices if cycle % 2 else reversed(indices)):
                result = sample(browser, urls[i], rtt)
                if cycle:
                    samples[i].append(result)
    return {
        "chromium": version, "latency_ms": rtt, "download_mbps": 5 if rtt else None,
        "runs": runs, "results": [
            {
                "path": str(path),
                "median": {k: round(statistics.median(s[k] for s in series), 1) for k in series[0]},
                "samples": [{k: round(v, 1) for k, v in s.items()} for s in series],
            }
            for path, series in zip(paths, samples, strict=True)
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", type=Path, nargs="+", help="Hugo public directories")
    parser.add_argument("--runs", type=int, default=9)
    parser.add_argument("--rtt", type=int, default=0, help="CDP latency in ms. Use 0 for unrestricted loopback")
    args = parser.parse_args()
    print(json.dumps(measure(args.paths, args.runs, args.rtt), indent=2, ensure_ascii=False))
