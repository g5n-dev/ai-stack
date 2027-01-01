#!/usr/bin/env python3
"""Capture README and QA images from a complete local Hugo build.

Screenshots use the live UI. The separate signal-flow illustration combines
a procedural stream with the actual graph canvases. No altered counts.
Requires Chromium (Playwright), Chinese fonts and ffmpeg with libwebp_anim.
"""

from __future__ import annotations

import argparse
import base64
import re
import shutil
import subprocess
import tempfile
import threading
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import Browser, Page, expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ARTICLE = "/posts/20261227-arxiv-auditing-llm-as-a-judge-biases-in-decision-models-1-76e5f3d680/"
MEMORY = "/posts/20261228-arxiv-memory-in-the-last-place-stored-records-for-coding-3-09f908e03e/"
ROBOT = "/posts/20261226-arxiv-rua-r1-scaling-reinforcement-learning-across-heter-1-7ac2c18afd/"
HEADLINE = (
    "/posts/20261223-hacker_news-show-hn-inferrax-rust-and-metal-41-llm-engine-runn-1-a56637d799/"
)
RELATION = "/scenarios/?window=30d&topic=tag%3AAI%20Agent&peer=tag%3A机器人操作"
TRENDS = "/trends/?window=30d&word=AI%20Agent&word=强化学习"
CURVES = "/trends/?window=30d&word=Opus%205.6&word=计算机视觉&word=Claude"
MATRIX = TRENDS + "&view=matrix#trend-stage-title"
RANKS = "/models/"
YEAR = "/models/?board=arena&period=year&year=2026"
RELAY = YEAR + "&watch=GLM"
HILL = YEAR + "&chart=score&unique=1"
LOOKUP = "/models/?board=arena&q=opus5.6#rank-filter"
RADAR = (
    "/models/?board=arena-zh&q=Qwen&license=open&model=Qwen3.8-27B"
    "&radar=languages&peer=DeepSeek-V3.2#rank-access"
)
BREAKOUT = "/models/?board=video&period=week#rank-movement"
SIZES = "/models/?board=catalog&band=32&license=open"
PRICES = "/models/?board=prices&kind=text&q=Qwen3.5&size=35B"
BUDGET = "/models/?board=prices&kind=text&count=10000&output=2000&budget=0.01"
SEARCH = "/search/"
FOCUS = "/scenarios/?mode=focus&node=tag%3A强化学习&window=30d"


@dataclass(frozen=True)
class Shot:
    route: str
    width: int = 1440
    height: int = 960
    motion: bool = False
    illustration: bool = False


SHOTS = {
    "readme/home": Shot("/"),
    "readme/model-ranks": Shot(RANKS, 1280, 912, motion=True),
    "readme/model-ranks-still": Shot(RANKS, 1280, 912),
    "readme/model-year": Shot(YEAR, 1280, 856, motion=True),
    "readme/model-year-still": Shot(YEAR, 1280, 856),
    "readme/model-relay": Shot(RELAY, 1280, 856),
    "readme/model-hill": Shot(HILL, 1280, 856),
    "design-qa/model-cast": Shot(YEAR, 1280, 920),
    "design-qa/model-year-phone": Shot(YEAR, 390, 844),
    "readme/model-lookup": Shot(LOOKUP, 1280, 932),
    "readme/model-radar": Shot(RADAR, 1392, 854),
    "readme/model-breakout": Shot(BREAKOUT, 1240, 512, motion=True),
    "readme/model-breakout-still": Shot(BREAKOUT, 1240, 512),
    "readme/model-sizes": Shot(SIZES, 1280, 1056),
    "readme/model-prices": Shot(PRICES, 1280, 740),
    "readme/model-budget": Shot(BUDGET, 1280, 972),
    "readme/search-matrix": Shot(SEARCH, 1280, 1170),
    "readme/hero": Shot(RELATION, 1280, 660, motion=True, illustration=True),
    "readme/hero-still": Shot(RELATION, 1280, 660, illustration=True),
    "readme/graph-matrix": Shot(RELATION),
    "readme/graph-demo": Shot(RELATION, motion=True),
    "readme/graph-day-loading": Shot("/scenarios/?window=24h", 393, 840, motion=True),
    "readme/graph-overview": Shot("/scenarios/?mode=overview"),
    "readme/graph-community": Shot("/scenarios/?mode=community"),
    "readme/graph-focus": Shot(FOCUS),
    "readme/graph-brands": Shot("/scenarios/?scope=brands"),
    "readme/trends-overview": Shot(TRENDS),
    "readme/trends-flow": Shot(CURVES, 946, 468, motion=True),
    "readme/trends-flow-still": Shot(CURVES, 946, 468),
    "readme/trends-matrix-still": Shot(MATRIX),
    "readme/trends-matrix": Shot(MATRIX, motion=True),
    "readme/article-detail": Shot(ARTICLE, 1440, 1060),
    "readme/article-flow": Shot(ARTICLE, 1440, 1060, motion=True),
    "readme/reading-progress": Shot(ARTICLE, 393, 840, motion=True),
    "readme/article-robot": Shot(ROBOT, 1440, 1050),
    "readme/tree": Shot(MEMORY, 1440, 1120, motion=True),
    "readme/tree-still": Shot(MEMORY, 1440, 1120),
    "readme/word-board": Shot(RELATION, 1120, 820),
    "readme/archive-feed": Shot("/posts/"),
    "readme/topic-list": Shot("/tags/"),
    "readme/topic-detail": Shot("/trends/reinforcement-learning/"),
    "readme/terminal-commands": Shot("/", 1060, 660),
    "design-qa/graph-wide": Shot(RELATION, 1920, 1080),
    "design-qa/graph-phone": Shot(RELATION, 390, 844),
    "design-qa/graph-narrow": Shot(RELATION, 320, 720),
    "design-qa/graph-focus-phone": Shot(FOCUS, 390, 844),
    "design-qa/graph-day": Shot("/scenarios/?window=24h", 1280, 820),
    "design-qa/graph-layers-phone": Shot("/scenarios/?mode=overview&window=7d", 393, 840),
    "design-qa/graph-day-phone": Shot("/scenarios/?window=24h", 393, 840),
    "design-qa/article-phone": Shot(ARTICLE, 390, 844),
    "design-qa/tree-phone": Shot(MEMORY, 390, 844),
    "design-qa/tree-open": Shot(MEMORY, 1440, 1120),
    "design-qa/article-proof": Shot(ARTICLE, 1440, 980),
    "design-qa/headline-phone": Shot(HEADLINE, 390, 844),
    "design-qa/trends-phone": Shot(TRENDS, 390, 844),
}


class LocalFiles(SimpleHTTPRequestHandler):
    def log_message(self, *args: object) -> None:
        pass


def prepare(page: Page, base: str, name: str, shot: Shot) -> None:
    if shot.motion:
        page.clock.install()
    response = page.goto(base + shot.route, wait_until="networkidle")
    if not response or not response.ok:
        raise RuntimeError(f"missing page {shot.route}")
    page.evaluate("document.fonts.ready")
    graph = page.locator("#graph-workbench")
    if shot.route == RANKS:
        expect(page.locator("#rank-board")).to_have_attribute("data-mode", "arena")
        expect(page.locator(".rank-winner__name")).to_have_count(3)
        expect(page.locator(".rank-entry").first).to_be_visible()
        expect(page.locator("#rank-explanation")).not_to_contain_text("正在匹配")
    elif shot.route in (YEAR, RELAY, HILL):
        expect(page.locator("#rank-curve")).to_be_visible()
        expect(page.locator("#rank-chart-key strong").first).to_be_visible()
        if shot.route == RELAY:
            page.locator("#rank-year-events").click()
            page.get_by_label("筛选事件类型").select_option("relay")
            page.locator("#rank-event-log [data-kind=relay]", has_text="2026-08-19").click()
            expect(page.locator("#rank-event-title")).to_have_text("glm-5.3-max")
            page.locator("#rank-year-events").click()
        if shot.route == HILL:
            expect(page.locator("#rank-chart")).to_have_attribute("data-view", "score")
        if name == "design-qa/model-cast":
            page.locator("#rank-cast").click()
            page.wait_for_function(
                """() => document.querySelectorAll('#rank-cast-grid canvas').length > 0 &&
                  !document.querySelector('#rank-cast-grid canvas:not([data-ready="true"])')"""
            )
        else:
            page.locator("#rank-movement").evaluate(
                """el => window.scrollBy({
                    top: el.getBoundingClientRect().top - 5, behavior: 'instant'
                })"""
            )
            expect(page.locator("#rank-curve")).to_be_in_viewport()
        page.wait_for_function(
            """() => {
                const art = document.querySelector('#rank-event-avatar');
                return art.getContext('2d').getImageData(0, 0, 152, 152).data.some(Boolean);
            }"""
        )
    elif shot.route == RADAR:
        expect(page.locator("#rank-radar .web-peer .web-dot")).to_have_count(9)
        expect(page.locator("#rank-model")).to_have_text("Qwen3.8-27B")
        expect(page.locator(".ability-legend .ability-peer")).to_have_text("DeepSeek-V3.2")
        page.locator(".rank-layout").evaluate(
            "el => window.scrollBy({top:el.getBoundingClientRect().top-6, behavior:'instant'})"
        )
    elif shot.route == BREAKOUT:
        expect(page.locator("#rank-surprise")).to_contain_text("Seedance 2.6")
        page.locator(".rank-intro").evaluate(
            "el => window.scrollBy({top:el.getBoundingClientRect().top-5, behavior:'instant'})"
        )
    elif shot.route == LOOKUP:
        expect(page.locator("#rank-filter")).to_have_value("opus5.6")
        expect(page.locator("#rank-model")).to_contain_text("Opus 5.6")
        expect(page.locator('.rank-group[data-key="webdev"]')).to_contain_text("Opus 5.6")
        expect(page.locator("#rank-explanation")).not_to_contain_text("正在匹配")
        page.locator("#rank-filter").evaluate(
            "el => el.scrollIntoView({block: 'start', behavior: 'instant'})"
        )
    elif shot.route == SIZES:
        selected = page.locator('#catalog-bands button[aria-pressed="true"]')
        expect(selected).to_have_accessible_name(re.compile("32–70B.*开源许可"))
        expect(page.locator("#catalog-list")).to_contain_text("开源许可")
        page.locator("#catalog-title").evaluate(
            "el => el.scrollIntoView({block:'start', behavior:'instant'})"
        )
    elif shot.route == BUDGET:
        expect(page.locator("#price-budget")).to_be_visible()
        expect(page.locator('#price-rows a[aria-label$="官方价格"]').first).to_be_visible()
    elif shot.route == PRICES:
        expect(page.locator("#price-params")).to_have_value("size:35B")
        expect(page.locator("#price-rows")).to_contain_text("qwen3.5-35b-a3b")
        expect(page.locator('#price-rows a[aria-label$="官方价格"]').first).to_be_visible()
    elif shot.route == SEARCH:
        expect(page.locator(".heat-tile").first).to_be_visible()
        expect(page.locator("#heat-docs a").first).to_be_visible()
    elif "mode=focus" in shot.route:
        expect(page.locator("#detail-name")).to_have_text("强化学习", timeout=15_000)
    elif "mode=" in shot.route:
        page.locator(".graph-badges button").first.wait_for()
    elif shot.route.startswith("/scenarios/"):
        expect(graph).to_have_attribute("data-signal-state", "ready")
        if "graph-day" in name and page.locator("[data-event-orbit]").is_visible():
            orbit = page.locator("[data-event-orbit]")
            expect(orbit.locator("ol a").first).to_have_attribute("href", re.compile(r".+"))
            expect(orbit.locator(".orbit-times button[aria-pressed=true]")).to_have_count(1)
            expect(orbit.locator("ol a[aria-current=true]")).to_have_count(1)
        else:
            expect(page.locator("#trend-matrix")).to_be_visible()
            if shot.route == RELATION:
                expect(page.locator("#signal-topic")).to_have_text("AI Agent")
                expect(page.locator("#signal-peer")).to_contain_text("机器人操作")
                page.locator("#signal-events a").first.wait_for(state="attached")
            elif "scope=brands" in shot.route:
                expect(page.locator('[data-signal-filter="brands"]')).to_have_attribute(
                    "aria-pressed", "true"
                )
    elif shot.route in (MATRIX, TRENDS, CURVES):
        expect(page.locator("#trend-workbench")).to_have_attribute("data-load-state", "ready")
        if shot.route == CURVES:
            expect(page.locator(".kw-plot .kw-ink")).to_have_count(3)
            page.locator(".kw-chart").evaluate(
                "el => el.scrollIntoView({block:'center', behavior:'instant'})"
            )
        if shot.route == MATRIX:
            page.locator(".trend-stage").evaluate(
                "el => el.scrollIntoView({block:'start', behavior:'instant'})"
            )
    if shot.route.startswith("/scenarios/") or shot.route == MATRIX:
        # The mist is created during idle time, after the data layer becomes
        # interactive. Wait for a painted layer even for reduced-motion shots.
        page.wait_for_function(
            """() => [...document.querySelectorAll("canvas.graph-nebula")].some(canvas => {
              if (!canvas.offsetWidth || !canvas.width || !canvas.height) return false;
              const probe = document.createElement("canvas");
              probe.width = probe.height = 32;
              const ctx = probe.getContext("2d");
              ctx.drawImage(canvas, 0, 0, 32, 32);
              return ctx.getImageData(0, 0, 32, 32).data.some((n, i) => i % 4 === 3 && n > 8);
            })""",
            timeout=15_000,
        )
    if shot.route == HEADLINE:
        expect(page.locator(".article-reading")).to_contain_text("如何核实")
        expect(page.locator(".article-reading blockquote")).to_have_count(0)
    if shot.route == ARTICLE:
        expect(page.locator('.story-diagram[data-kind="change"]')).to_be_visible()
        expect(page.locator(".story-bar-value")).to_have_text(["79%", "53%"])
        if name == "readme/article-flow":
            expect(page.locator(".story-bar-fill canvas")).to_have_count(2)
            page.wait_for_function(
                """() => [...document.querySelectorAll(".story-bar-fill canvas")].every(c => {
                    const pixels = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
                    return pixels.some((v, i) => i % 4 === 3 && v > 60);
                })"""
            )
    if shot.route == ROBOT:
        expect(page.locator('.story-diagram[data-kind="scale"]')).to_be_visible()
    if name == "design-qa/article-proof":
        proof = page.locator(".reading-proof")
        proof.locator("summary").click()
        expect(proof.locator("blockquote").first).to_be_visible()
        proof.evaluate("el => el.scrollIntoView({block: 'start', behavior: 'instant'})")
    if "/tree" in name:
        tree = page.locator("[data-reading-tree]")
        expect(tree.locator(".tree-origin")).to_have_text(
            page.locator("main h1").first.inner_text()
        )
        for weight in (0, 1, 2):
            expect(tree.locator(f'[data-more="{weight}"]').first).to_be_visible()
        if name.endswith(("tree-phone", "tree-open")):
            tree.locator("summary").first.click()
            expect(tree.locator("details[open] .tree-bud").first).to_be_visible()
        tree.evaluate("el => el.scrollIntoView({block: 'start', behavior: 'instant'})")
        expect(tree.locator(".tree-field")).to_have_attribute("data-drawn", "")
    if name == "readme/word-board":
        page.locator("[data-words-open]").click()
        expect(page.get_by_role("dialog", name="关键词榜")).to_be_visible()
        page.locator('[data-board="popular"]').click()
    if name == "readme/terminal-commands":
        field = page.get_by_role("combobox", name="终端命令输入")
        field.fill("help")
        page.locator(".terminal-exec").click()
        expect(page.locator(".terminal-line-cmd")).to_have_text("CMD:// help")
        field.fill("趋势 AI Agent,强化学习")
    page.mouse.move(0, 0)
    page.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
    if page.evaluate("document.documentElement.scrollWidth > innerWidth + 1"):
        raise ValueError(f"page overflow in {name}")


def paint_flow(page: Page, work: Path, animated: bool) -> None:
    page.evaluate((ROOT / "scripts/reading_flow.js").read_text(encoding="utf-8"))
    count = 60 if animated else 1
    tail = 8 if animated else 0
    if animated:
        now = page.evaluate("Date.now()")
        page.clock.pause_at(datetime.fromtimestamp(now / 1000 + 0.5, UTC))
    for i in range(-tail, count):
        if animated:
            page.clock.run_for(67)
        blend = max(0, (i - count + tail + 1) / tail) if animated else 0
        frame = page.evaluate(
            "args => window.renderReadingFlow(...args)", [i / count, blend, i < 0]
        )
        if i >= 0:
            (work / f"{i:03d}.png").write_bytes(base64.b64decode(frame, validate=True))


def explore_tree(page: Page, frame: int) -> None:
    """Drive a real pointer across a title, open its older links and close them."""
    branch = page.locator('.tree-branch[data-more="2"]').first
    if frame in (13, 28, 62):
        target = branch.locator(".branch-main" if frame == 13 else "summary")
        box = target.bounding_box()
        if not box:
            raise RuntimeError("missing visible branch target")
        x, y = (box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        if frame == 13:
            page.mouse.move(x, y)
        else:
            page.mouse.click(x, y)
            if branch.locator("details").evaluate("el => el.open") != (frame == 28):
                raise RuntimeError("tree toggle was not activated")
    elif frame == 70:
        page.mouse.move(0, 0)


def show_reading(page: Page, frame: int) -> None:
    """Scroll the actual article, linger over its pair of numbers and finish at the tree."""
    page.evaluate(
        """frame => {
            const main = document.querySelector("main");
            const figure = main.querySelector(".story-diagram");
            const end = main.querySelector("#source-record");
            const toY = el => main.scrollTop + el.getBoundingClientRect().top -
                main.getBoundingClientRect().top;
            const center = toY(figure) - (main.clientHeight - figure.offsetHeight) / 2;
            const finish = toY(end) + end.offsetHeight - main.clientHeight * .58;
            const ease = t => (1 - Math.cos(Math.PI * Math.max(0, Math.min(1, t)))) / 2;
            const top = center * ease((frame + 1) / 17)
                + (finish - center) * ease((frame - 38) / 17);
            main.scrollTo({top, behavior: "instant"});
        }""", frame
    )


def show_loading(page: Page, base: str, shot: Shot, work: Path) -> None:
    """Hold only the manifest for a readable demo, then release the real request."""
    page.clock.install()
    url = base + "/data/stack-trends/index.json"
    pending = []
    page.route(url, lambda route: pending.append(route))
    page.goto(base + shot.route, wait_until="domcontentloaded")
    trail = page.locator("#signal-message .site-light-trail")
    expect(trail).to_be_visible()
    page.evaluate("document.fonts.ready")
    if not pending:
        raise RuntimeError("missing trend manifest request")
    for index in range(24):
        # CSS animation time is independent of the JS frame clock.
        trail.evaluate(
            """(el, time) => {
                const effects = el.getAnimations({subtree:true});
                if (effects.length !== 2) throw Error("missing loading light");
                for (const effect of effects) { effect.pause(); effect.currentTime = time; }
            }""",
            round(1000 * index / 15),
        )
        page.screenshot(path=work / f"{index:03d}.png", caret="hide")
    for route in pending:
        route.continue_()
    page.unroute(url)
    expect(page.locator("#graph-workbench")).to_have_attribute("data-signal-state", "ready")
    expect(trail).to_be_hidden()
    if page.locator("[data-event-orbit]").is_visible():
        expect(page.locator("[data-event-orbit] ol a").first).to_have_attribute(
            "href", re.compile(r".+")
        )
    else:
        expect(page.locator("#trend-matrix")).to_be_visible()


def capture(browser: Browser, base: str, name: str, shot: Shot, directory: Path) -> None:
    desktop = shot.illustration or shot.route == CURVES
    viewport = (1440, 960) if desktop else (shot.width, shot.height)
    page = browser.new_page(
        locale="zh-CN",
        viewport={"width": viewport[0], "height": viewport[1]},
        reduced_motion="no-preference" if shot.motion else "reduce",
        timezone_id="Asia/Shanghai",
        has_touch=shot.width <= 400,
    )
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    # Serve only this Hugo tree. Never fetch external scripts, fonts or media.
    page.route(
        "**/*", lambda r: r.continue_() if r.request.url.startswith(base + "/") else r.abort()
    )
    dest = directory / (name + ".webp")
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            loading = name == "readme/graph-day-loading"
            if loading:
                show_loading(page, base, shot, work)
            else:
                prepare(page, base, name, shot)
            clip = None
            if shot.route == CURVES:
                # Only the real keyword chart, with a small margin around its title and axes.
                heading = page.locator(".kw-heading").bounding_box()
                assert heading
                clip = {
                    "x": round(heading["x"]) - 12,
                    "y": round(heading["y"]) - 14,
                    "width": shot.width,
                    "height": shot.height,
                }
            command = ["ffmpeg", "-loglevel", "error", "-y", "-threads", "2"]
            if shot.illustration:
                paint_flow(page, work, shot.motion)
                if shot.motion:
                    command += [
                        "-framerate",
                        "15",
                        "-i",
                        str(work / "%03d.png"),
                        "-c:v",
                        "libwebp_anim",
                        "-quality",
                        "76",
                        "-loop",
                        "0",
                    ]
                else:
                    command += [
                        "-i",
                        str(work / "000.png"),
                        "-frames:v",
                        "1",
                        "-c:v",
                        "libwebp",
                        "-quality",
                        "93",
                    ]
            elif shot.motion:
                # Drive the existing requestAnimationFrame loop at a constant
                # cadence, regardless of how long PNG encoding takes locally.
                now = page.evaluate("Date.now()")
                page.clock.pause_at(datetime.fromtimestamp(now / 1000 + 0.5, UTC))
                fps, frames = (15, 84) if name.endswith("/tree") else (10, 30)
                reading = name == "readme/reading-progress"
                if loading or reading:
                    fps, frames = 15, 60
                if shot.route in (RANKS, YEAR, BREAKOUT):
                    # Use the site's own replay. WAAPI uses the browser's
                    # document timeline independently of the JS frame clock.
                    if shot.route != BREAKOUT:
                        fps, frames = (15, 45) if shot.route == RANKS else (12, 144)
                    page.evaluate("""() => {
                        document.querySelector('#rank-replay').click();
                        const groups = document.querySelectorAll('#rank-movement, #rank-podium');
                        for (const el of groups) {
                            for (const animation of el.getAnimations({subtree:true})) {
                                animation.pause();
                                animation.currentTime = 0;
                            }
                        }
                    }""")
                for index in range(24 if loading else 0, frames):
                    if name.endswith("/tree"):
                        explore_tree(page, index)
                    if reading:
                        show_reading(page, index)
                    # Compress the entire real run for README playback. Do not
                    # replace the event log, rankings or animation positions.
                    # 144 frames include 18 scenes and the settled formation.
                    page.clock.run_for(345 if shot.route == YEAR else round(1000 / fps))
                    if shot.route in (RANKS, BREAKOUT):
                        page.evaluate(
                            """ms => {
                                const groups = '#rank-movement, #rank-podium';
                                for (const el of document.querySelectorAll(groups)) {
                                    for (const a of el.getAnimations({subtree:true})) {
                                        a.currentTime = ms;
                                    }
                                }
                            }""",
                            round((index + 1) * 1000 / fps),
                        )
                    if shot.route == YEAR and index in (0, frames - 1):
                        expect(page.locator("#rank-chart")).to_have_attribute(
                            "data-sequence", "history" if not index else "cruise"
                        )
                    if reading or name.endswith("/tree"):
                        page.locator(".site-reading-progress").evaluate(
                            """(el, ms) => {
                                for (const a of el.getAnimations({subtree:true})) {
                                    a.pause(); a.currentTime = ms;
                                }
                            }""", round(index * 1000 / fps)
                        )
                    if reading and index == 24:
                        expect(page.locator(".story-bar-fill canvas")).to_have_count(2)
                    if reading and index == 59:
                        expect(page.locator("[data-reading-tree]")).to_be_in_viewport()
                    page.screenshot(path=work / f"{index:03d}.png", caret="hide", clip=clip)
                command += [
                    "-framerate",
                    str(fps),
                    "-i",
                    str(work / "%03d.png"),
                    "-c:v",
                    "libwebp_anim",
                    "-quality",
                    "72" if shot.route == YEAR else "81",
                    "-loop",
                    "0",
                ]
            else:
                page.screenshot(path=work / "frame.png", caret="hide", clip=clip)
                command += [
                    "-i",
                    str(work / "frame.png"),
                    "-frames:v",
                    "1",
                    "-c:v",
                    "libwebp",
                    "-quality",
                    "90",
                ]
            if errors:
                raise RuntimeError(f"{name}: {errors}")
            out = work / "result.webp"
            subprocess.run(command + ["-compression_level", "5", str(out)], check=True)
            if shot.motion and out.read_bytes().count(b"ANMF") < 2:
                raise ValueError(f"no animated frames for {name}")
            shutil.copyfile(out, dest)
    finally:
        page.close()
    print(f"{name}  {shot.width} × {shot.height}  {dest.stat().st_size:,} bytes", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public-dir", type=Path, default=ROOT / "blog/public")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "docs/assets")
    parser.add_argument("--only", nargs="+", choices=list(SHOTS))
    args = parser.parse_args()
    public = args.public_dir.resolve()
    if not (public / "pagefind/pagefind.js").is_file():
        parser.error("build Hugo and Pagefind first")
    if not shutil.which("ffmpeg"):
        parser.error("ffmpeg is required for WebP output")
    serve = partial(LocalFiles, directory=str(public))
    with ThreadingHTTPServer(("127.0.0.1", 0), serve) as server, sync_playwright() as pw:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch()
        try:
            for name in args.only or SHOTS:
                capture(
                    browser,
                    f"http://127.0.0.1:{server.server_port}",
                    name,
                    SHOTS[name],
                    args.output_dir,
                )
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    main()
