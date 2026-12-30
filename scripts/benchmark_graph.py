#!/usr/bin/env python3
"""Measure cold page loads from one or more Hugo outputs.

The default target is a painted diagram with verified history, a selected topic and a
usable focus target. A loading indicator, a text fallback or a graph painted
before its co-occurrences arrive does not count. Run offline after both builds.
Use --switches for a separate mobile retention test in a single, warm tab.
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
from urllib.parse import urljoin

from playwright.sync_api import Browser, sync_playwright
from playwright.sync_api import TimeoutError as BrowserTimeout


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
        if path.suffix in {".css", ".js", ".svg", ".webp", ".woff2"}:
            self.send_header("Cache-Control", "public, max-age=600")
        if compressed:
            self.send_header("Content-Encoding", "gzip")
        self.end_headers()
        self.wfile.write(body)


class Server(ThreadingHTTPServer):
    request_queue_size = 128


ROUTES = {
    "models": (
        "/models/",
        """document.querySelector('.rank-entry[aria-pressed="true"]')?.offsetHeight &&
        document.querySelector('#rank-outbound, .rank-outbound a') &&
        document.querySelector('#rank-links a')?.offsetHeight &&
        document.querySelectorAll('.rank-winner:not([hidden])').length === 3""",
    ),
    "model-lookup": (
        "/models/?board=arena&q=opus5.6",
        """document.querySelector('#rank-model')?.textContent.includes("Opus 5.6") &&
        document.querySelector('#rank-links a')?.offsetHeight &&
        document.querySelector('.rank-group[data-key="webdev"] a.rank-match')?.offsetHeight""",
    ),
    "model-heat": (
        "/models/?board=heat",
        """document.querySelector('#rank-links a')?.offsetHeight &&
        document.querySelector('button.rank-entry[aria-pressed="true"]')?.offsetHeight""",
    ),
    "model-year": (
        "/models/?board=arena&period=year#rank-movement",
        """document.querySelector('#rank-chart[data-phase] #rank-curve')?.offsetHeight &&
        document.querySelector('#rank-year-day')?.textContent &&
        document.querySelector('#rank-chart-key strong')?.textContent""",
    ),
    "model-prices": (
        "/models/?board=prices&kind=text",
        """document.querySelector('#price-rows li a')?.offsetHeight""",
    ),
    "model-catalog": (
        "/models/?board=catalog",
        """document.querySelector('#catalog-list li a')?.offsetHeight""",
    ),
    "search": (
        "/search/",
        """document.querySelector('.heat-tile')?.offsetHeight &&
        document.querySelector('#search-query')?.offsetHeight""",
    ),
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
    "comparison": (
        "/posts/20261227-arxiv-auditing-llm-as-a-judge-biases-in-decision-models-1-76e5f3d680/",
        """document.readyState !== "loading" &&
        document.querySelector("article .site-reading-title")?.offsetHeight &&
        document.querySelector(".story-bars")?.offsetHeight &&
        document.querySelectorAll(".story-bars .story-bar-value").length === 2""",
    ),
}

MEASURE = r"""(() => {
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
        const related = /\/(?:pagefind\/catalog\.json|models\/reading\/[^/]+\.json)$/;
        const evidence = entries.filter(item => related.test(new URL(item.name).pathname));
        const sample = {draw_ms: draw, frame_ms: ready, requests: entries.length,
          evidence_bytes: evidence.reduce((total, item) => total + item.encodedBodySize, 0),
          evidence_decoded: evidence.reduce((total, item) => total + item.decodedBodySize, 0),
          rank_children: document.querySelectorAll('#rank-rows *').length,
          nodes: document.getElementsByTagName('*').length,
          ranking_svg_children: document.querySelectorAll('#signal-list svg *').length,
          svg_children: document.querySelectorAll('svg *').length,
          // Resource Timing also reports encoded sizes for memory/disk hits.
          // Count response bodies separately so a return visit doesn't pay twice.
          network_body_bytes: entries.reduce((total, item) =>
            total + (item.transferSize ? item.encodedBodySize : 0), 0),
          cached: entries.filter(item => !item.transferSize && item.encodedBodySize).length,
          encoded_bytes: sum("encodedBodySize"), decoded_bytes: sum("decodedBodySize")};
        // Allow the paint and layout observers to deliver their final records.
        // The readiness timestamp and response sizes above stay fixed.
        setTimeout(function finish() {
          const paint = performance.getEntriesByName("first-contentful-paint")[0];
          // Paint delivery occasionally trails the observer grace period.
          // Keep the original timestamps and the outer Playwright deadline.
          if (!paint) return setTimeout(finish, 50);
          // A short article can lay out before Chromium presents its first
          // content to the screen. Never report readiness before that paint.
          window.graphSample = {...sample, fcp_ms: paint.startTime,
            ready_ms: Math.max(ready, paint.startTime), cls, blocked_ms: blocked};
        }, 200);
      });
    } else requestAnimationFrame(check);
  }
  requestAnimationFrame(check);
})();"""


def sample(
    browser: Browser,
    url: str,
    rtt: int,
    route: str = "graph",
    mobile: bool = False,
    from_home: bool = False,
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
        if from_home:
            # Only seed the same-origin cache. Measure a new document with
            # the same network profile as a direct cold navigation.
            home = context.new_page()
            response = home.goto(urljoin(url, "/"), wait_until="load")
            if not response or not response.ok:
                raise RuntimeError("Could not load the local home page")
            home.close()
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        # Window Resource Timing excludes fetches inside a dedicated worker.
        # Keep a second count up to the post-paint check, including workers.
        requests = []
        page.on("request", lambda request: requests.append(request.url))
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
        try:
            result = page.wait_for_function(
                "() => window.graphSample", polling=100, timeout=20_000
            ).json_value()
        except BrowserTimeout as exc:
            state = page.evaluate("""() => ({
                document: document.readyState, visibility: document.visibilityState,
                runtime: typeof window.AIStackGraphWorkbench,
                loaded: performance.getEntriesByType('resource')
                  .map(item => new URL(item.name).pathname),
                graph: window.graphSignals?.phase,
                points: window.graphSignals?.model?.points?.length,
                overlaps: Boolean(window.graphSignals?.model?.overlaps),
                trends: document.querySelector('#trend-workbench')?.dataset.loadState,
                failures: performance.getEntriesByType('resource')
                  .filter(item => item.responseStatus >= 400)
                  .map(item => [new URL(item.name).pathname, item.responseStatus])
            })""")
            raise RuntimeError(f"Not ready at {url}: {state}, errors={errors}") from exc
        if errors:
            raise RuntimeError(errors)
        if not result.get("fcp_ms"):
            raise RuntimeError("missing first contentful paint")
        result["requests_including_workers_at_check"] = len(requests)
        return result
    finally:
        context.close()


def switch_views(browser: Browser, url: str, runs: int) -> list[dict]:
    """Simulate a focus or inspector reference surviving a graph change."""
    with browser.new_context(
        viewport={"width": 393, "height": 840},
        device_scale_factor=2,
        is_mobile=True,
        has_touch=True,
        locale="zh-CN",
        reduced_motion="no-preference",
    ) as context:
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        cdp = context.new_cdp_session(page)
        cdp.send("Performance.enable")
        page.goto(url, wait_until="networkidle")
        page.evaluate("window.testRefs = []")

        def window(name):
            page.locator(f'[data-graph-window="{name}"]').tap()
            page.wait_for_function(
                """key => window.graphSignals?.phase === 'ready'
                    && graphSignals.model.windowData?.window === key""",
                arg=name,
            )

        records = []
        for cycle in range(1, runs + 1):
            window("24h")
            pins = page.locator(".orbit-times button")
            if pins.count():
                pins.last.tap()
            window("7d")
            for mode in ("overview", "community"):
                page.locator(f'[data-graph-mode="{mode}"]').tap()
                page.wait_for_function(
                    """mode => window.graphEngine?.mode === mode
                       && document.querySelector('#graph-workbench.is-ready .graph-badge')""",
                    arg=mode,
                )
                if mode == "overview":
                    # Keep only one real button per cycle. Its former graph and
                    # all sibling buttons must be releasable independently.
                    page.evaluate("""() => {
                        testRefs.push({label: document.querySelector('.graph-badge'),
                           engine: new WeakRef(graphEngine), cy: new WeakRef(graphEngine.cy)});
                    }""")
            page.locator('[data-graph-mode="trends"]').tap()
            page.wait_for_function("() => !window.graphEngine && graphSignals.model.points.length")
            window("30d")
            page.locator("#signal-list-toggle").tap()
            page.locator("#signal-list [data-topic-id]").first.tap()
            page.wait_for_function("() => " + ROUTES["graph"][1])
            page.evaluate("""() => new Promise(resolve =>
                requestAnimationFrame(() => requestAnimationFrame(() => resolve(0))))""")
            for _ in range(2):
                cdp.send("HeapProfiler.collectGarbage")
            metrics = {m["name"]: m["value"] for m in cdp.send("Performance.getMetrics")["metrics"]}
            records.append(
                {
                    "cycle": cycle,
                    "workers": len(page.workers),
                    "heap_mib": round(metrics["JSHeapUsedSize"] / 1048576, 2),
                    "listeners": metrics["JSEventListeners"],
                    "retained_graphs": page.evaluate(
                        "testRefs.filter(r => r.engine.deref() || r.cy.deref()).length"
                    ),
                }
            )
            if errors:
                raise RuntimeError(errors)
        return records


def measure(
    paths: list[Path],
    runs: int,
    rtt: int,
    route: str = "graph",
    mobile: bool = False,
    switches: bool = False,
    from_home: bool = False,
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
        if switches:
            if route != "graph" or rtt or from_home:
                raise ValueError("--switches uses the default graph on an unrestricted loopback")
            return {
                "chromium": version,
                "mobile": True,
                "cycles": runs,
                "results": [
                    {"path": str(path), "samples": switch_views(browser, url, runs)}
                    for path, url in zip(paths, urls, strict=True)
                ],
            }
        # Discard one warmup per server to remove initial compression time.
        # Each sample gets a fresh context, optionally seeded by its own home page.
        indices = list(range(len(paths)))
        for cycle in range(runs + 1):
            for i in indices if cycle % 2 else reversed(indices):
                try:
                    result = sample(browser, urls[i], rtt, route, mobile, from_home)
                except RuntimeError as exc:
                    raise RuntimeError(f"{paths[i]} sample {cycle}: {exc}") from exc
                if cycle:
                    samples[i].append(result)
    return {
        "chromium": version,
        "latency_ms": rtt,
        "download_mbps": 5 if rtt else None,
        "route": ROUTES[route][0],
        "mobile": mobile,
        "from_home": from_home,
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
    parser.add_argument(
        "--switches", action="store_true", help="cycle graph views on mobile and check GC"
    )
    parser.add_argument("--route", choices=list(ROUTES), default="graph")
    parser.add_argument(
        "--from-home", action="store_true", help="visit the local home page before each sample"
    )
    parser.add_argument(
        "--mobile", action="store_true", help="393 × 840 viewport, 2× pixel ratio, touch"
    )
    parser.add_argument(
        "--rtt", type=int, default=0, help="CDP latency in ms. Use 0 for unrestricted loopback"
    )
    args = parser.parse_args()
    print(
        json.dumps(
            measure(
                args.paths,
                args.runs,
                args.rtt,
                args.route,
                args.mobile,
                args.switches,
                args.from_home,
            ),
            indent=2,
            ensure_ascii=False,
        )
    )
