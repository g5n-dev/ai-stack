#!/usr/bin/env python3
"""Measure cold page loads from one or more Hugo outputs.

The default target is a painted diagram with verified history, a selected topic and a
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


ROUTES = {
    "graph": (
        "/scenarios/",
        """window.graphSignals?.model?.overlaps &&
        window.graphSignals.model.points?.length &&
        document.querySelector('#signal-list button[aria-pressed="true"]')""",
    ),
    "layers": (
        "/scenarios/?mode=overview&window=7d",
        """window.graphEngine?.mode === "overview" &&
        document.querySelector("#graph-workbench.is-ready .graph-badge")""",
    ),
    "day": (
        "/scenarios/?window=24h",
        """document.querySelector('.orbit-times button') ||
        document.querySelector('#signal-list button[aria-pressed="true"]')""",
    ),
    "home": ("/", """document.querySelector(".kw-plot svg path")"""),
    "trends": (
        "/trends/?view=matrix",
        """document.querySelector("#trend-workbench[data-load-state=ready]") &&
        document.querySelector("#trend-matrix-panel:not([hidden]) #trend-matrix")?.offsetWidth &&
        document.querySelector("#trend-matrix")?.height > 150""",
    ),
    "article": (
        "/posts/20261228-arxiv-memory-in-the-last-place-stored-records-for-coding-3-09f908e03e/",
        """document.readyState !== "loading" &&
        document.querySelector("article .site-reading-title")?.offsetHeight &&
        document.querySelector("article .article-topics a")""",
    ),
}

MEASURE = """(() => {
  let cls = 0, blocked = 0;
  new PerformanceObserver(list => {
    for (const item of list.getEntries()) if (!item.hadRecentInput) cls += item.value;
  }).observe({type:"layout-shift", buffered:true});
  new PerformanceObserver(list => {
    for (const item of list.getEntries()) blocked += Math.max(0, item.duration - 50);
  }).observe({type:"longtask", buffered:true});
  function check() {
    if (__READY__) {
      const draw = performance.now();
      requestAnimationFrame(() => {
        const ready = performance.now();
        const entries = [...performance.getEntriesByType("navigation"),
                         ...performance.getEntriesByType("resource")];
        const sum = key => entries.reduce((total, item) => total + item[key], 0);
        const sample = {draw_ms: draw, ready_ms: ready, requests: entries.length,
          nodes: document.getElementsByTagName('*').length,
          ranking_svg_children: document.querySelectorAll('#signal-list svg *').length,
          svg_children: document.querySelectorAll('svg *').length,
          encoded_bytes: sum("encodedBodySize"), decoded_bytes: sum("decodedBodySize")};
        // Allow the paint and layout observers to deliver their final records.
        // The readiness timestamp and response sizes above stay fixed.
        setTimeout(() => {
          const paint = performance.getEntriesByName("first-contentful-paint")[0];
          window.graphSample = {...sample, fcp_ms: paint?.startTime, cls, blocked_ms: blocked};
        }, 200);
      });
    } else requestAnimationFrame(check);
  }
  requestAnimationFrame(check);
})();"""


def sample(
    browser: Browser, url: str, rtt: int, route: str = "graph", mobile: bool = False
) -> dict[str, float]:
    context = browser.new_context(
        viewport={"width": 393, "height": 840} if mobile else {"width": 1440, "height": 900},
        device_scale_factor=2 if mobile else 1,
        is_mobile=mobile,
        has_touch=mobile,
        locale="zh-CN",
        reduced_motion="no-preference",
    )
    errors = []
    try:
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        cdp = context.new_cdp_session(page)
        cdp.send("Network.enable")
        if rtt:
            cdp.send(
                "Network.emulateNetworkConditions",
                {
                    "offline": False,
                    "latency": rtt,
                    "downloadThroughput": 5_000_000 / 8,
                    "uploadThroughput": 1_000_000 / 8,
                },
            )
        # Observe before parsing starts, including on warm local servers.
        # A page-side timeout cannot fire if the browser suspends animation
        # frames. Bound the whole wait on the Playwright side instead.
        page.add_init_script(MEASURE.replace("__READY__", ROUTES[route][1]))
        page.goto(url, wait_until="commit")
        result = page.wait_for_function(
            "() => window.graphSample", polling=100, timeout=20_000
        ).json_value()
        if errors:
            raise RuntimeError(errors)
        if not result.get("fcp_ms"):
            raise RuntimeError("missing first contentful paint")
        return result
    finally:
        context.close()


def measure(
    paths: list[Path], runs: int, rtt: int, route: str = "graph", mobile: bool = False
) -> dict[str, Any]:
    if runs < 1 or rtt < 0:
        raise ValueError("runs must be positive and latency must be non-negative")
    samples = [[] for _ in paths]
    urls = []
    with sync_playwright() as playwright, ExitStack() as stack:
        browser = playwright.chromium.launch()
        stack.callback(browser.close)
        version = browser.version
        for path in paths:
            target = path / ROUTES[route][0].split("?", 1)[0].lstrip("/") / "index.html"
            if not target.is_file():
                raise FileNotFoundError(target)
            serve = partial(StaticFiles, directory=str(path.resolve()))
            server = stack.enter_context(Server(("127.0.0.1", 0), serve))
            threading.Thread(target=server.serve_forever, daemon=True).start()
            stack.callback(server.shutdown)
            urls.append(f"http://127.0.0.1:{server.server_port}" + ROUTES[route][0])
        # Discard one warmup per server to remove initial compression time.
        # Every load, even warmup, gets a fresh browser context and HTTP cache.
        indices = list(range(len(paths)))
        for cycle in range(runs + 1):
            for i in indices if cycle % 2 else reversed(indices):
                result = sample(browser, urls[i], rtt, route, mobile)
                if cycle:
                    samples[i].append(result)
    return {
        "chromium": version,
        "latency_ms": rtt,
        "download_mbps": 5 if rtt else None,
        "route": ROUTES[route][0],
        "mobile": mobile,
        "runs": runs,
        "results": [
            {
                "path": str(path),
                "median": {
                    k: round(statistics.median(s[k] for s in series), 4 if k == "cls" else 1)
                    for k in series[0]
                },
                "samples": [
                    {k: round(v, 4 if k == "cls" else 1) for k, v in s.items()} for s in series
                ],
            }
            for path, series in zip(paths, samples, strict=True)
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", type=Path, nargs="+", help="Hugo public directories")
    parser.add_argument("--runs", type=int, default=9)
    parser.add_argument("--route", choices=list(ROUTES), default="graph")
    parser.add_argument(
        "--mobile", action="store_true", help="393 × 840 viewport, 2× pixel ratio, touch"
    )
    parser.add_argument(
        "--rtt", type=int, default=0, help="CDP latency in ms. Use 0 for unrestricted loopback"
    )
    args = parser.parse_args()
    print(
        json.dumps(
            measure(args.paths, args.runs, args.rtt, args.route, args.mobile),
            indent=2,
            ensure_ascii=False,
        )
    )
