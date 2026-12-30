#!/usr/bin/env python3
"""Measure a real family switch, course setup, drawing and idle activity separately.

Use two annual builds with the same board, event archive and image sheets. Nothing
is added to the deployed site. Timings cover JS submission, not GPU completion.
"""

from __future__ import annotations

import argparse
import json
import statistics
import threading
from functools import partial
from pathlib import Path

from playwright.sync_api import Browser, sync_playwright

if __package__:
    from .benchmark_graph import Server, StaticFiles
else:
    from benchmark_graph import Server, StaticFiles

PROFILE = r"""(() => {
  const samples = window.raceProfile = {draw: [], layout: [], layers: 0};
  let inLayout = false;
  const create = document.createElement.bind(document);
  document.createElement = (tag, ...opts) => {
    if (inLayout && tag === 'canvas') ++samples.layers;
    return create(tag, ...opts);
  };
  Object.defineProperty(window, 'AIStackRaceTrack', {
    configurable: true,
    set(factory) {
      Object.defineProperty(window, 'AIStackRaceTrack', {
        value: (...args) => {
          const track = factory(...args);
          for (const name of ['draw', 'layout']) {
            const fn = track[name];
            track[name] = function(...args) {
              inLayout = name === 'layout';
              const t = performance.now();
              try { return fn.apply(this, args); }
              finally {
                samples[name].push(performance.now() - t);
                inLayout = false;
              }
            };
          }
          return track;
        },
        writable: true, configurable: true
      });
    }
  });
})()"""

BENCHMARK = r"""async rounds => {
  const q = s => document.querySelector(s);
  const canvas = q('#rank-curve');
  const samples = window.raceProfile;
  const frame = () => new Promise(resolve => requestAnimationFrame(resolve));
  const wait = n => new Promise(resolve => setTimeout(resolve, n));
  const center = () => canvas.scrollIntoView({block: 'center', behavior: 'instant'});
  const entries = [];
  center();
  await document.fonts.ready;
  await wait(250);
  const resolution = [canvas.width, canvas.height];
  for (let i = 0; i <= rounds; ++i) {
    for (const family of ['GLM', 'DeepSeek', 'GPT', '']) {
      const btn = family ? q('#rank-year-presets [data-family="' + family + '"]')
        : q('#rank-year-reset');
      await frame();
      const {layers, layout, draw} = samples;
      const first = layout.length, before = draw.length;
      const start = performance.now();
      btn.click();
      const handler_ms = performance.now() - start;
      const paints = draw.length - before;
      const prep = layout.slice(first);
      await frame();
      const next_frame_ms = performance.now() - start;
      if (!paints || !prep.length
          || canvas.width !== resolution[0] || canvas.height !== resolution[1]
          || family !== (new URL(location.href).searchParams.get('watch') || '')
          || (family && btn.getAttribute('aria-pressed') !== 'true')) {
        throw Error('switch failed: ' + family);
      }
      if (i > 0) entries.push({family: family || 'all', handler_ms, next_frame_ms, paints,
         layout_ms: prep.reduce((a,b) => a+b, 0), layers: samples.layers - layers});
    }
  }
  const visible = samples.draw.length;
  const start = performance.now();
  await wait(4000);
  const elapsed_ms = performance.now() - start;
  const frames = samples.draw.slice(visible);
  if (frames.length < 10) throw Error('animation did not run');
  window.scrollTo({top: document.body.scrollHeight, behavior: 'instant'});
  await wait(300);
  if (canvas.getBoundingClientRect().bottom > 0) throw Error('course still in view');
  const offscreen = samples.draw.length;
  await wait(1000);
  const offscreen_draws = samples.draw.length - offscreen;
  center();
  await wait(350);
  if (samples.draw.length === offscreen) throw Error('animation did not resume');
  q('#rank-year-play').click();
  await wait(300);
  const paused = samples.draw.length;
  await wait(1000);
  const paused_draws = samples.draw.length - paused;
  if (paused_draws || offscreen_draws) throw Error('unexpected idle work');
  return {resolution, entries, frames, elapsed_ms, offscreen_draws, paused_draws};
}"""


def sample(browser: Browser, path: Path, rounds: int) -> dict:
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
            page.add_init_script(PROFILE)
            page.on("pageerror", lambda error: errors.append(str(error)))
            url = f"http://127.0.0.1:{server.server_port}/models/?board=arena&period=year&year=2026"
            page.goto(url, wait_until="networkidle")
            page.locator('#rank-year-presets [data-family="GLM"]').wait_for()
            data = page.evaluate(BENCHMARK, rounds)
            if errors:
                raise RuntimeError(errors)
        finally:
            server.shutdown()

    entries = data["entries"]
    draws = data["frames"]
    return {
        "path": str(path),
        "median": {
            key: round(statistics.median(row[key] for row in entries), 3)
            for key in ("handler_ms", "next_frame_ms", "layout_ms", "layers", "paints")
        },
        "total_layout_ms": round(sum(s["layout_ms"] for s in entries), 3),
        "layers_created": sum(s["layers"] for s in entries),
        "draw_median_ms": round(statistics.median(draws), 3),
        "draw_p95_ms": round(statistics.quantiles(draws, n=20, method="inclusive")[-1], 3),
        "draws_per_second": round(len(draws) * 1000 / data["elapsed_ms"], 1),
        **data,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", type=Path, nargs="+", help="Hugo public directories")
    parser.add_argument("--rounds", type=int, default=8, help="four clicks per round, after warmup")
    args = parser.parse_args()
    if not 1 <= args.rounds <= 20:
        parser.error("use 1 to 20 rounds to avoid browser history update throttling")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            results = [sample(browser, root, args.rounds) for root in args.paths]
            if any(r["resolution"] != results[0]["resolution"] for r in results):
                raise RuntimeError("mismatched canvas resolution")
            print(
                json.dumps(
                    {"chromium": browser.version, "rounds": args.rounds, "results": results},
                    indent=2,
                )
            )
        finally:
            browser.close()
