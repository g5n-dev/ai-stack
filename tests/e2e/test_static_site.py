from __future__ import annotations

import json
import os
import re
import threading
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from collections.abc import Generator
from contextlib import nullcontext
from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from functools import partial
from html import escape
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlencode, urlparse

import pytest
from bs4 import BeautifulSoup
from playwright.sync_api import Browser, Page, Request, Route, expect, sync_playwright

ROOT = Path(__file__).resolve().parents[2]
AXE_SCRIPT = ROOT / "node_modules" / "axe-core" / "axe.min.js"


class _QuietStaticHandler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


@pytest.fixture(scope="module")
def public_dir() -> Path:
    configured = os.environ.get("AI_STACK_PUBLIC_DIR")
    if not configured:
        pytest.fail("AI_STACK_PUBLIC_DIR must point to the exact built site artifact")
    root = Path(configured).resolve()
    required = [
        root / "index.html",
        root / "search" / "index.html",
        root / "pagefind" / "pagefind.js",
    ]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        pytest.fail(f"built site artifact is incomplete: {missing}")
    return root


@pytest.fixture(scope="module")
def site_url(public_dir: Path) -> Generator[str, None, None]:
    handler = partial(_QuietStaticHandler, directory=str(public_dir))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address
    try:
        yield f"http://{host}:{port}"
    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()


@pytest.fixture(scope="module")
def browser() -> Generator[Browser, None, None]:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            yield browser
        finally:
            browser.close()


@pytest.fixture
def page(browser: Browser) -> Generator[Page, None, None]:
    context = browser.new_context(reduced_motion="reduce")
    if not AXE_SCRIPT.is_file():
        pytest.fail("npm ci must install the exact axe-core runtime before browser tests")
    context.add_init_script(path=AXE_SCRIPT)
    page = context.new_page()
    try:
        yield page
    finally:
        context.close()


# A publication-gap recovery can leave every trend window with zero topics.
# The empty state is a valid, already-contracted render ("当前筛选没有趋势信号。"),
# so status assertions accept it while interaction-heavy tests skip cleanly.
_STATUS_READY_OR_EMPTY = re.compile(r"已发现|没有趋势信号")


def _skip_when_no_trend_evidence(page: Page) -> None:
    expect(page.locator("#trend-workbench")).to_have_attribute(
        "data-load-state", "ready", timeout=15_000
    )
    if page.locator("#trend-list .trend-card__button").count() == 0:
        pytest.skip("window has no trend evidence; the empty state is valid")


def _select_first_nonempty_trend_facet(page: Page, name: str) -> str | None:
    select = page.locator(f"#trend-{name}")
    trigger = page.locator(f"#trend-{name}-trigger")
    values = select.locator('option:not([value=""])')
    if values.count() == 0:
        expect(trigger).to_be_disabled()
        return None

    expect(trigger).to_be_enabled()
    trigger.click()
    option = page.locator(
        f'#trend-{name}-listbox [role="option"]:not([data-value=""])'
    ).first
    value = option.get_attribute("data-value")
    assert value
    option.click()
    expect(trigger).to_have_attribute("aria-expanded", "false")
    return value


def _basic_wcag_violations(page: Page) -> list[str]:
    return page.evaluate(
        """
        () => {
          const violations = [];
          const html = document.documentElement;
          if (!html.lang || !html.lang.trim()) violations.push("html-lang");
          if (!document.title.trim()) violations.push("document-title");
          if (document.querySelectorAll("main").length !== 1) violations.push("one-main");
          if (document.querySelectorAll("h1").length !== 1) violations.push("one-h1");

          const ids = [...document.querySelectorAll("[id]")].map((node) => node.id);
          if (new Set(ids).size !== ids.length) violations.push("duplicate-id");

          for (const image of document.images) {
            if (!image.hasAttribute("alt")) violations.push("image-alt");
          }
          for (const control of document.querySelectorAll("input, select, textarea")) {
            if (control.type === "hidden") continue;
            const labelled = control.labels?.length > 0
              || control.hasAttribute("aria-label")
              || control.hasAttribute("aria-labelledby");
            if (!labelled) violations.push(`control-name:${control.id || control.name}`);
          }
          for (const element of document.querySelectorAll("a[href], button")) {
            const name = element.getAttribute("aria-label")
              || element.getAttribute("aria-labelledby")
              || element.textContent;
            if (!name || !name.trim()) violations.push("interactive-name");
          }
          return [...new Set(violations)];
        }
        """
    )


@pytest.mark.parametrize(
    ("route", "width"), [("/", 320), ("/posts/", 390), ("/about/", 360), ("/archive/", 1280)]
)
def test_terminal_has_one_text_line_and_a_native_caret(
    page: Page, site_url: str, route: str, width: int
) -> None:
    page.set_viewport_size({"width": width, "height": 800})
    page.goto(site_url + route, wait_until="domcontentloaded")
    prompt = page.get_by_role("combobox", name="终端命令输入")
    prompt.click()
    expect(page.locator(".terminal-suggestions")).to_be_visible()
    assert prompt.evaluate(
        """input => {
          const host = input.closest(".terminal-command-bar");
          const label = host.querySelector("label");
          const a = getComputedStyle(input), b = getComputedStyle(label);
          const center = el => el.getBoundingClientRect().top + el.offsetHeight / 2;
          const menu = host.querySelector(".terminal-suggestions").getBoundingClientRect();
          return !host.querySelector(".terminal-caret") && input.offsetHeight >= 44
            && Math.abs(center(input) - center(label)) < 1
            && a.fontFamily === b.fontFamily && a.fontSize === b.fontSize
            && a.lineHeight === b.lineHeight && a.caretColor !== "rgba(0, 0, 0, 0)"
            && menu.left >= 0 && menu.right <= innerWidth && menu.bottom < center(input);
        }"""
    )
    long_text = "search " + "中英 Agent 🚀 " * 16
    prompt.fill(long_text)
    prompt.press("End")
    page.wait_for_function("document.querySelector('.terminal-input').scrollLeft > 0")
    prompt.press("Home")
    prompt.press("Shift+ArrowRight")
    page.keyboard.insert_text("S")
    expect(prompt).to_have_value("S" + long_text[1:])
    prompt.fill("hel")
    prompt.press("Tab")
    expect(prompt).to_have_value("help ")
    expect(prompt).to_have_attribute("aria-expanded", "false")
    page.locator(".terminal-exec").click()
    expect(prompt).to_be_focused()
    expect(page.locator(".terminal-line-cmd")).to_have_text("CMD:// help")
    expect(page.locator(".terminal-overlay")).to_be_visible()


def test_terminal_composition_suggestions_and_history(page: Page, site_url: str) -> None:
    page.goto(site_url + "/", wait_until="domcontentloaded")
    field = page.locator(".terminal-input")
    field.click()
    # Exercise the actual Chromium IME pre-edit and commit events.
    session = page.context.new_cdp_session(page)
    session.send(
        "Input.imeSetComposition", {"text": "bang", "selectionStart": 4, "selectionEnd": 4}
    )
    expect(field).to_have_attribute("aria-expanded", "false")
    field.dispatch_event("keydown", {"key": "Enter", "isComposing": True})
    expect(page.locator(".terminal-line-cmd")).to_have_count(0)
    session.send("Input.insertText", {"text": "帮助"})
    expect(field).to_have_value("帮助")
    field.press("Enter")
    expect(page.locator(".terminal-line-cmd")).to_have_text("CMD:// 帮助")
    field.fill("open 0")
    field.press("Enter")
    expect(page.locator(".terminal-line-err")).to_be_visible()
    field.fill("search 草稿")
    for key, value in (
        ("ArrowUp", "open 0"),
        ("ArrowUp", "帮助"),
        ("ArrowDown", "open 0"),
        ("ArrowDown", "search 草稿"),
    ):
        field.press(key)
        expect(field).to_have_value(value)
    field.fill("clear")
    field.press("Enter")
    expect(page.locator(".terminal-overlay")).to_be_hidden()
    field.fill("h")
    field.press("ArrowDown")
    selected = page.locator('.terminal-suggestion[aria-selected="true"] strong').inner_text()
    field.press("Enter")
    expect(field).to_have_value(selected + " ")
    expect(page.locator(".terminal-overlay")).to_be_hidden()
    session.detach()


def test_terminal_routes_words_to_search_trends_and_graph(page: Page, site_url: str) -> None:
    def execute(text: str) -> None:
        field = page.locator("#terminal-input")
        field.fill(text)
        field.press("Enter")

    page.goto(site_url + "/posts/", wait_until="domcontentloaded")
    rows = page.locator(".posts-month-group tbody tr")
    original = page.locator("#posts-count").inner_text()
    execute("筛选 x-nonexistent-subject-x")
    expect(page.locator("#posts-count")).to_have_text("0")
    expect(page.locator("#posts-empty")).to_be_visible()
    expect(rows.first).to_be_hidden()
    execute("filter")
    expect(page.locator("#posts-count")).to_have_text(original)
    expect(rows.first).to_be_visible()
    assert "q" not in parse_qs(urlparse(page.url).query)
    execute("搜索 VideoGPA")
    expect(page.locator("#search-query")).to_have_value("VideoGPA")
    expect(page.locator("#search-results")).to_contain_text("VideoGPA", timeout=15_000)
    page.locator('button[type="reset"]').click()
    expect(page.locator("#search-query")).to_have_value("")
    assert "q" not in parse_qs(urlparse(page.url).query)
    page.goto(site_url + "/", wait_until="domcontentloaded")
    execute("趋势 A,B,C,D,E")
    expect(page.locator(".terminal-line-err")).to_contain_text("最多对比 4 个词")
    execute("趋势 GPT-6.3，OpenAI,AI Agent")
    expect(page.locator("[data-kw-body]")).to_be_visible()
    assert parse_qs(urlparse(page.url).query)["word"] == ["GPT-6.3", "OpenAI", "AI Agent"]
    page.goto(site_url + "/about/", wait_until="domcontentloaded")
    execute("图谱 搜索 GPT-6.3")
    expect(page.locator("#signal-query")).to_have_value("GPT-6.3")
    assert parse_qs(urlparse(page.url).query)["query"] == ["GPT-6.3"]


def test_missing_page_can_search_the_archive(page: Page, site_url: str) -> None:
    page.set_viewport_size({"width": 320, "height": 700})
    page.goto(site_url + "/404.html", wait_until="domcontentloaded")
    field = page.get_by_role("searchbox", name="站内关键词")
    expect(field).to_have_css("font-size", "16px")
    field.fill("VideoGPA")
    field.press("Enter")
    expect(page.locator("#search-query")).to_have_value("VideoGPA")
    expect(page.locator("#search-results")).to_contain_text("VideoGPA", timeout=15_000)
    assert urlparse(page.url).path == "/search/"


def test_search_is_keyboard_operable_filtered_and_same_origin(page: Page, site_url: str) -> None:
    external_requests: list[str] = []

    def record_external_request(request: Request) -> None:
        url = request.url
        if urlparse(url).netloc != urlparse(site_url).netloc:
            external_requests.append(url)

    page.on("request", record_external_request)
    response = page.goto(f"{site_url}/search/", wait_until="networkidle")
    assert response is not None and response.ok

    page.keyboard.press("Tab")
    expect(page.locator('a[href="#search-query"]')).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator("#search-query")).to_be_focused()

    expect(page.locator("#search-source option")).not_to_have_count(1, timeout=15_000)
    page.locator("#search-query").fill("VideoGPA")
    page.locator("#search-filter-toggle").click()
    page.locator("#search-source-trigger").click()
    page.locator(
        '#search-source-listbox [role="option"][data-value="arxiv"]'
    ).click()
    page.locator("#search-query").focus()
    page.keyboard.press("Enter")

    expect(page.locator("#search-status")).to_contain_text("找到", timeout=15_000)
    expect(page.locator("#search-results li").first).to_be_visible()
    expect(page.locator("#search-results li").first).to_contain_text("VideoGPA")

    # Reuse a term present in the verified abstract; UCF-101 was only present
    # in an older generated draft and is intentionally not reintroduced as an
    # unsupported claim.
    page.locator("#search-query").fill("VideoGPA")
    page.keyboard.press("Enter")
    expect(page.locator("#search-status")).to_contain_text("找到", timeout=15_000)
    expect(page.locator("#search-results")).to_contain_text("VideoGPA")
    assert external_requests == []


def test_search_heat_links_real_intersections_without_loading_pagefind(
    page: Page, site_url: str, public_dir: Path
) -> None:
    requests = []
    page.on("request", lambda request: requests.append(urlparse(request.url).path))
    page.goto(site_url + "/search/", wait_until="networkidle")
    heat = page.locator("#search-heat")
    if heat.count() == 0:
        # A fixture without a usable trend window still supports full-text search.
        expect(page.locator("#search-query")).to_be_visible()
        return
    expect(heat).to_be_visible()
    entries = json.loads(heat.get_attribute("data-entries") or "[]")
    by_url = {row["url"]: row for row in entries}
    assert entries and len(by_url) == len(entries)
    for url in by_url:
        assert re.fullmatch(r"/posts/[^/?#]+/", url)
        assert (public_dir / unquote(url).lstrip("/") / "index.html").is_file()
    tiles = heat.locator(".heat-tile")
    first = tiles.first
    term = first.locator(".heat-tile__name").inner_text()
    expected = {url for url, row in by_url.items() if term in row["terms"]}
    expect(first.locator(".heat-tile__count")).to_have_text(f"{len(expected)} 篇")
    first.focus()
    page.keyboard.press("Enter")
    expect(first).to_have_attribute("aria-pressed", "true")
    second = tiles.and_(page.locator('[aria-pressed=false][aria-disabled=false]'))
    if second.count():
        word = second.first.locator(".heat-tile__name").inner_text()
        second.first.click()
        expected = {url for url in expected if word in by_url[url]["terms"]}
        assert set(parse_qs(urlparse(page.url).query)["hot"]) == {term, word}
        page.reload(wait_until="networkidle")
    expect(heat.locator("#heat-count")).to_have_text(f"{len(expected)} 篇")
    links = heat.locator("#heat-docs a")
    actual = set()
    while True:
        for link in links.all():
            href = link.get_attribute("href")
            assert href in expected and href not in actual
            actual.add(href)
        if not heat.locator("#heat-next").is_enabled():
            break
        heat.locator("#heat-next").click()
    assert actual == expected
    assert not any(path.startswith("/pagefind/") for path in requests)
    href = links.first.get_attribute("href")
    links.first.click()
    assert unquote(urlparse(page.url).path) == unquote(href)
    expect(page.locator("h1")).to_be_visible()


def test_heat_shows_source_lines_and_keeps_brand_links_shareable(page: Page, site_url: str) -> None:
    page.goto(site_url + "/search/", wait_until="networkidle")
    heat = page.locator("#search-heat")
    if not heat.count():
        return
    entries = json.loads(heat.get_attribute("data-entries") or "[]")
    brands = set(json.loads(heat.get_attribute("data-brands") or "[]"))
    counts = Counter(t for row in entries for t in set(row["terms"]))
    subjects = set(counts) - brands
    terms = heat.locator(".heat-tile__name").all_text_contents()
    assert [counts[t] for t in terms] == sorted(
        (counts[t] for t in subjects or counts), reverse=True
    )[:16]
    if subjects:
        assert not brands.intersection(terms)
    buttons = heat.locator(".heat-brand")
    separate = buttons.evaluate_all("els => els.map(b => b.dataset.term)")
    assert set(separate) == set(counts) - subjects - set(terms)
    assert all(not row["excerpt"] for row in entries if row["level"] == "仅标题")
    by_url = {row["url"]: row for row in entries}
    for link in heat.locator("#heat-docs a").all():
        row = by_url[link.get_attribute("href")]
        if row["excerpt"]:
            expect(link.locator(".heat-doc__quote")).to_have_text(row["excerpt"])
            label = "转写" if row["rewrite"] else "原文"
            expect(link.locator(".heat-doc__label")).to_have_text(label)
        else:
            expect(link.locator(".heat-doc__quote")).to_have_count(0)
    if not separate:
        return
    brand = separate[0]
    buttons.first.click()
    expected = {row["url"] for row in entries if brand in row["terms"]}
    expect(heat.locator("#heat-count")).to_have_text(f"{len(expected)} 篇")
    chosen = {brand}
    enabled = heat.locator('.heat-tile[aria-disabled="false"]')
    if enabled.count():
        word = enabled.first.get_attribute("data-term")
        enabled.first.click()
        chosen.add(word)
        expected = {url for url in expected if word in by_url[url]["terms"]}
    page.reload(wait_until="networkidle")
    assert set(parse_qs(urlparse(page.url).query)["hot"]) == chosen
    expect(buttons.first).to_have_attribute("aria-pressed", "true")
    expect(heat.locator("#heat-count")).to_have_text(f"{len(expected)} 篇")
    assert {a.get_attribute("href") for a in heat.locator("#heat-docs a").all()} <= expected
    heat.locator("#heat-clear").click()
    expect(buttons.first).to_have_attribute("aria-pressed", "false")


def test_search_heat_intersects_pagefind_before_limiting_the_page(
    page: Page, site_url: str, public_dir: Path
) -> None:
    page.goto(site_url + "/search/", wait_until="networkidle")
    heat = page.locator("#search-heat")
    if not heat.count():
        return
    entries = json.loads(heat.get_attribute("data-entries") or "[]")
    tile = heat.locator(".heat-tile").first
    term = tile.locator(".heat-tile__name").inner_text()
    urls = {unquote(item["url"]) for item in entries if term in item["terms"]}
    catalog = json.loads((public_dir / "pagefind/catalog.json").read_text(encoding="utf-8"))
    lookup = {unquote(item["url"]): item["source"] for item in catalog["records"].values()}
    source = Counter(lookup[url] for url in urls).most_common(1)[0][0]
    subset = {url for url in urls if lookup[url] == source}
    tile.click()
    page.locator("#search-query").focus()
    page.locator("#search-filter-toggle").click()
    page.locator("#search-source-trigger").click()
    page.locator(f'#search-source-listbox [role=option][data-value="{source}"]').click()
    page.locator("#search-submit").click()
    expect(page.locator("#search-status")).to_contain_text(f"找到 {len(subset)} 条", timeout=15000)
    expect(page.locator("#search-scope")).to_contain_text(term)
    links = page.locator("#search-results a")
    expect(links).to_have_count(min(20, len(subset)))
    assert all(unquote(link.get_attribute("href")) in subset for link in links.all())
    page.locator("#search-scope button").click()
    expect(page.locator("#search-scope")).to_be_hidden()
    count = sum(s == source for s in lookup.values())
    expect(page.locator("#search-status")).to_contain_text(f"找到 {count} 条")
    page.locator('#search-form [type="reset"]').click()
    expect(heat).to_be_visible()
    expect(tile).to_have_attribute("aria-pressed", "false")


def test_search_heat_mobile_jump_and_reset(page: Page, site_url: str) -> None:
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(site_url + "/search/", wait_until="networkidle")
    if not page.locator("#search-heat").count():
        return
    tiles = page.locator(".heat-tile")
    if tiles.count() > 8:
        expect(tiles.nth(8)).to_be_hidden()
        page.locator("#heat-more").click()
        expect(tiles.nth(8)).to_be_visible()
        page.locator("#heat-more").click()
    tiles.first.click()
    page.locator("#heat-jump").click()
    expect(page.locator("#heat-docs a").first).to_be_in_viewport()
    page.locator("#heat-clear").click()
    expect(tiles.first).to_have_attribute("aria-pressed", "false")
    assert "hot" not in parse_qs(urlparse(page.url).query)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def test_search_page_passes_basic_automated_wcag_checks(page: Page, site_url: str) -> None:
    response = page.goto(f"{site_url}/search/", wait_until="domcontentloaded")
    assert response is not None and response.ok

    assert _basic_wcag_violations(page) == []
    violations = page.evaluate(
        """
        async () => {
          const result = await axe.run(document, {
            runOnly: {
              type: "tag",
              values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"],
            },
          });
          return result.violations.map((violation) => ({
            id: violation.id,
            impact: violation.impact,
            targets: violation.nodes.map((node) => node.target),
          }));
        }
        """
    )
    assert violations == []


def test_model_heat_uses_two_equal_windows_and_search_shortcuts(page: Page, site_url: str) -> None:
    requests = []
    page.on("request", lambda r: requests.append(urlparse(r.url).path))
    page.goto(f"{site_url}/models/?board=heat")
    panel = page.locator("#rank-board")
    expect(panel).to_be_visible()
    snapshot = json.loads(panel.get_attribute("data-window") or "{}")
    end = snapshot["end"]
    articles = snapshot["articles"]
    assert len({row["url"] for row in articles}) == len(articles)
    assert all(row["url"].startswith("/posts/") for row in articles)
    expected = {}
    for days in (30, 7):
        page.locator("#rank-options").get_by_text(f"{days} 天", exact=True).click()
        start = end - days * 86400
        now = Counter(
            name for doc in articles if start <= doc["at"] <= end for name in set(doc["models"])
        )
        previous = Counter(
            name
            for doc in articles
            if start - days * 86400 <= doc["at"] < start
            for name in set(doc["models"])
        )
        expected[days] = sorted(now, key=lambda name: (-now[name], name.casefold()))
        assert page.locator(".rank-name").all_text_contents() == expected[days]
        assert page.locator(".rank-value").all_text_contents() == [
            f"{now[name]} 篇" for name in expected[days]
        ]
        assert page.locator(".rank-delta").all_text_contents() == [
            f"{now[k] - previous[k]:+d}".replace("-", "−") if now[k] != previous[k] else "持平"
            for k in expected[days]
        ]
        if now:
            assert page.locator(".rank-spark").first.locator("i").count() == days
            expect(page.locator("#rank-links a").first).to_have_attribute(
                "href", re.compile("^/posts/")
            )
        else:
            expect(page.locator("#rank-empty")).to_be_visible()
    assert not any(path.startswith("/pagefind/") for path in requests)
    page.goto(f"{site_url}/search/")
    preview = page.locator(".model-preview")
    if not preview.count():
        assert not page.locator("#search-heat").count()
        return
    for days, period in ((30, "month"), (7, "week")):
        preview.locator(f'label[for="preview-{period}"]').click()
        visible = preview.locator(".model-preview__links:visible")
        expect(visible).to_have_attribute("data-period", str(days))
        assert visible.locator("strong").all_text_contents() == expected[days][:3]
        for index, name in enumerate(expected[days][:3]):
            href = visible.locator("a").nth(index).get_attribute("href") or ""
            assert parse_qs(urlparse(href).query) == {
                "board": ["heat"],
                "days": [str(days)],
                "model": [name],
            }
    if expected[7]:
        preview.locator(".model-preview__links:visible a").last.click()
        expect(page.locator("#rank-model")).to_have_text(expected[7][:3][-1])
        expect(page.locator('#rank-options [aria-pressed="true"]')).to_have_text("7 天")


def test_model_boards_use_published_scores_and_local_evidence(page: Page, site_url: str) -> None:
    requests = []
    page.on("request", lambda request: requests.append(request.url))
    page.goto(f"{site_url}/models/")
    panel = page.locator("#rank-board")
    expect(panel).to_have_attribute("data-mode", "arena")
    expect(page.locator('#rank-controls [aria-current="page"]')).to_have_text("公开评测")
    assert page.locator(".rank-task").count() == 4
    assert not page.locator(".rank-orbit").evaluate_all(
        "els => els.some(e => !e.getContext('2d').getImageData(0,0,e.width,e.height)"
        ".data.some(x => x > 0))"
    )
    assert _basic_wcag_violations(page) == []
    scores = json.loads((ROOT / "blog/data/model_benchmarks.json").read_bytes())
    for data in scores.values():
        if len(data.get("past_weeks", [])) > 1:
            published = datetime.fromisoformat(data["as_of"])
            monday = (published - timedelta(days=published.weekday())).date().isoformat()
            data["past_weeks"] = [p for p in data["past_weeks"] if p["as_of"] < monday][-1:]
    assert json.loads(panel.get_attribute("data-scores") or "{}") == scores
    tasks = json.loads(panel.get_attribute("data-tasks") or "[]")
    assert {t["key"] for t in tasks} == set(scores)
    for task in tasks:
        key = task["key"]
        page.locator(f'[data-rank-group="{task["group"]}"]').click()
        choice = page.locator("#rank-options button", has_text=task["label"])
        choice.click()
        expect(panel).to_have_attribute("data-mode", key)
        expect(page.locator("#rank-caption a").first).to_have_attribute("href", task["url"])
        expect(page.locator("#rank-explainer")).to_have_text(task["description"])
        if task.get("method"):
            expect(page.locator("#rank-caption a").last).to_have_attribute("href", task["method"])
        expect(page.locator("#rank-caption")).to_contain_text(scores[key]["as_of"])
        expect(page.locator("#rank-caption")).to_contain_text(
            "越低越好" if task.get("lower") else "越高越好"
        )
        assert ("沿用" in page.locator("#rank-caption").inner_text()) == scores[key]["retained"]
        expected = scores[key]["rows"]
        expect(page.locator(".rank-entry")).to_have_count(min(len(expected), 25))
        if len(expected) > 25:
            page.locator("#rank-all").click()
        actual = page.locator(".rank-entry").evaluate_all(
            """rows => rows.map(row => [row.dataset.model,
              row.querySelector('.rank-value').textContent, !!row.querySelector('small'),
              row.querySelector('.rank-value').title])"""
        )
        assert len(actual) == len(expected)
        for row, (name, value, annotated, source_score) in zip(expected, actual, strict=True):
            assert name == row["name"]
            assert annotated == bool(
                row.get("author") or row.get("preliminary") or row.get("team_checked")
            )
            assert value.endswith("%") == (task["unit"] == "%")
            exact = Decimal(str(row["score"]))
            assert Decimal(source_score.rstrip("%")) == exact
            assert Decimal(value.replace(",", "").rstrip("%")) == exact.quantize(
                Decimal("0.0001"), rounding=ROUND_HALF_UP
            )
        assert page.locator(".rank-winner__name").all_text_contents() == [
            r["name"] for r in expected[:3]
        ]
        assert page.locator(".rank-winner__result b").all_text_contents() == [
            r[1] for r in actual[:3]
        ]
        page.locator(".rank-winner").nth(1).click()
        expect(page.locator("#rank-model")).to_have_text(expected[1]["name"])
        assert parse_qs(urlparse(page.url).query)["model"] == [expected[1]["name"]]
        expect(page.locator("#rank-explanation")).not_to_contain_text("正在匹配")
        assert "暂时无法读取" not in page.locator("#rank-explanation").text_content()
        for url in page.locator("#rank-links a").evaluate_all(
            "xs => xs.map(x => x.getAttribute('href'))"
        ):
            assert url.startswith("/posts/")
        if "url" in expected[1]:
            expect(page.locator(".rank-outbound a").last).to_have_attribute(
                "href", expected[1]["url"]
            )
        page.go_back()
        expect(page.locator("#rank-model")).to_have_text(expected[0]["name"])
    assert f"{site_url}/pagefind/catalog.json" not in requests
    assert any("/models/reading/" in url for url in requests)
    assert all(url.startswith(site_url + "/") for url in requests)
    assert _basic_wcag_violations(page) == []


def _serve_scores(page: Page, site_url: str, public_dir: Path, scores: dict) -> None:
    html = (public_dir / "models/index.html").read_text()
    fixture = re.sub(
        r"""data-scores=(["']).*?\1""",
        lambda _: f'data-scores="{escape(json.dumps(scores))}"',
        html,
        count=1,
        flags=re.DOTALL,
    )
    page.route(
        re.compile(rf"^{re.escape(site_url)}/models/(?:\?.*)?$"),
        lambda route: route.fulfill(body=fixture, content_type="text/html; charset=utf-8"),
    )


def _cost_fixture(page: Page, site_url: str, public_dir: Path) -> None:
    """Keep testing price controls on days when only the score export is available."""
    scores = json.loads((ROOT / "blog/data/model_benchmarks.json").read_bytes())
    if "cost_unit" not in scores["arena"]:
        _with_costs(scores["arena"])
        _serve_scores(page, site_url, public_dir, scores)


def _with_costs(board: dict) -> None:
    if "cost_unit" in board:
        return
    board.pop("arena_export")
    board["cost_unit"] = "task"
    for i, row in enumerate(board["rows"]):
        token = f"fixture-{i}"
        row["url"] = "https://arena.ai/leaderboard/chat/text/models/" + token
        row["p50_usd"] = None if i % 8 == 0 else (i % 3 + 1) / 100
        if "record" in row:
            row["record"] = token


def test_model_board_distinguishes_rechecked_scores_on_small_screens(
    page: Page, site_url: str, public_dir: Path
) -> None:
    from scripts import arena_export

    scores = json.loads((ROOT / "blog/data/model_benchmarks.json").read_bytes())
    board = scores["arena"]
    _with_costs(board)
    board["arena_export"] = arena_export.publication(
        "arena", "d" * 40, board["as_of"], board["checked"]
    )
    board["retained"] = True
    _serve_scores(page, site_url, public_dir, scores)
    page.set_viewport_size({"width": 320, "height": 740})
    page.goto(f"{site_url}/models/?board=arena")
    label = "成本沿用 " + board["checked"]
    current = page.locator(".rank-task:has([aria-pressed=true]) .rank-stamp")
    expect(current).to_have_text(label)
    expect(page.locator("#rank-caption")).to_contain_text(label)
    expect(page.locator("#rank-source")).to_contain_text("分数核验 " + board["checked"])
    expect(page.locator('[data-sort="price"]')).to_be_visible()
    expect(page.locator(".pulse-hero [data-motion-toggle]")).to_have_count(0)
    expect(page.locator(".model-request")).to_have_attribute(
        "href", "https://github.com/g5n-dev/ai-stack/issues/new?template=model.yml"
    )
    # The CSS arrives in the initial page. The annual stylesheet stays lazy.
    assert not page.locator('head link[rel="stylesheet"]').count()
    for width in (320, 360, 390, 760):
        page.set_viewport_size({"width": width, "height": 740})
        assert page.evaluate("""() => {
          const button = document.querySelector('.model-request').getBoundingClientRect();
          const text = new Range();
          text.selectNodeContents(document.querySelector('.pulse-hero .site-page-lead'));
          return document.documentElement.scrollWidth <= innerWidth &&
            [...text.getClientRects()].every(r => r.right <= button.left ||
                r.bottom <= button.top || r.top >= button.bottom);
        }"""), width


def test_public_export_shows_its_basis_without_old_prices(
    page: Page, site_url: str, public_dir: Path
) -> None:
    from scripts import arena_export

    scores = json.loads((ROOT / "blog/data/model_benchmarks.json").read_bytes())
    board = scores["arena"]
    board.pop("cost_unit", None)
    board["arena_export"] = arena_export.publication(
        "arena", "c" * 40, board["as_of"], board["checked"]
    )
    board["retained"] = False
    for row in board["rows"]:
        row.pop("url", None)
        row.pop("p50_usd", None)
        row.pop("preliminary", None)
    for field in ("previous", "past_weeks"):
        board.pop(field, None)
    _serve_scores(page, site_url, public_dir, scores)
    page.set_viewport_size({"width": 320, "height": 720})
    page.goto(f"{site_url}/models/?board=arena")
    expect(page.locator("#rank-caption")).to_contain_text("数据集发布")
    expect(page.locator("#rank-caption a", has_text="分数来源")).to_have_attribute(
        "href", board["arena_export"]["url"]
    )
    expect(page.locator(".rank-winner__name").first).to_have_text(board["rows"][0]["name"])
    expect(page.locator('[data-sort="price"]')).to_be_hidden()
    expect(page.locator(".rank-cost,.rank-observed")).to_have_count(0)
    expect(page.locator(".rank-outbound a", has_text="模型资料")).to_have_count(0)
    expect(page.locator("#rank-note")).to_contain_text("未提供逐项成本")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def _model_movement(
    page: Page, site_url: str, public_dir: Path, *, defending: bool = False
) -> tuple[list[dict], str]:
    # Use a fixed comparison in this browser only. Future source updates may
    # have no new entrants. Keep the published order, links and scores intact.
    scores = json.loads((ROOT / "blog/data/model_benchmarks.json").read_bytes())
    board = scores["arena"]
    rows = board["rows"]
    published = datetime.fromisoformat(board["as_of"])
    day = (published - timedelta(days=published.weekday() + 1)).date().isoformat()
    missing = {"url": "/models/prior-only", "name": "prior-only"}
    before = (
        [rows[0], rows[2], rows[1], missing, *rows[4:]]
        if defending
        else [rows[1], rows[0], missing, *rows[3:]]
    )
    board["previous"] = {
        "source": "snapshot" if board.get("cost_unit") else "archive",
        "edition": board["edition"],
        "as_of": day,
        "rows": [
            [r["url"].rsplit("/", 1)[1] if board.get("cost_unit") else r["name"], rows[i]["score"]]
            for i, r in enumerate(before)
        ],
    }
    board.pop("past_weeks", None)
    scores["asr-zh"].pop("previous", None)
    scores["asr-zh"].pop("past_weeks", None)
    _serve_scores(page, site_url, public_dir, scores)
    return rows, day


def test_model_movement_filters_keep_real_places_and_honor_motion(
    page: Page, site_url: str, public_dir: Path
) -> None:
    rows, day = _model_movement(page, site_url, public_dir)
    page.set_viewport_size({"width": 360, "height": 780})
    page.goto(f"{site_url}/models/")
    expect(page.locator("#rank-period")).to_contain_text(day)
    expect(page.locator('.rank-winner[data-win="crown"] .rank-badge')).to_have_text("登顶")
    expect(page.locator(".rank-arm:visible")).to_have_count(0)
    lanes = page.locator(".rank-lane")
    expect(lanes).to_have_count(3)
    expect(page.locator("#rank-replay")).to_be_hidden()
    for i, key in enumerate(("up", "down", "new")):
        lane = page.locator(f'.rank-lane[data-move="{key}"]')
        expect(lane).to_be_visible()
        expect(lane.locator("strong")).to_have_text(rows[i]["name"])
        lane.press("Enter")
        expect(page.locator(".rank-entry:focus")).to_have_attribute("data-position", str(i + 1))
        expect(page.locator("#rank-model")).to_have_text(rows[i]["name"])
        expect(page.locator(".rank-history")).to_have_attribute("data-move", key)
        expect(page.locator("#rank-rows .rank-entry")).to_have_count(1)
        assert parse_qs(urlparse(page.url).query)["move"] == [key]
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    expect(page.locator(".rank-history")).to_contain_text("未上榜")
    expect(page.locator('.rank-lane[data-move="new"]')).to_contain_text("新晋前十")
    page.go_back()
    expect(page.locator(".rank-history")).to_have_attribute("data-move", "down")
    page.go_forward()
    expect(page.locator(".rank-history")).to_have_attribute("data-move", "new")
    page.locator("#rank-filter").fill("no-such-version-000001")
    expect(page.locator("#rank-filter-empty")).to_be_visible()
    page.locator("#rank-filter-clear").click()
    assert "move" not in parse_qs(urlparse(page.url).query)
    expect(page.locator("#rank-unmatched")).to_be_visible()
    page.locator("#rank-filter").fill("")
    expect(page.locator(".rank-entry")).to_have_count(25)
    page.emulate_media(reduced_motion="no-preference")
    replay = page.locator("#rank-replay")
    replay.click()
    assert page.locator("#rank-movement").evaluate(
        "e => e.getAnimations({subtree:true}).length > 0"
    )
    lane = lanes.first
    canvas = lane.locator("canvas")
    assert canvas.evaluate("c => c.width * c.height > 0 && c.width <= 2 * c.clientWidth")
    frame = canvas.evaluate("c => c.toDataURL()")
    page.wait_for_function(
        "last => document.querySelector('.rank-flight').toDataURL() !== last", arg=frame
    )
    page.emulate_media(reduced_motion="reduce")
    expect(replay).to_be_hidden()
    assert page.locator("#rank-movement").evaluate("e => !e.getAnimations({subtree:true}).length")
    page.locator('[data-rank-group="语音"]').click()
    page.locator('.rank-task[data-key="asr-zh"] button').click()
    expect(page.locator("#rank-period")).to_contain_text("暂无可比")
    expect(page.locator("#rank-lanes")).to_be_hidden()
    expect(page.locator("#rank-filters")).to_be_hidden()
    expect(page.locator(".rank-shift")).to_have_count(0)


def test_model_cards_and_names_fly_on_entry_and_only_a_defender_flexes(
    page: Page, site_url: str, public_dir: Path
) -> None:
    _model_movement(page, site_url, public_dir, defending=True)
    page.set_viewport_size({"width": 1280, "height": 920})
    page.emulate_media(reduced_motion="no-preference")
    # Inspect native keyframes on the actual visible nodes. Avoid taking a
    # screenshot at a prescribed millisecond on a shared CI runner.
    page.add_init_script("""
        const original = Element.prototype.animate;
        window.flights = [];
        Element.prototype.animate = function (...args) {
          const animation = original.apply(this, args);
          const frames = animation.effect.getKeyframes();
          const lane = this.closest('.rank-lane');
          const node = this.matches('.rank-lane') ? 'lane'
            : this.matches('.rank-lane strong') ? 'name'
            : this.matches('.rank-arm') ? 'arm'
            : this.matches('.rank-trophy') ? 'cup'
            : this.matches('#rank-rows li') ? 'row' : '';
          if (node) window.flights.push({
            node, direction: lane?.dataset.move || this.dataset.direction,
            poses: frames.map(f => f.transform || ''),
          });
          return animation;
        };
    """)
    page.goto(f"{site_url}/models/")
    expect(page.locator('#rank-periods [aria-pressed="true"]')).to_have_text("周榜")
    expect(page.locator('.rank-winner[data-win="defend"] .rank-badge')).to_have_text("卫冕")
    page.locator("#rank-podium").scroll_into_view_if_needed()
    page.wait_for_function("() => window.flights.filter(f => f.node === 'arm').length === 2")
    flights = page.evaluate("flights")
    for node in ("lane", "name"):
        paths = {f["direction"]: f["poses"] for f in flights if f["node"] == node}
        assert re.match(r"translateY\([1-9]", paths["up"][0])
        assert re.match(r"translateY\(-", paths["down"][0])
        assert re.match(r"translateY\([1-9]", paths["new"][0])
        assert all(path[-1] == "none" for path in paths.values())
    arms = [f["poses"] for f in flights if f["node"] == "arm"]
    assert arms[0][0] != arms[1][0] and all(len(set(poses)) >= 5 for poses in arms)
    assert sum(f["node"] == "cup" for f in flights) == 1
    page.locator("#rank-rows li").nth(2).scroll_into_view_if_needed()
    page.wait_for_function(
        "() => window.flights.some(f => f.node === 'row' && f.direction === 'down')"
    )
    page.emulate_media(reduced_motion="reduce")
    expect(page.locator("#rank-replay")).to_be_hidden()
    expect(page.locator("#rank-rows .is-flying")).to_have_count(0)


def test_model_year_draws_real_points_can_be_scrubbed_replayed_and_paused(
    page: Page, site_url: str
) -> None:
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(f"{site_url}/models/?board=arena&period=year&year=2026")
    panel = page.locator("#rank-chart")
    expect(panel).to_have_attribute("data-phase", "ready")
    expect(page.locator("#rank-podium")).to_be_hidden()
    expect(page.locator("#rank-lanes")).to_be_hidden()
    canvas = page.locator("#rank-curve")
    dates = page.locator("#rank-year-day")
    last = dates.inner_text()
    assert int(canvas.get_attribute("aria-valuemax") or "0") >= 90
    assert canvas.evaluate("c => c.width <= 2*c.clientWidth && c.width > 0")
    canvas.press("Home")
    expect(dates).to_have_text("2026-01-09")
    expect(canvas).to_have_attribute("aria-valuenow", "1")
    expect(page.locator("#rank-year-leader strong")).to_have_text("gemini-3-pro")
    canvas.hover(position={"x": 37, "y": 82})
    page.locator("#rank-year-leader").click()
    expect(dates).to_have_text("2026-01-09")
    assert "track" not in parse_qs(urlparse(page.url).query)
    expect(page.locator("#rank-event-title")).to_have_text("gemini-3-pro")
    expect(page.locator("#rank-chart-key button")).to_have_count(5)
    expect(page.locator("#rank-chart-key button").first).to_have_attribute("aria-pressed", "true")
    expect(page.locator("#rank-year-count")).to_contain_text("每系一款")
    canvas.press("ArrowRight")
    expect(canvas).to_have_attribute("aria-valuenow", "2")
    canvas.press("Escape")
    expect(dates).to_have_text(last)
    canvas.press("Home")
    canvas.press("End")
    expect(dates).to_have_text(last)
    button = page.locator("#rank-chart-key button").first
    button.click()
    expect(button).to_have_attribute("aria-pressed", "true")
    button.click()
    expect(button).to_have_attribute("aria-pressed", "false")
    page.locator("#rank-year-filters").click()
    picker = page.locator("#rank-year-pick")
    picker.fill("opus4.6")
    picker.press("Enter")
    expect(button.locator("strong")).to_contain_text(re.compile("opus", re.IGNORECASE))
    assert parse_qs(urlparse(page.url).query)["track"] == [picker.input_value()]
    assert page.locator("#rank-year-hints option").count() <= 12
    page.emulate_media(reduced_motion="no-preference")
    page.locator("#rank-replay").click()
    expect(panel).to_have_attribute("data-phase", "drawing")
    frame = canvas.evaluate("c => c.toDataURL()")
    page.wait_for_function(
        "s => document.querySelector('#rank-curve').toDataURL() !== s", arg=frame
    )
    page.emulate_media(reduced_motion="reduce")
    expect(panel).to_have_attribute("data-phase", "ready")
    expect(dates).to_have_text(last)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator('[data-period="week"]').click()
    expect(page.locator("#rank-annual")).to_be_hidden()
    expect(page.locator("#rank-podium")).to_be_visible()
    assert "track" not in parse_qs(urlparse(page.url).query)
    page.locator('[data-period="recent"]').click()
    expect(page.locator("#rank-movement")).to_have_attribute("data-cadence", "recent")
    assert errors == []


def test_annual_relay_uses_published_ranks_and_allows_cast_selection(
    page: Page, site_url: str
) -> None:
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(f"{site_url}/models/?board=arena&period=year&year=2026&track=GLM-5")
    panel = page.locator("#rank-chart")
    expect(panel).to_have_attribute("data-view", "race")
    expect(page.locator("#rank-curve")).to_be_in_viewport()
    page.locator("#rank-year-events").click()
    page.get_by_label("筛选事件类型").select_option("relay")
    events = page.locator("#rank-event-log button[data-kind=relay]")
    expect(events.nth(0)).to_contain_text("2026-04-07")
    expect(events.nth(1)).to_contain_text("2026-06-16")
    expect(events.nth(2)).to_contain_text("2026-08-19")
    events.first.click()
    expect(page.locator("#rank-event-note")).to_contain_text(
        "接棒 glm-5，首次记录为 1,467 · 第 14 名"
    )
    expect(page.locator("#rank-event-title")).to_have_text("glm-5.1")
    for mode in ("score", "rank", "race"):
        page.locator(f"#rank-year-view [data-view={mode}]").click()
        expect(panel).to_have_attribute("data-view", mode)
        expect(page.locator("#rank-year-day")).to_have_text("2026-04-07")
        assert parse_qs(urlparse(page.url).query).get("chart", ["race"]) == [mode]
    page.locator("#rank-cast").click()
    gallery = page.locator("#rank-cast-modal")
    expect(gallery).to_be_visible()
    whale = gallery.locator("button", has_text="DeepSeek").first
    expect(whale.locator("canvas")).to_have_attribute("data-ready", "true")
    whale.click()
    expect(gallery).to_be_hidden()
    expect(page.locator("#rank-year-series")).to_have_value("")
    expect(page.locator("#rank-pilot-play")).to_contain_text("鲸跃")
    expect(page.locator("#rank-pilot-play")).to_have_attribute("data-role", "鲸鱼娘")
    assert parse_qs(urlparse(page.url).query)["watch"] == ["DeepSeek"]
    assert "track" not in parse_qs(urlparse(page.url).query)
    expect(page.locator("#rank-year-day")).to_have_text("2026-04-07")
    expect(page.locator("#rank-year-count")).to_have_text("追踪 DeepSeek · 20 款")
    expect(page.locator("#rank-chart-key button")).to_have_count(5)
    page.locator("#rank-key-all").click()
    expect(page.locator("#rank-chart-key button")).to_have_count(20)
    expect(page.locator("#rank-chart-key")).to_contain_text(re.compile("gpt", re.IGNORECASE))
    expect(page.locator("#rank-chart-key")).to_contain_text(re.compile("gemini", re.IGNORECASE))
    expect(page.locator("#rank-chart-key")).to_contain_text(re.compile("deepseek", re.IGNORECASE))
    glm = page.locator('#rank-year-presets [data-family="GLM"]')
    expect(glm).to_have_text("GLM")
    for button in page.locator("#rank-year-presets button").all():
        assert button.inner_text() == button.get_attribute("data-family")
    glm.click()
    expect(page.locator("#rank-year-count")).to_have_text("追踪 GLM · 20 款")
    page.locator("#rank-year-events").click()
    page.get_by_label("筛选事件类型").select_option("relay")
    events = page.locator("#rank-event-log button[data-kind=relay]")
    events.filter(has_text="2026-06-16").click()
    expect(page.locator("#rank-event-title")).to_have_text(re.compile("glm-5.2", re.IGNORECASE))
    expect(page.locator("#rank-chart-key")).to_contain_text("glm-5.1")
    expect(page.locator("#rank-chart-key")).to_contain_text(re.compile("gpt", re.IGNORECASE))
    page.locator("#rank-year-reset").click()
    expect(page.locator("#rank-year-count")).to_contain_text("每系一款")
    page.locator("#rank-year-filters").click()
    page.locator("#rank-year-unique").click()
    expect(page.locator("#rank-year-count")).to_have_text("同场 20 款")
    assert parse_qs(urlparse(page.url).query)["unique"] == ["0"]
    page.locator("#rank-year-record").click()
    assert parse_qs(urlparse(page.url).query)["sota"] == ["1"]
    page.locator("#rank-year-pick").fill("certainly-no-such-model")
    page.locator("#rank-year-pick").press("Enter")
    expect(page.locator("#rank-year-empty")).to_be_visible()
    page.locator("#rank-year-reset").click()
    expect(page.locator("#rank-year-stage")).to_be_visible()
    page.locator("#rank-all-groups").click()
    page.locator('[data-rank-group="视频"]').click()
    expect(page.locator("#rank-movement")).to_have_attribute("data-cadence", "year")
    expect(page.locator("#rank-controls [aria-current]")).to_have_text("视频")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert _basic_wcag_violations(page) == []
    assert not errors


def test_annual_cast_replaces_thumbnails_and_shows_the_hovered_pose(
    page: Page, site_url: str
) -> None:
    page.emulate_media(reduced_motion="no-preference")
    page.set_viewport_size({"width": 1280, "height": 900})
    page.add_init_script("""(() => {
      const draw = CanvasRenderingContext2D.prototype.drawImage;
      CanvasRenderingContext2D.prototype.drawImage = function(source, ...args) {
        if (source.src?.includes('/pilots/')) {
          this.canvas.atlas = source.src.split('squad-')[1][0];
        }
        if (source.atlas && this.canvas.closest('#rank-cast-grid')) {
          this.canvas.dataset.lastDraw = source.atlas + ':' + source.width;
        }
        return draw.apply(this, [source, ...args]);
      };
    })()""")
    page.goto(f"{site_url}/models/?board=arena&period=year&year=2026")
    page.locator("#rank-cast").click()
    gallery = page.locator("#rank-cast-grid")
    seed = gallery.locator('button[data-role="豆包"]')
    art = seed.locator("canvas")
    expect(art).to_have_attribute("data-last-draw", "2:152")
    expect(gallery.locator('canvas:not([data-ready="true"])')).to_have_count(0)
    expect(gallery.locator('canvas[data-last-draw="7:152"]').first).to_be_attached()
    expect(gallery.locator('canvas[data-last-draw="8:152"]').first).to_be_attached()
    seed.hover()
    expect(art).to_have_attribute("data-last-draw", "6:152")
    page.locator("#rank-cast-close").hover()
    expect(art).to_have_attribute("data-last-draw", "2:152")


def test_annual_rivals_trade_places_and_the_whole_field_loops(page: Page, site_url: str) -> None:
    """Sample actual sprite draws, including the two different response frames."""
    page.set_viewport_size({"width": 390, "height": 844})
    page.emulate_media(reduced_motion="no-preference")
    page.add_init_script("""
        const draw = CanvasRenderingContext2D.prototype.drawImage;
        window.raceField = new Map();
        CanvasRenderingContext2D.prototype.drawImage = function(image, ...args) {
          if (image.src?.includes('/pilots/') && args.length === 8) {
            const sheet = Number(image.src.split('squad-')[1][0]);
            this.canvas.racer = [sheet, Math.round(args[0] / args[2]) +
                Math.round(args[1] / args[3]) * (sheet === 5 ? 5 : 3)];
          }
          if (this.canvas.id === 'rank-curve' && args.length === 4) {
            if (args[2] === this.canvas.clientWidth) raceField.clear();
            if (image.racer && Math.abs(args[0] * 2 + args[2]) < .001) {
              const [sheet, role] = image.racer;
              const key = sheet === 1 || sheet === 5 || sheet === 6 ? role : sheet * 20 + role;
              const {a,e,f} = this.getTransform();
              if (key === 7 && a < -0.9) window.somersault = true;
              raceField.set(key, {pose:sheet, x:e, y:f, size:args[2]});
            }
          }
          return draw.apply(this,[image,...args]);
        };
    """)
    page.clock.install()
    page.goto(f"{site_url}/models/?board=arena&period=year&year=2026", wait_until="networkidle")
    panel = page.locator("#rank-chart")
    expect(panel).to_have_attribute("data-phase", "drawing")
    expect(page.locator("#rank-year-loop")).to_have_attribute("aria-pressed", "true")
    page.locator("#rank-movement").evaluate("el => el.scrollIntoView({block:'start'})")
    expect(page.locator("#rank-curve")).to_be_in_viewport()
    page.clock.pause_at(datetime.fromtimestamp(page.evaluate("Date.now()") / 1000 + 0.5))
    page.locator("#rank-replay").evaluate("e => e.click()")
    # Give both optional atlases time to decode before the measured pass.
    page.clock.run_for(2500)
    page.wait_for_load_state("networkidle")
    page.evaluate("""() => {
      window.somersault = false;
      window.days = [];
      window.highlights = [];
      const day = document.querySelector('#rank-year-day');
      const card = document.querySelector('#rank-year-event');
      new MutationObserver(() => days.push(day.textContent)).observe(day, {childList:true});
      new MutationObserver(() => highlights.push(card.dataset.kind))
        .observe(card, {attributeFilter:['data-kind']});
    }""")
    page.locator("#rank-replay").evaluate("e => e.click()")

    def lineup():
        return page.evaluate("() => [raceField.size, raceField.get(7), raceField.get(2)]")

    page.clock.run_for(1680)
    count, gpt, gemini = lineup()
    assert count > 10 and gpt["x"] < gemini["x"], page.evaluate(
        "()=>[Array.from(raceField),document.querySelector('#rank-chart').dataset.phase,"
        " document.querySelector('#rank-year-day').textContent]"
    )
    page.clock.run_for(650)
    _, gpt, gemini = lineup()
    assert gpt["pose"] == 6 and gemini["pose"] == 5
    assert abs(gpt["y"] - gemini["y"]) > (gpt["size"] + gemini["size"]) / 2
    page.clock.run_for(730)
    _, gpt, gemini = lineup()
    assert gpt["x"] > gemini["x"]
    assert page.evaluate("window.somersault")
    page.clock.run_for(1260)
    _, gpt, gemini = lineup()
    assert gpt["pose"] == 5 and gemini["pose"] == 6
    assert gpt["x"] < gemini["x"]
    expect(page.locator("#rank-event-scene")).to_contain_text("银龙抱臂")
    page.locator("#rank-year-play").evaluate("e => e.click()")
    stopped = lineup()
    page.clock.run_for(1600)
    assert lineup() == stopped
    page.locator("#rank-year-play").evaluate("e => e.click()")
    # Re-arming the shared animation clock needs a native viewport signal.
    # Advancing virtual time alone need not deliver IntersectionObserver.
    expect(page.locator("#rank-curve")).to_be_in_viewport()
    # Advance to the end of the opening, irrespective of new announcements.
    for _ in range(55):
        page.clock.run_for(1000)
        if panel.get_attribute("data-sequence") == "cruise":
            break
    expect(panel).to_have_attribute("data-sequence", "cruise")
    dates, kinds = page.evaluate("() => [days, highlights]")
    count = int(page.locator("#rank-curve").get_attribute("aria-valuemax"))
    assert len(dates) == count and dates == sorted(set(dates))
    assert {"pass", "defend", "relay", "reset", "portrait", "guide", "voice"} <= set(kinds)
    fixed = page.evaluate("() => Array.from(raceField.values(), e => e.x).sort()")
    page.clock.run_for(4600)
    assert fixed == page.evaluate("() => Array.from(raceField.values(), e => e.x).sort()")
    expect(panel).to_have_attribute("data-sequence", "cruise")
    page.clock.run_for(8100)
    expect(panel).to_have_attribute("data-lap", "2")
    expect(panel).to_have_attribute("data-sequence", "history")
    expect(panel).to_have_attribute("data-phase", "drawing")
    page.emulate_media(reduced_motion="reduce")
    expect(panel).to_have_attribute("data-phase", "ready")
    expect(page.locator("#rank-year-loop")).to_be_hidden()


def test_model_cheers_persist_per_model_without_changing_scores_or_sending_votes(
    page: Page, site_url: str
) -> None:
    calls: list[Request] = []
    page.on("request", lambda request: calls.append(request))
    page.goto(f"{site_url}/models/?board=arena&period=year&year=2026")
    vote = page.locator("#rank-year-cheer")
    expect(vote.locator("output")).to_have_text("本机 0")
    chosen = vote.get_attribute("data-name")
    standings = page.locator("#rank-chart-key")
    original = standings.text_content()
    vote.click()
    vote.click()
    expect(vote.locator("output")).to_have_text("本机 2")
    assert original == standings.text_content()
    standings.locator("button").nth(1).click()
    expect(vote.locator("output")).to_have_text("本机 0")
    page.reload()
    expect(vote.locator("output")).to_have_text("本机 2")
    if chosen == page.locator("#rank-model").text_content():
        expect(page.locator("#rank-summary .model-cheer output")).to_have_text("本机 2")
    assert all(r.method == "GET" and r.url.startswith(site_url + "/") for r in calls)
    page.add_init_script(
        "Object.defineProperty(window,'localStorage',{get(){throw new Error('disabled')}})"
    )
    page.reload()
    expect(vote.locator("output")).to_have_text("本页 0")
    vote.click()
    expect(vote.locator("output")).to_have_text("本页 1")


def test_annual_chapters_keep_the_field_and_link_the_exact_dates(page: Page, site_url: str) -> None:
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(f"{site_url}/models/?board=arena&period=year&year=2026&chapter=power")
    chapters = page.locator("#rank-year-chapters")
    expect(chapters).to_have_value("power")
    expect(chapters).to_be_hidden()
    expect(page.locator("button[data-chapter]")).to_have_count(0)

    def choose(value: str) -> None:
        page.locator("#rank-year-filters").click()
        chapters.select_option(value)
        page.locator("#rank-year-filters").click()

    expect(page.locator("#rank-cast")).to_have_text("选角色")
    names = page.locator("#rank-year-presets button").all_text_contents()
    assert names[:2] == ["GLM", "DeepSeek"]
    expect(page.locator("#rank-chart-key button")).to_have_count(5)
    log = page.locator("#rank-event-log")
    page.locator("#rank-year-events").click()
    page.get_by_label("筛选事件类型").select_option("price")
    query = page.get_by_label("搜索回放事件")
    query.fill("2026-07-30")
    cards = log.locator("button[data-kind]")
    expect(cards).to_have_count(2)
    cards.filter(has_text="Luna").click()
    expect(page.locator("#rank-event-note")).to_contain_text("80%")
    expect(page.locator("#rank-event-date")).to_have_text("2026-07-30")
    page.locator("#rank-event-next").click()
    expect(page.locator("#rank-event-note")).to_contain_text("20%")
    assert "developers.openai.com" in page.locator("#rank-event-note a").get_attribute("href")
    choose("arrival")
    assert parse_qs(urlparse(page.url).query)["chapter"] == ["arrival"]
    expect(log).to_be_hidden()
    page.locator("#rank-year-events").click()
    expect(cards).to_have_count(9)
    page.get_by_label("筛选事件类型").select_option("launch")
    query.fill("GLM 2026-02-12")
    expect(cards).to_have_count(1)
    cards.first.click()
    expect(page.locator("#rank-event-date")).to_have_text("2026-02-12")
    expect(page.locator("#rank-event-title")).to_have_text("GLM-5")
    expect(page.locator("#rank-year-day")).not_to_have_text("2026-02-12")
    expect(page.locator("#rank-event-scene")).to_contain_text("榜单对照期")
    assert parse_qs(urlparse(page.url).query)["event"] == ["2026-02-12.launch.GLM-5"]
    choose("report")
    assert "event" not in parse_qs(urlparse(page.url).query)
    expect(page.locator("#rank-event-kind")).to_have_text("站内报道")
    link = page.locator("#rank-event-note a")
    assert (link.get_attribute("href") or "").startswith("/posts/")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator('[data-period=week]').click()
    assert "chapter" not in parse_qs(urlparse(page.url).query)


def test_product_chapter_replays_without_changing_the_observed_day(
    page: Page, site_url: str
) -> None:
    page.set_viewport_size({"width": 320, "height": 768})
    page.goto(
        f"{site_url}/models/?board=arena&period=year&year=2026&watch=GPT"
        "&chapter=feature&event=2026-12-14.guide#rank-movement"
    )
    expect(page.locator("#rank-event-title")).to_have_text("ChatGPT Skydive")
    expect(page.locator("#rank-event-date")).to_have_text("2026-12-14")
    expect(page.locator("#rank-event-scene")).to_contain_text("产品动态")
    expect(page.locator("#rank-event-note a")).to_have_text("官方公告 ↗")
    expect(page.locator("#rank-year-cheer")).to_have_attribute("data-name", "GPT")
    day = page.locator("#rank-year-day")
    expect(day).to_have_text("2026-12-15")
    page.locator("#rank-pilot-play").click()
    expect(day).to_have_text("2026-12-15")
    page.locator("#rank-year-events").click()
    page.get_by_label("筛选事件类型").select_option("reset")
    page.get_by_label("搜索回放事件").fill("2026-09-10")
    # A third-party digest is not a primary announcement.
    expect(page.locator("#rank-event-log [data-kind=reset]")).to_have_count(0)
    page.get_by_label("搜索回放事件").fill("2026-06-11")
    page.locator("#rank-event-log [data-kind=reset]").click()
    expect(page.locator("#rank-event-kind")).to_have_text("额度重置")
    expect(page.locator("#rank-event-note a")).to_have_text("官方公告 ↗")
    expect(page.locator("#rank-event-note a")).to_have_attribute(
        "href", "https://help.openai.com/en/articles/6825453-chatgpt-release-notes"
    )
    assert parse_qs(urlparse(page.url).query)["event"] == ["2026-06-11.reset"]
    page.reload()
    expect(page.locator("#rank-event-date")).to_have_text("2026-06-11")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator("#rank-year-presets [data-family=GLM]").click()
    assert "event" not in parse_qs(urlparse(page.url).query)
    expect(page.locator("#rank-year-chapters option[value=feature]")).to_be_enabled()
    page.locator("#rank-year-events").click()
    page.get_by_label("筛选事件类型").select_option("steer")
    page.locator("#rank-event-log [data-kind=steer]").click()
    expect(page.locator("#rank-event-title")).to_have_text("GLM Managed Agents")
    expect(page.locator("#rank-event-note")).to_contain_text("追加要求")


def test_shared_event_keeps_the_right_family_when_another_vendor_ships_the_same_day(
    page: Page, site_url: str
) -> None:
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(f"{site_url}/models/?board=arena&period=year&year=2026&chapter=feature")
    page.locator("#rank-year-events").click()
    page.get_by_label("筛选事件类型").select_option("guide")
    page.get_by_label("搜索回放事件").fill("2026-12-14")
    choices = page.locator("#rank-event-log [data-kind=guide]")
    expect(choices).to_have_count(2)
    choices.filter(has_text="DeepSeek").click()
    expect(page.locator("#rank-event-title")).to_contain_text("DeepSeek")
    page.reload()
    expect(page.locator("#rank-event-title")).to_contain_text("DeepSeek")
    expect(page.locator("#rank-event-date")).to_have_text("2026-12-14")
    expect(page.locator("#rank-year-cheer")).to_have_attribute("data-name", "DeepSeek")
    expect(page.locator("#rank-year-day")).to_have_text("2026-12-15")
    expect(page.locator("#rank-chart-key button")).to_have_count(5)


def test_speech_features_keep_the_release_date_and_the_measured_error_rate(
    page: Page, site_url: str, public_dir: Path
) -> None:
    page.set_viewport_size({"width": 320, "height": 768})
    page.emulate_media(reduced_motion="reduce")
    base = f"{site_url}/models/?board=tts-zh&period=year&year=2026&chapter=feature"
    for family, kind, stamp, model, role in (
        ("OmniVoice", "fade", "2026-07-06", "OmniVoice 0.2.0", "金羽凤凰"),
        ("OmniVoice", "pronounce", "2026-07-16", "OmniVoice 0.2.1", "金羽凤凰"),
        ("IndexTTS", "tempo", "2026-08-10", "IndexTTS-2.5", "节拍歌手"),
    ):
        page.goto(base + f"&watch={family}&event={stamp}.{kind}#rank-movement")
        expect(page.locator("#rank-year-event")).to_have_attribute("data-kind", kind)
        expect(page.locator("#rank-event-date")).to_have_text(stamp)
        expect(page.locator("#rank-event-title")).to_have_text(model)
        expect(page.locator("#rank-pilot-play")).to_have_attribute("data-role", role)
        expect(page.locator("#rank-year-cheer")).to_have_attribute("data-name", family)
        # The first available observation can change as the rolling archive advances.
        digest = page.locator("#rank-reading").evaluate(
            "e => JSON.parse(e.content.textContent).years['tts-zh']"
        )
        assert re.fullmatch(r"[0-9a-f]{64}", digest)
        chart = json.loads((public_dir / "models" / "reading" / f"{digest}.json").read_bytes())
        date, values = next(frame for frame in chart["frames"] if frame[0] >= stamp)
        expect(page.locator("#rank-year-day")).to_have_text(date)
        expect(page.locator("#rank-event-scene")).to_contain_text(f"榜单对照期 {date}")
        expect(page.locator("#rank-chart-key button").first).to_contain_text(f"{values[1]:g}%")
        assert page.locator("#rank-pilot-play span").evaluate(
            "s => s.clientHeight < 2 * parseFloat(getComputedStyle(s).lineHeight)"
        )
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def test_model_replay_links_restore_the_source_and_not_just_the_chapter(
    page: Page, site_url: str
) -> None:
    page.set_viewport_size({"width": 360, "height": 780})
    page.emulate_media(reduced_motion="reduce")
    base = f"{site_url}/models/?board=arena&period=year&year=2026"
    page.goto(base + "&watch=MiMo")
    page.locator("#rank-year-filters").click()
    page.locator("#rank-year-chapters").select_option("arrival")
    page.locator("#rank-year-filters").click()
    page.locator("#rank-year-events").click()
    page.get_by_label("筛选事件类型").select_option("launch")
    page.get_by_label("搜索回放事件").fill("2026-09-22")
    choices = page.locator("#rank-event-log [data-kind=launch]")
    expect(choices).to_have_count(2)
    choices.filter(has_text="mimo-v2.6-flash").click()
    first = page.url
    assert urlparse(first).fragment == "rank-movement"
    assert parse_qs(urlparse(first).query)["year"] == ["2026"]
    assert parse_qs(urlparse(first).query)["event"] == ["2026-09-22.launch.mimo-v2.6-flash"]
    page.locator("#rank-event-next").click()
    expect(page.locator("#rank-event-title")).to_have_text("mimo-v2.6-pro")
    assert parse_qs(urlparse(page.url).query)["event"] == ["2026-09-22.launch.mimo-v2.6-pro"]
    page.reload()
    expect(page.locator("#rank-event-title")).to_have_text("mimo-v2.6-pro")
    expect(page.locator("#rank-event-date")).to_have_text("2026-09-22")
    expect(page.locator("#rank-year-day")).to_have_text("2026-09-25")
    page.locator("#rank-pilot-play").click()
    expect(page.locator("#rank-event-title")).to_have_text("mimo-v2.6-pro")
    page.goto(first)
    expect(page.locator("#rank-event-title")).to_have_text("mimo-v2.6-flash")
    page.locator("#rank-curve").press("ArrowRight")
    assert "event" not in parse_qs(urlparse(page.url).query)

    # A report has a local source. Its headline can differ from its subject.
    page.goto(base + "&watch=GLM&chapter=report&event=2026-02-11.report.GLM-5#rank-movement")
    expect(page.locator("#rank-event-title")).to_have_text("GLM-5")
    expect(page.locator("#rank-event-date")).to_have_text("2026-02-11")
    expect(page.locator("#rank-event-note a")).to_have_attribute(
        "href", re.compile(r"^/posts/20260211-")
    )
    expect(page.locator("#rank-event-kind")).to_have_text("站内报道")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def test_model_github_hearts_are_opt_in_read_only_and_reversible(page: Page, site_url: str) -> None:
    base = "https://api.github.com/repos/g5n-dev/ai-stack/issues/"
    pinned = json.loads((ROOT / "blog/data/model_cheers.json").read_bytes())
    calls = []
    replies = [
        {"reactions": {"heart": 37}, "body": "stranger text", "total_count": 81},
        {"reactions": {"heart": 990}, "user": {"id": 999}},
        {"reactions": {"heart": 0}},
    ]

    def github(route: Route):
        req = route.request
        calls.append(req)
        route.fulfill(
            json={"id": int(req.url.split("/")[-1]), "issue_url": base + "684",
                  "user": {"id": 25024102}, **replies.pop(0)},
            headers={"Access-Control-Allow-Origin": "*"},
        )

    page.route("https://api.github.com/**", github)
    page.goto(f"{site_url}/models/?board=arena&period=year&year=2026&watch=GLM")
    support = page.locator("#rank-year-support")
    link, refresh = support.locator("a"), support.locator("button")
    expect(link).to_be_visible()
    family = support.get_attribute("data-family")
    assert family in pinned["comments"]
    comment = str(pinned["comments"][family])
    expect(link).to_have_attribute(
        "href", "https://github.com/g5n-dev/ai-stack/issues/684#issuecomment-" + comment
    )
    assert not calls
    refresh.click()
    expect(link).to_have_text("GitHub ♥ 37 人 ↗")
    assert "stranger text" not in page.locator("body").inner_text()
    page.reload()
    expect(link).to_have_text("GitHub ♥ 37 人 ↗")
    assert len(calls) == 1
    refresh.click()
    expect(refresh).to_have_text("重试")
    expect(link).to_have_text("GitHub ♥ 37 人 ↗")
    refresh.click()
    expect(link).to_have_text("GitHub ♥ 0 人 ↗")
    assert len(calls) == 3
    for call in calls:
        assert call.method == "GET" and call.url == base + "comments/" + comment
        assert not set(call.all_headers()).intersection({"authorization", "cookie", "referer"})
    expect(page.locator("#rank-year-cheer output")).to_have_text("本机 0")


def test_model_service_exit_is_scoped_to_provider_and_historical_scores_remain(
    page: Page, site_url: str
) -> None:
    page.goto(f"{site_url}/models/?board=arena&period=year&year=2026&track=chatgpt-4o-latest")
    page.locator("#rank-year-events").click()
    menu = page.get_by_label("筛选事件类型")
    for kind, day, host in (
        ("retire", "2026-02-13", "help.openai.com"),
        ("shutdown", "2026-02-17", "developers.openai.com"),
    ):
        menu.select_option(kind)
        page.locator(f"#rank-event-log [data-kind={kind}]").first.click()
        expect(page.locator("#rank-event-date")).to_have_text(day)
        link = page.locator("#rank-event-note a")
        assert urlparse(link.get_attribute("href") or "").hostname == host
    page.locator("#rank-curve").press("End")
    expect(page.locator("#rank-chart-key")).to_contain_text(re.compile("4o", re.IGNORECASE))


def test_model_announcements_share_publisher_evidence_before_a_ranking(page: Page, site_url: str) -> None:
    page.set_viewport_size({"width": 390, "height": 820})
    page.goto(f"{site_url}/search/?q=grok-5-beta")
    panel = page.locator("#official-results")
    expect(panel).to_contain_text("Grok 5 Beta")
    expect(panel.locator(".update-source").first).to_have_attribute(
        "href", "https://spacexsi.com/news/grok-5"
    )
    panel.locator("h3 a").first.click()
    card = page.locator("#updates-items article")
    expect(card).to_have_count(1)
    expect(card).to_contain_text("2026-12-31")
    expect(card).to_contain_text("预览")
    expect(card.locator("blockquote")).to_contain_text("launching Grok 5 in beta")
    expect(page.locator("#rank-board")).to_be_hidden()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    if card.locator(".update-spec").count():
        expect(card.locator("table tbody tr")).to_have_count(2)
        card.get_by_text("估算费用").click()
        expect(page.locator("#price-query")).to_have_value("grok-5-beta")
        expect(page.locator("#price-rows")).to_contain_text("缓存输入")
        page.go_back()
    page.locator("#updates-reset").click()
    expect(page.locator("#updates-items article")).to_have_count(12)
    page.locator("#updates-query").fill("Grok5")
    page.locator("#updates-types button").filter(has_text="新模型").click()
    expect(page.locator("#updates-items")).to_contain_text("Grok 5 Beta")
    page.reload()
    expect(page.locator("#updates-query")).to_have_value("Grok5")
    expect(page.locator("#updates-types [aria-pressed=true]")).to_contain_text("新模型")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def test_model_first_load_and_reading_continuation(page: Page, site_url: str) -> None:
    requests: list[str] = []
    page.on("request", lambda request: requests.append(urlparse(request.url).path))
    page.goto(f"{site_url}/models/")
    expect(page.locator("#rank-explanation")).not_to_contain_text("正在匹配")
    assert not any(p.startswith(("/models/reading/", "/pagefind/")) for p in requests)
    assert not any("annual-chart" in path or "/pilots/" in path for path in requests)
    assert "/js/search.js" not in requests
    seed = page.locator("#rank-reading").evaluate("e=>JSON.parse(e.content.textContent)")
    assert set(seed["index"]) == set(
        json.loads((ROOT / "blog/data/model_benchmarks.json").read_bytes())
    )
    assert len(json.dumps(seed, ensure_ascii=False).encode()) < 9000
    expect(page.locator("#rank-links a")).to_have_count(len(seed["preview"]["docs"]))
    assert "暂时无法读取" not in page.locator("#rank-explanation").inner_text()
    page.goto(f"{site_url}/models/?board=mmmu")
    expect(page.locator("#rank-links a")).to_have_count(4)
    before = page.locator("#rank-links a").all_text_contents()
    page.locator("#rank-more button").click()
    expect(page.locator("#rank-links a").nth(4)).to_be_focused()
    assert page.locator("#rank-links a").all_text_contents()[:4] == before
    assert len([r for r in requests if r.startswith("/models/reading/")]) == 2
    assert "/pagefind/catalog.json" not in requests


def test_model_plain_html_contains_all_scores(browser: Browser, site_url: str) -> None:
    context = browser.new_context(java_script_enabled=False)
    try:
        page = context.new_page()
        page.goto(f"{site_url}/models/")
        page.get_by_role("link", name="查看全部评测分数和来源").click()
        expect(page.locator("[data-site-header]")).to_have_count(1)
        expect(page.locator("h1.site-page-title")).to_have_text("全部评测分数")
        expect(page.locator('meta[name="robots"]')).to_have_attribute("content", "noindex, follow")
        page.set_viewport_size({"width": 360, "height": 800})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        scores = json.loads((ROOT / "blog/data/model_benchmarks.json").read_bytes())
        for key, board in scores.items():
            items = page.locator(f"section#{key} li")
            expect(items).to_have_count(len(board["rows"]))
            expect(items.last).to_contain_text(board["rows"][-1]["name"])
    finally:
        context.close()


def test_model_board_pagination_cost_order_and_same_name_links(
    page: Page, site_url: str, public_dir: Path
) -> None:
    _cost_fixture(page, site_url, public_dir)
    page.goto(f"{site_url}/models/?board=arena")
    rows = json.loads(page.locator("#rank-board").get_attribute("data-scores") or "{}")["arena"][
        "rows"
    ]
    if len(rows) > 25:
        page.locator("#rank-next").click()
        expect(page.locator(".rank-entry:visible").first).to_have_attribute("data-position", "26")
        page.locator("#rank-all").click()
        expect(page.locator(".rank-entry:visible")).to_have_count(len(rows))
    names = [r["name"] for r in rows][:3]
    page.locator('[data-sort="price"]').click()
    want = sorted(enumerate(rows, 1), key=lambda p: p[1]["p50_usd"] or float("inf"))
    observed = page.locator("#rank-rows li").evaluate_all(
        """items => items.map(li => [li.querySelector('button').dataset.position,
             li.querySelector('a').getAttribute('href'),
             li.querySelector('a').firstChild.textContent])"""
    )
    for (position, item), (number, source, value) in zip(want, observed, strict=True):
        assert int(number) == position
        assert source == "https://arena.ai/leaderboard/chat/text"
        if item["p50_usd"] is None:
            assert value == "—"
        else:
            assert float(value.replace(",", "").removeprefix("$")) == item["p50_usd"]
    assert page.locator(".rank-winner__name").all_text_contents() == names
    page.locator("#rank-filter").fill("unknown-model-version-000001")
    expect(page.locator("#rank-unmatched")).to_be_visible()
    assert "unknown-model-version-000001" in page.locator("#rank-catalog-link").get_attribute(
        "href"
    )
    entries = [v for v in rows if v.get("record")]
    if entries:
        page.locator("#rank-filter").fill(entries[0]["name"])
        chosen = page.locator(f'button.rank-entry[data-identity="{entries[0]["record"]}"]')
        chosen.click()
        expect(page.locator('.rank-entry[aria-pressed="true"]')).to_have_count(1)
        page.reload()
        expect(chosen).to_be_visible()
        expect(chosen).to_have_attribute("aria-pressed", "true")
        expect(page.locator(".rank-outbound a").last).to_have_attribute("href", entries[0]["url"])


def test_model_sort_cache_releases_expanded_rows_and_preserves_page_state(
    page: Page, site_url: str, public_dir: Path
) -> None:
    _cost_fixture(page, site_url, public_dir)
    page.goto(f"{site_url}/models/?board=arena")
    entries = page.locator("#rank-rows .rank-entry")
    expect(entries).to_have_count(25)
    page.locator('[data-sort="price"]').click()
    inactive = page.locator(".rank-rows[inert]")
    expect(inactive).to_have_count(1)
    expect(inactive.locator("button").first).to_be_hidden()
    assert not inactive.evaluate("""list => {
        list.querySelector('button').focus();
        return list.contains(document.activeElement);
    }""")
    expect(page.locator("#rank-rows")).to_have_count(1)
    expect(page.locator(".rank-rows").get_by_role("button")).to_have_count(25)
    page.locator("#rank-all").click()
    assert entries.count() > 25
    page.locator("#rank-all").click()
    expect(entries).to_have_count(25)
    expect(page.locator(".rank-rows .rank-entry")).to_have_count(25)
    page.locator('[data-sort="score"]').click()
    expect(entries.first).to_be_visible()
    expect(entries.first).to_have_attribute("data-position", "1")
    page.locator("#rank-next").click()
    expect(entries.first).to_have_attribute("data-position", "26")
    page.locator("#rank-prev").click()
    expect(entries.first).to_have_attribute("data-position", "1")
    page.locator('[data-sort="price"]').click()
    page.locator("#rank-filter").fill("DeepSeek")
    expect(page.locator(".rank-rows")).to_have_count(1)
    expect(entries.first).to_be_visible()
    expect(entries.first).to_have_attribute("data-model", re.compile("deepseek", re.IGNORECASE))


def test_model_lookup_from_an_empty_board_opens_the_right_configuration(
    page: Page, site_url: str
) -> None:
    page.set_viewport_size({"width": 320, "height": 760})
    requests: list[str] = []
    page.on("request", lambda request: requests.append(request.url))
    page.goto(f"{site_url}/models/?board=asr-zh")
    board = page.locator("#rank-board")
    scores = json.loads(board.get_attribute("data-scores") or "{}")
    tasks = {t["key"]: t for t in json.loads(board.get_attribute("data-tasks") or "[]")}
    field = page.locator("#rank-filter")
    page.locator("#rank-find").press("Enter")
    expect(field).to_be_focused()
    field.fill("opus5.6")
    expect(page.locator("#rank-unmatched")).to_be_visible()
    expect(page.locator("#rank-detail")).to_be_hidden()
    expect(page.locator("#rank-index")).to_be_hidden()
    matches = {
        key: [(i, r) for i, r in enumerate(data["rows"], 1) if "Opus 5.6" in r["name"]]
        for key, data in scores.items()
    }
    active = {key: rows for key, rows in matches.items() if rows}
    expect(page.locator("#rank-jump")).to_contain_text(
        f"{len(active)} 项评测 · {sum(map(len, active.values()))} 条记录"
    )
    page.locator("#rank-jump").press("Enter")
    expect(page.locator("#rank-other-title")).to_be_focused()
    expect(page.locator(".rank-group")).to_have_count(len(active))
    for key, rows in active.items():
        group = page.locator(f'.rank-group[data-key="{key}"]')
        expect(group.locator("a").first).to_have_attribute("href", tasks[key]["url"])
        expect(group).to_contain_text(tasks[key]["metric"])
        expect(group.locator(".rank-stamp").first).to_be_visible()
        expect(group.locator(".rank-stamp").first).to_have_text(scores[key]["as_of"])
        if scores[key]["retained"]:
            expect(group.locator(".rank-stamp.retained")).to_be_visible()
            expect(group.locator(".rank-stamp.retained")).to_contain_text(scores[key]["checked"])
        expect(group.locator(".rank-match")).to_have_count(min(3, len(rows)))
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert _basic_wcag_violations(page) == []
    rank, target = active["webdev"][1]
    choice = page.locator('.rank-group[data-key="webdev"] .rank-match').nth(1)
    expect(choice).to_contain_text(f"第 {rank} 名")
    expect(choice).to_contain_text(target["name"])
    expect(choice.locator("b")).to_have_text(f"{target['score']:,}")
    choice.press("Enter")
    expect(board).to_have_attribute("data-mode", "webdev")
    expect(field).to_have_value("opus5.6")
    expect(page.locator(".rank-entry:focus")).to_have_attribute("data-position", str(rank))
    expect(page.locator("#rank-model")).to_have_text(target["name"])
    expect(page.locator("#rank-explanation")).not_to_contain_text("正在匹配")
    assert f"{site_url}/pagefind/catalog.json" not in requests
    assert any("/models/reading/" in url for url in requests)
    assert all(url.startswith(site_url + "/") for url in requests)
    page.go_back()
    expect(board).to_have_attribute("data-mode", "asr-zh")
    expect(field).to_have_value("opus5.6")
    expect(choice).to_be_visible()
    page.go_forward()
    page.reload()
    expect(page.locator("#rank-model")).to_have_text(target["name"])
    field.fill("")
    expect(page.locator("#rank-matches")).to_be_hidden()


def test_model_lookup_keeps_task_metrics_and_links_outside_the_current_list(
    page: Page, site_url: str
) -> None:
    page.goto(f"{site_url}/models/")
    expect(page.locator("#rank-index")).to_have_attribute(
        "href", "https://artificialanalysis.ai/leaderboards/models"
    )
    podium = page.locator(".rank-winner__name").all_text_contents()
    page.locator("#rank-picks button", has_text="Fable").click()
    expect(page.locator("#rank-filter")).to_have_value("Fable")
    expect(page.locator('.rank-group[data-key="agent"]')).to_contain_text("Fable")
    expect(page.locator('.rank-group[data-key="arc2"] .rank-match b').first).to_have_text(
        re.compile(r"\d+\.\d+%")
    )
    page.locator("#rank-picks button", has_text="Qwen").click()
    expect(page.locator('.rank-group[data-key="asr-zh"]')).to_contain_text("字错率 CER ↓")
    page.locator("#rank-size").select_option("size:35B")
    expect(page.locator('.rank-group[data-key="asr-zh"]')).to_have_count(0)
    assert page.locator(".rank-winner__name").all_text_contents() == podium
    group = page.locator('.rank-group[data-key="arena-zh"]')
    expect(group).to_contain_text("Qwen3.5-35B-A3B")
    expect(group).not_to_contain_text("235B")
    expect(group).not_to_contain_text("A35B")
    page.locator("#rank-size").select_option("size:235B")
    for href in page.locator('#rank-groups a[href^="?"]').evaluate_all("xs => xs.map(a => a.href)"):
        query = parse_qs(urlparse(href).query)
        assert query["q"] == ["Qwen"] and query["size"] == ["235B"]
        assert query["board"] != ["arena"] and "sort" not in query
    expect(group.locator(".rank-match")).to_have_count(3)
    group.get_by_text("查看全部").click()
    expect(page.locator("#rank-board")).to_have_attribute("data-mode", "arena-zh")
    expect(page.locator("#rank-size")).to_have_value("size:235B")
    assert page.locator(".rank-entry").count() > 3
    page.locator('[data-rank-group="站内热度"]').click()
    for selector in ["#rank-find", "#rank-index", "#rank-scope", "#rank-matches"]:
        expect(page.locator(selector)).to_be_hidden()


def test_model_lookup_prioritizes_the_complete_name_without_renumbering(
    page: Page, site_url: str, public_dir: Path
) -> None:
    _cost_fixture(page, site_url, public_dir)
    page.goto(f"{site_url}/models/?board=arena")
    field = page.locator("#rank-filter")
    board = page.locator("#rank-board")
    scores = json.loads(board.get_attribute("data-scores") or "{}")
    name = "DeepSeek-V3"
    field.fill("DeepSeek")
    field.press_sequentially("-V3")
    expect(page.locator("#rank-model")).to_have_text(name)
    for key in ["arena", "arena-zh"]:
        rows = [r["name"] for r in scores[key]["rows"]]
        position = rows.index(name) + 1
        if key == "arena":
            active = page.locator('.rank-entry[aria-pressed="true"]')
            expect(active).to_have_attribute("data-position", str(position))
            expect(active).to_be_visible()
        else:
            other = page.locator(f'.rank-group[data-key="{key}"] .rank-match')
            exact = other.filter(has_text="完整型号匹配")
            expect(exact).to_contain_text(f"第 {position} 名")
            expect(exact).to_contain_text(name)
    variant = page.locator(".rank-entry", has_text="DeepSeek-V3.2").first
    selected = variant.get_attribute("data-model")
    variant.click()
    page.reload()
    expect(page.locator("#rank-model")).to_have_text(selected)
    page.locator('[data-sort="price"]').click()
    expect(page.locator("#rank-model")).to_have_text(selected)
    longest = max((r["name"] for data in scores.values() for r in data["rows"]), key=len)
    assert len(longest) <= int(field.get_attribute("maxlength"))
    field.fill(longest)
    page.reload()
    expect(field).to_have_value(longest)


def test_model_board_preserves_size_filter_rank_and_card_source(page: Page, site_url: str) -> None:
    page.set_viewport_size({"width": 390, "height": 840})
    page.goto(f"{site_url}/models/?board=arena&q=Qwen&size=35B")
    size = page.locator("#rank-size")
    buttons = page.locator("#rank-rows .rank-entry")
    expect(size).to_have_value("size:35B")
    expect(page.locator("#rank-filter")).to_have_value("Qwen")
    scores = json.loads(page.locator("#rank-board").get_attribute("data-scores") or "{}")
    rows = [r["name"] for r in scores["arena"]["rows"]]
    assert page.locator(".rank-winner__name").all_text_contents() == rows[:3]
    assert buttons.count() > 0
    for button in buttons.all():
        pos = int(button.get_attribute("data-position")) - 1
        assert rows[pos] == button.get_attribute("data-model")
        assert "qwen" in rows[pos].lower()
        assert "35B" in button.locator(".rank-size").text_content()
    page.locator("#rank-filter").fill("DeepSeek")
    size.select_option("active:37B")
    expect(buttons.first).to_be_visible()
    expect(page.locator("#rank-summary")).to_contain_text("总量 671B · 激活 37B")
    expect(page.locator("#rank-summary a", has_text="参数来源")).to_have_attribute(
        "href",
        re.compile(r"^https://huggingface.co/deepseek-ai/[^/]+/blob/[a-f0-9]{40}/README.md$"),
    )
    assert parse_qs(urlparse(page.url).query)["active"] == ["37B"]
    page.reload()
    expect(size).to_have_value("active:37B")
    expect(page.locator("#rank-filter")).to_have_value("DeepSeek")
    expect(page.locator("#rank-summary")).to_contain_text("激活 37B")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.locator(".rank-winner").first.click()
    expect(page.locator("#rank-model")).to_have_text(rows[0])
    page.reload()
    expect(page.locator("#rank-model")).to_have_text(rows[0])
    expect(size).to_have_value("")
    page.locator('[data-rank-group="站内热度"]').click()
    expect(size).to_be_hidden()
    assert _basic_wcag_violations(page) == []


def test_model_prices_keep_parameter_and_resolution_filters_separate(
    page: Page, site_url: str
) -> None:
    page.goto(f"{site_url}/models/?board=prices&kind=text&q=Qwen3.5&size=35B")
    rows = page.locator("#price-rows li")
    expect(rows.first).to_contain_text("qwen3.5-35b-a3b")
    expect(rows.first).to_contain_text("总量 35B · 激活 3B")
    expect(rows.first.locator("a", has_text="模型卡")).to_have_attribute(
        "href", re.compile(r"/Qwen/Qwen3\.5-35B-A3B/blob/[a-f0-9]{40}/README\.md$")
    )
    expect(page.locator("#price-size")).to_be_hidden()
    page.locator("#price-params").select_option("active:3B")
    assert parse_qs(urlparse(page.url).query)["active"] == ["3B"]
    page.locator("#price-query").fill("DeepSeek")
    expect(rows).to_have_count(0)
    target = page.locator("#price-legend a").get_attribute("href")
    assert parse_qs(urlparse(target).query) == {
        "board": ["catalog"],
        "q": ["DeepSeek"],
        "active": ["3B"],
    }
    page.locator('[data-price-kind="video"]').click()
    expect(page.locator("#price-size")).to_be_visible()
    expect(page.locator("#price-params")).to_be_hidden()
    expect(rows.first).to_be_visible()
    page.go_back()
    expect(page.locator("#price-params")).to_have_value("active:3B")
    expect(rows).to_have_count(0)


def test_long_prompts_respect_context_and_replay_the_same_quote(
    page: Page, site_url: str, public_dir: Path
) -> None:
    # Use fixed tiers so a rate change or removal cannot weaken boundary coverage.
    vendor_data = json.loads((ROOT / "blog/data/model_prices.json").read_bytes())
    sheets = {name: vendor_data[name] for name in ("OpenAI", "Alibaba Cloud", "Grok API")}
    sheets["OpenAI"]["rates"] = [
        dict(name="gpt-demo", basis="short", input=1, output=2),
    ]
    sheets["Alibaba Cloud"]["rates"] = [
        dict(name="qwen-demo", basis="qwen", band="0<Token≤1M", input=1, output=2),
    ]
    grok = sheets["Grok API"]
    grok["rates"] = [
        dict(
            name="grok-demo",
            basis="grok-api",
            input=cost,
            cached=cost / 10,
            output=cost * 3,
            band=band,
            context=576000,
            threshold=256000,
            beta=True,
        )
        for band, cost in (("short", 1), ("long", 2))
    ]
    html = (public_dir / "models/index.html").read_text()
    fixture = re.sub(
        r"""data-price-sheets=(["']).*?\1""",
        lambda _: f'data-price-sheets="{escape(json.dumps(sheets))}"',
        html,
        count=1,
        flags=re.DOTALL,
    )
    page.route(
        re.compile(rf"^{re.escape(site_url)}/models/(?:\?.*)?$"),
        lambda route: route.fulfill(body=fixture, content_type="text/html; charset=utf-8"),
    )
    page.set_viewport_size({"width": 360, "height": 820})
    page.goto(f"{site_url}/models/?board=prices&kind=text&q=grok-demo")
    count = page.locator("#price-count")
    rows = page.locator("#price-rows li")
    for length, amount in [(255999, "0.261999"), (256000, "0.524"), (500000, "1.012")]:
        count.fill(str(length))
        expect(rows).to_have_count(1)
        expect(rows.locator("strong")).to_have_text("估算 $" + amount)
    assert parse_qs(urlparse(page.url).query)["count"] == ["500000"]
    page.reload()
    expect(count).to_have_value("500000")
    expect(rows.locator("strong")).to_have_text("估算 $1.012")
    count.fill("574000")
    expect(rows.locator("strong")).to_have_text("估算 $1.16")
    page.locator("#price-output").fill("2001")
    expect(rows).to_have_count(0)
    expect(page.locator("#price-legend")).to_contain_text("超过 576,000 的上下文上限")
    expect(page.locator("#price-legend a").first).to_have_attribute("href", grok["source"])
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.locator("#price-query").fill("OpenAI")
    expect(rows).to_have_count(0)
    expect(page.locator("#price-legend")).to_contain_text("未覆盖这次输入长度")
    page.locator("#price-query").fill("Qwen")
    expect(rows).to_have_count(1)
    expect(rows).to_contain_text("1M")
    page.locator("#price-query").clear()
    expect(rows).to_have_count(1)
    expect(rows).to_have_attribute("data-basis", "qwen")
    expect(count).to_have_attribute("max", "1048576")
    count.fill("1048576")
    expect(rows.locator("strong")).to_have_text("估算 $1.052578")
    count.fill("1048577")
    expect(page.locator("#price-legend")).to_contain_text("请输入 1 至 1048576 之间的整数")
    expect(rows.locator("strong", has_text="估算")).to_have_count(0)
    page.locator('[data-price-kind="video"]').click()
    expect(count).to_have_attribute("max", "15")


def test_model_price_budget_keeps_ties_and_the_same_dollar_limit(
    page: Page, site_url: str
) -> None:
    page.set_viewport_size({"width": 360, "height": 780})
    page.goto(f"{site_url}/models/?board=prices&kind=video")
    slider = page.locator("#price-ceiling")
    rows = page.locator("#price-rows li")
    costs = rows.locator("strong").all_text_contents()
    expect(slider).to_be_visible()
    assert len(set(costs)) > 1
    slider.press("Home")
    visible = page.locator("#price-rows li:visible")
    expect(visible).to_have_count(costs.count(costs[0]))
    assert set(visible.locator("strong").all_text_contents()) == {costs[0]}
    amount = costs[0].split("$")[1].replace(",", "")
    assert float(parse_qs(urlparse(page.url).query)["budget"][0]) == float(amount)
    page.reload()
    expect(visible).to_have_count(costs.count(costs[0]))
    expect(slider).to_have_attribute("aria-valuetext", re.compile("≤"))
    page.locator("#price-count").fill("15")
    assert float(parse_qs(urlparse(page.url).query)["budget"][0]) == float(amount)
    for text in visible.locator("strong").all_text_contents():
        assert float(text.split("$")[1].replace(",", "")) <= float(amount)
    if not visible.count():
        expect(page.locator("#price-legend")).to_contain_text("当前预算内没有")
    page.locator("#price-unlimited").click()
    expect(visible).to_have_count(len(costs))
    assert "budget" not in parse_qs(urlparse(page.url).query)
    page.locator("#price-count").fill("")
    expect(slider).to_be_hidden()
    expect(visible.first.locator("strong")).to_have_text("—")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


def test_model_prices_have_sources_context_and_units(page: Page, site_url: str) -> None:
    page.set_viewport_size({"width": 390, "height": 840})
    page.goto(f"{site_url}/models/?board=prices")
    room = page.locator("#price-room")
    expect(room).to_be_visible()
    expect(page.locator("#rank-board")).to_be_hidden()
    sheets = json.loads((ROOT / "blog/data/model_prices.json").read_bytes())
    assert json.loads(room.get_attribute("data-price-sheets") or "{}") == sheets
    for kind in ("video", "audio", "tts", "picture", "image", "text"):
        page.locator(f'[data-price-kind="{kind}"]').click()
        rows = page.locator("#price-rows li").evaluate_all(
            """list => list.map(el => [el.children[0].querySelector('a').getAttribute('href'),
            el.children[2].querySelector('strong').textContent,
            el.children[3].querySelector('a').href,
            el.children[3].querySelector('small').textContent, el.innerText])"""
        )
        assert rows
        prev = -1.0
        for search, estimate, url, date, description in rows:
            assert search.startswith("/search/?q=")
            current = float(estimate.split("$")[1].replace(",", ""))
            assert current >= prev and "undefined" not in description
            prev = current
            vendor = next(s for s in sheets.values() if s["source"] == url.split("#")[0])
            assert vendor["checked"] in date and ("沿用" in date) == vendor["retained"]
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.locator("#price-query").fill("DeepSeek")
    page.locator("#price-count").fill("100000")
    page.locator("#price-output").fill("3000")
    expect(page.locator("#price-rows")).to_contain_text("峰时")
    expect(page.locator("#price-rows")).to_contain_text("谷时")
    for item in sheets["DeepSeek"]["rates"]:
        row = page.locator(f'#price-rows [data-basis="{item["basis"]}"]', has_text=item["name"])
        expect(row).to_have_count(1)
        amount = float(row.locator("strong").inner_text().split("$")[1])
        assert amount == pytest.approx((100000 * item["input"] + 3000 * item["output"]) / 1e6)
    page.reload()
    expect(page.locator("#price-output")).to_have_value("3000")
    page.locator("#price-count").fill("-1")
    expect(page.locator("#price-rows strong").first).to_have_text("—")
    page.locator('[data-price-kind="video"]').click()
    page.locator("#price-size").select_option("720p")
    sizes = page.locator("#price-rows li > div:first-child small").all_text_contents()
    assert sizes and set(sizes) == {"720p"}
    assert _basic_wcag_violations(page) == []


def test_model_catalog_direct_link_skips_hidden_ranking_effects_until_needed(
    page: Page, site_url: str
) -> None:
    page.set_viewport_size({"width": 390, "height": 720})
    page.emulate_media(reduced_motion="no-preference")
    page.add_init_script("""
        const getContext = HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext = function(...args) {
            if (this.matches(".rank-orbit,.rank-flight")) this.dataset.allocated = "1";
            return getContext.apply(this, args);
        };
    """)
    page.goto(f"{site_url}/models/?board=catalog&q=DeepSeek%20R1")
    expect(page.locator("#catalog-list > li").first).to_contain_text(
        re.compile(r"deepseek[_. -]?r1", re.I)
    )
    expect(page.locator("#rank-year-template")).to_have_count(1)
    expect(page.locator("#rank-annual, #rank-board canvas[data-allocated]")).to_have_count(0)
    page.locator('[data-rank-group="公开评测"]').click()
    page.locator("#rank-podium").scroll_into_view_if_needed()
    expect(page.locator(".rank-orbit[data-allocated]")).to_have_count(3)
    page.wait_for_function("""() => [...document.querySelectorAll('.rank-orbit')].every(
      e => e.getContext('2d').getImageData(0,0,e.width,e.height).data.some(x => x > 0))""")


def test_model_catalog_filters_specs_without_borrowing_platform_prices(
    page: Page, site_url: str
) -> None:
    requests = []
    page.on("request", lambda request: requests.append(request.url))
    page.set_viewport_size({"width": 360, "height": 810})
    page.goto(f"{site_url}/models/")
    assert not any("model-catalog.json" in url for url in requests)
    page.locator('[data-rank-group="模型库"]').click()
    items = page.locator("#catalog-list li")
    expect(items.first).to_be_visible()
    page.locator(".catalog-quick button", has_text="Qwen").click()
    page.locator("#catalog-source").select_option("publisher")
    page.locator("#catalog-size").select_option("0.8B")
    page.locator("#catalog-q").fill("Qwen3.5-0.8B")
    small = items.filter(has=page.locator("a", has_text=re.compile("^Qwen/Qwen3[.]5-0[.]8B$")))
    expect(small).to_be_visible()
    expect(small.locator(":scope > div").first).to_contain_text("0.8B")
    expect(small.locator(":scope > div").nth(1)).to_have_text("—")
    expect(small.locator("a").last).to_have_attribute(
        "href", "https://huggingface.co/Qwen/Qwen3.5-0.8B"
    )
    page.reload()
    expect(small).to_be_visible()
    page.locator("#catalog-clear").click()
    page.locator("#catalog-q").fill("AHN-DN-for-Qwen-2.5-Instruct-14B")
    expect(items.first.locator(":scope > div").first).to_contain_text("组件 51.1M")
    page.locator("#catalog-size").select_option("14B")
    expect(items).to_have_count(0)
    page.locator("#catalog-clear").click()
    page.locator(".catalog-quick button", has_text="DeepSeek").click()
    page.locator("#catalog-active").select_option("37B")
    expect(items.first).to_contain_text("激活 37B")
    expect(items.first).to_contain_text("671B")
    card = items.first.locator('a[title*="参数来源"]')
    expect(card).to_have_attribute(
        "href",
        re.compile(r"^https://huggingface.co/deepseek-ai/[^/]+/blob/[a-f0-9]{40}/README.md$"),
    )
    page.locator("#catalog-clear").click()
    page.locator('[data-band="small"]').click()
    expect(page.locator('[data-band="small"]')).to_have_attribute("aria-pressed", "true")
    page.locator("#catalog-clear").click()
    page.locator("#catalog-next").click()
    expect(page.locator("#catalog-page")).to_contain_text("2 /")
    page.locator("#catalog-source").select_option("channel")
    expect(items.first.locator("a").last).to_have_attribute(
        "href", re.compile("^https://openrouter.ai/")
    )
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert _basic_wcag_violations(page) == []
    page.locator('[data-rank-group="公开评测"]').click()
    expect(page.locator("#rank-board")).to_be_visible()
    page.go_back()
    expect(page.locator("#catalog-source")).to_have_value("channel")
    assert all(url.startswith(site_url + "/") for url in requests)


@pytest.mark.parametrize("status", [503, 200])
def test_model_board_mobile_keeps_official_information_if_reading_fails(
    page: Page, site_url: str, status: int
) -> None:
    page.set_viewport_size({"width": 360, "height": 740})
    page.route(
        "**/models/reading/*.json",
        lambda route: route.fulfill(status=status, body='{"label":"wrong version","docs":[]}'),
    )
    page.goto(f"{site_url}/models/?board=asr-zh")
    expect(page.locator("#rank-explanation")).to_contain_text("暂时无法读取")
    row = page.locator(".rank-entry").nth(2)
    row.click()
    expect(page.locator("#rank-model")).to_be_focused()
    expect(page.locator(".rank-outbound a").first).to_be_in_viewport()
    expect(page.locator("#rank-links a")).to_have_count(0)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.locator(".rank-back").click()
    expect(page.locator("#rank-controls")).to_be_in_viewport()


def test_trends_initializes_and_all_primary_controls_change_real_state(
    page: Page, site_url: str
) -> None:
    response = page.goto(f"{site_url}/trends/?window=30d", wait_until="networkidle")
    assert response is not None and response.ok

    workbench = page.locator("#trend-workbench")
    status = page.locator("#trend-status")
    expect(status).to_contain_text(_STATUS_READY_OR_EMPTY, timeout=15_000)
    expect(status).not_to_have_class(re.compile(r"\bis-error\b"))
    expect(page.locator("#trend-result-count")).to_contain_text("个主题")

    page.locator('[data-trend-view="list"]').click()
    expect(workbench).to_have_attribute("data-view", "list")
    topic_cards = page.locator("#trend-list .trend-card__button")
    # A recovered archive can have too little recent evidence for any topic to
    # pass the minimum-unique-events threshold. An empty topic list is a valid,
    # non-error render, so only a populated window exercises card interactions.
    evidence_shortage = topic_cards.count() == 0
    if evidence_shortage:
        expect(status).not_to_have_class(re.compile(r"\bis-error\b"))
        expect(page.locator("#trend-result-count")).to_contain_text("个主题")
    else:
        expect(topic_cards.first).to_be_visible()
    assert "view=list" in page.url

    if not evidence_shortage:
        page.locator('[data-trend-view="matrix"]').click()
        expect(workbench).to_have_attribute("data-view", "matrix")
        expect(page.locator("#trend-matrix-panel")).to_be_visible()

    page.locator('[data-trend-window="7d"]').click()
    expect(page.locator("#trend-stat-window")).to_have_text("7 天", timeout=15_000)
    expect(page.locator('[data-trend-window="7d"]')).to_have_attribute("aria-pressed", "true")
    assert "window=7d" in page.url

    page.locator("#trend-signal-trigger").click()
    page.locator('#trend-signal-listbox [role="option"][data-value="all"]').click()
    expect(page.locator("#trend-signal-trigger")).to_have_attribute("aria-expanded", "false")

    source_value = _select_first_nonempty_trend_facet(page, "source")
    if source_value:
        expect(page.locator("#trend-filter-summary")).to_contain_text("来源")
        assert "source=" in page.url

    scenario_value = _select_first_nonempty_trend_facet(page, "scenario")
    if scenario_value:
        expect(page.locator("#trend-filter-summary")).to_contain_text("场景")
        assert "scenario=" in page.url

    page.locator("#trend-clear").click()
    expect(page.locator("#trend-filter-summary")).to_have_attribute("data-active", "false")
    expect(page.locator("#trend-filter-summary")).to_have_text(
        re.compile(r"共 \d+ 个主题，技术优先，编号为综合热度排名。")
    )
    assert "source=" not in page.url and "scenario=" not in page.url

    # The shorter window may legitimately have no repeated evidence. Return to the
    # 30 day window before exercising topic details, when there are any.
    page.locator('[data-trend-window="30d"]').click()
    expect(workbench).to_have_attribute("data-load-state", "ready", timeout=15_000)
    expect(status).to_contain_text(_STATUS_READY_OR_EMPTY, timeout=15_000)
    expect(page.locator("#trend-stat-window")).to_have_text("30 天")

    if not evidence_shortage:
        page.locator('[data-trend-view="list"]').click()
        first_topic = page.locator("#trend-list .trend-card__button").first
        first_topic.click()
        expect(workbench).to_have_attribute("data-detail", "open")
        expect(page.locator("#trend-detail .trend-link--graph")).to_be_visible(timeout=15_000)
        assert "topic=" in page.url

        page.locator("#trend-detail [data-close-trend-detail]").click()
        expect(workbench).to_have_attribute("data-detail", "closed")
        assert "topic=" not in page.url

        page.locator('[data-trend-view="matrix"]').click()
        matrix = page.locator("#trend-matrix")
        box = matrix.bounding_box()
        assert box is not None
        matrix.click(position={"x": box["width"] / 2, "y": box["height"] / 2})
        expect(workbench).to_have_attribute("data-detail", "open", timeout=15_000)
        expect(page.locator("#trend-detail .trend-link--graph")).to_be_visible(timeout=15_000)


def test_trends_typography_uses_the_shared_site_scale(
    page: Page, site_url: str
) -> None:
    runtime_errors: list[str] = []
    page.on("pageerror", lambda error: runtime_errors.append(str(error)))
    page.set_viewport_size({"width": 1440, "height": 900})
    response = page.goto(f"{site_url}/trends/?window=30d", wait_until="networkidle")
    assert response is not None and response.ok
    expect(page.locator("#trend-status")).to_contain_text(_STATUS_READY_OR_EMPTY, timeout=15_000)

    desktop = page.evaluate(
        """
        () => {
          const style = (selector) => getComputedStyle(document.querySelector(selector));
          return {
            title: style("#trend-page-title").fontSize,
            titleLine: style("#trend-page-title").lineHeight,
            titleWeight: style("#trend-page-title").fontWeight,
            lead: style(".trend-hero__lead").fontSize,
            module: style(".trend-stage__toolbar h2").fontSize,
            moduleLine: style(".trend-stage__toolbar h2").lineHeight,
            control: style("#trend-query").fontSize,
            button: style('[data-trend-window="30d"]').fontSize,
            buttonFamily: style('[data-trend-window="30d"]').fontFamily,
            buttonLine: style('[data-trend-window="30d"]').lineHeight,
            buttonWeight: style('[data-trend-window="30d"]').fontWeight,
            inputFamily: style("#trend-query").fontFamily,
            inputLine: style("#trend-query").lineHeight,
            inputWeight: style("#trend-query").fontWeight,
            selectFamily: style(".trend-select__trigger").fontFamily,
            selectLine: style(".trend-select__trigger").lineHeight,
            selectWeight: style(".trend-select__trigger").fontWeight,
            kickerLine: style(".trend-kicker").lineHeight,
          };
        }
        """
    )
    assert desktop["title"] == "30px"
    assert desktop["titleLine"] == "36px"
    assert desktop["titleWeight"] == "600"
    assert desktop["lead"] == "14px"
    assert desktop["module"] == "18px"
    assert float(desktop["moduleLine"].removesuffix("px")) == pytest.approx(24.3, abs=0.1)
    assert desktop["control"] == "13px"
    assert desktop["button"] == "13px"
    assert desktop["buttonFamily"] == desktop["inputFamily"]
    assert desktop["selectFamily"] == desktop["inputFamily"]
    assert float(desktop["buttonLine"].removesuffix("px")) == pytest.approx(19.5, abs=0.1)
    assert float(desktop["inputLine"].removesuffix("px")) == pytest.approx(19.5, abs=0.1)
    assert float(desktop["selectLine"].removesuffix("px")) == pytest.approx(19.5, abs=0.1)
    assert {desktop["buttonWeight"], desktop["inputWeight"], desktop["selectWeight"]} == {"600"}
    assert float(desktop["kickerLine"].removesuffix("px")) == pytest.approx(15.95, abs=0.1)

    page.set_viewport_size({"width": 1440, "height": 901})
    expect(page.locator("#trend-page-title")).to_have_css("font-size", "30px")
    expect(page.locator(".trend-hero__lead")).to_have_css("line-height", "23.1px")

    response = page.goto(f"{site_url}/search/", wait_until="domcontentloaded")
    assert response is not None and response.ok
    expect(page.locator(".search-page__title")).to_have_css("font-size", desktop["title"])
    expect(page.locator(".search-page__lead")).to_have_css("font-size", desktop["lead"])
    query_box = page.locator(".search-field--query")
    assert query_box.evaluate(
        """el => {
          const {left, right, width} = el.getBoundingClientRect();
          return width < innerWidth / 2 && Math.abs(left + right - document.documentElement.clientWidth) < 1;
        }"""
    )
    expect(page.locator("#search-additional")).to_be_hidden()
    base_glow = query_box.evaluate("el => getComputedStyle(el).boxShadow")
    assert base_glow != "none"
    page.locator("#search-query").focus()
    expect(query_box).not_to_have_css("box-shadow", base_glow)

    page.set_viewport_size({"width": 390, "height": 844})
    response = page.goto(f"{site_url}/trends/?window=30d", wait_until="networkidle")
    assert response is not None and response.ok
    expect(page.locator("#trend-page-title")).to_have_css("font-size", "27px")
    expect(page.locator("#trend-query")).to_have_css("font-size", "16px")
    assert runtime_errors == []


@pytest.mark.parametrize("width", [390, 1440])
def test_all_regular_modules_share_one_dom_typography_hierarchy(
    page: Page, site_url: str, public_dir: Path, width: int
) -> None:
    page.set_viewport_size({"width": width, "height": 900})
    home = BeautifulSoup((public_dir / "index.html").read_text(encoding="utf-8"), "html.parser")
    article_url = home.select_one("[data-entry-link]")["href"]
    # The most recent article may have no expandable source. Keep a real
    # folded article in the sample irrespective of the current feed order.
    folded_article = _story_with_tree(public_dir)
    routes = (
        "/",
        "/posts/",
        "/archive/",
        "/search/",
        "/models/",
        "/tags/",
        "/categories/",
        "/trends/rag/",
        "/about/",
        "/trends/?window=30d",
        "/scenarios/",
        "/404.html",
        urlparse(article_url).path,
        folded_article,
    )
    # Compare the actual cascade, including module-specific overrides and
    # utility classes. An intentional state color (e.g. selection) is separate.
    roles = {
        "title": "h1.site-page-title, h1.site-reading-title",
        "kicker": ".site-page-kicker, .lineage-card__kicker",
        "section": "h2.site-section-title, .site-reading-body h2",
        "lead": ".site-page-lead",
        "input": (
            "#search-query, #trend-query, #graph-search, #signal-query, "
            "#topic-query, [data-kw-input], .missing-search input"
        ),
        "command": ".terminal-input",
    }
    samples: dict[str, dict[str, str]] = {}
    for route in dict.fromkeys(routes):
        response = page.goto(f"{site_url}{route}", wait_until="domcontentloaded")
        assert response is not None and response.ok, route
        expect(page.locator(roles["title"])).to_be_visible()
        if route == folded_article:
            page.locator("#source-record > summary").click()
            expect(page.locator("#source-record .site-reading-body h2").first).to_be_visible()
        styles = page.evaluate(
            """
            roles => Object.fromEntries(Object.entries(roles).map(([role, selector]) => {
              const keys = ["fontFamily", "fontSize", "lineHeight", "fontWeight",
                            "letterSpacing", "color", "textShadow"];
              return [role, [...document.querySelectorAll(selector)].map(node => {
                const style = getComputedStyle(node);
                return Object.fromEntries(keys.map(key => [key, style[key]]));
              })];
            }))
            """,
            roles,
        )
        for role, instances in styles.items():
            for style in instances:
                assert style == samples.setdefault(role, style), (route, role)
                assert style["textShadow"] == "none", (route, role)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), route
    assert samples["title"]["fontSize"] == ("30px" if width == 1440 else "27px")
    assert samples["title"]["lineHeight"] == ("36px" if width == 1440 else "32.4px")
    assert samples["title"]["fontWeight"] == "600"
    assert samples["section"]["fontSize"] == ("18px" if width == 1440 else "16px")
    assert samples["input"]["fontSize"] == ("13px" if width == 1440 else "16px")
    assert samples["input"]["fontWeight"] == "600"
    assert samples["command"]["fontFamily"] == samples["kicker"]["fontFamily"]


def test_graph_canvas_and_controls_share_the_site_font_families(
    page: Page, site_url: str
) -> None:
    page.set_viewport_size({"width": 1440, "height": 900})
    page.goto(site_url, wait_until="domcontentloaded")
    family = page.locator(".site-page-title").evaluate("el => getComputedStyle(el).fontFamily")
    response = page.goto(f"{site_url}/scenarios/", wait_until="domcontentloaded")
    assert response is not None and response.ok
    expect(page.locator("#graph-workbench")).to_have_attribute("data-view", "trends")
    page.locator('[data-graph-mode="overview"]').click()
    page.wait_for_function("() => window.graphEngine && window.graphEngine.cy")
    expect(page.locator(".graph-console .site-page-title")).to_have_css("font-size", "30px")
    expect(page.locator(".mode-button").first).to_have_css("font-size", "13px")
    expect(page.locator(".graph-search input")).to_have_css("font-size", "13px")
    graph_fonts = page.evaluate(
        """
        () => {
          const family = (selector) =>
            getComputedStyle(document.querySelector(selector)).fontFamily;
          const sharedSans = getComputedStyle(document.documentElement)
            .getPropertyValue("--site-font-sans")
            .trim();
          const nodeStyle = window.graphEngine
            ._getStylesheet()
            .find((entry) => entry.selector === "node")
            .style;
          return {
            title: family(".graph-console .site-page-title"),
            mode: family(".mode-button"),
            search: family(".graph-search > label"),
            chip: family(".graph-stage__mode-chip"),
            detail: family(".graph-detail__header h2"),
            sharedSans,
            node: nodeStyle["font-family"],
          };
        }
        """
    )
    assert {
        graph_fonts["title"],
        graph_fonts["mode"],
        graph_fonts["search"],
        graph_fonts["chip"],
        graph_fonts["detail"],
    } == {family}
    assert graph_fonts["node"] == graph_fonts["sharedSans"]

    page.set_viewport_size({"width": 390, "height": 844})
    response = page.goto(f"{site_url}/scenarios/", wait_until="domcontentloaded")
    assert response is not None and response.ok
    expect(page.locator(".graph-console .site-page-title")).to_have_css("font-size", "27px")
    expect(page.locator(".mode-button").first).to_have_css("font-size", "13px")


def test_touch_inputs_avoid_mobile_browser_zoom(
    browser: Browser, site_url: str
) -> None:
    context = browser.new_context(
        viewport={"width": 844, "height": 390},
        has_touch=True,
        is_mobile=True,
        reduced_motion="reduce",
    )
    page = context.new_page()
    try:
        response = page.goto(f"{site_url}/trends/?window=30d", wait_until="networkidle")
        assert response is not None and response.ok
        expect(page.locator("#trend-status")).to_contain_text(
            _STATUS_READY_OR_EMPTY, timeout=15_000
        )
        expect(page.locator("#trend-query")).to_have_css("font-size", "16px")
        response = page.goto(f"{site_url}/scenarios/", wait_until="domcontentloaded")
        assert response is not None and response.ok
        expect(page.locator(".graph-search input")).to_have_css("font-size", "16px")
        expect(page.locator("#signal-query")).to_have_css("font-size", "16px")
        for route, selector in (
            ("/", "[data-kw-input]"),
            ("/tags/", "#topic-query"),
            ("/search/", "#search-query"),
            ("/posts/", ".terminal-input"),
        ):
            page.goto(site_url + route, wait_until="domcontentloaded")
            expect(page.locator(selector)).to_have_css("font-size", "16px")
    finally:
        context.close()


def _technical_order(page: Page, base: Path, index: dict, data: dict) -> list[str]:
    """Independent ranking oracle over the actual emitted canonical events."""
    kinds = json.loads(page.locator("[data-matrix-words]").get_attribute("data-kinds") or "{}")
    subjects = [item for item in data["trends"] if kinds.get(item["topic"]) not in {"机构", "品牌"}]
    links = {item["topic"]: set() for item in subjects}
    end = datetime.fromisoformat(data["basis"]["as_of"].replace("Z", "+00:00"))
    start = end - timedelta(days={"24h": 1, "7d": 7, "30d": 30}[data["window"]])
    for part in index["history"]:
        for row in json.loads((base / part["path"]).read_text())["rows"]:
            if start <= datetime.fromisoformat(row["at"].replace("Z", "+00:00")) <= end:
                terms = set(row["terms"]).intersection(links)
                for term in terms:
                    links[term].update(terms - {term})
    roles = {"架构", "方法", "工艺", "协议", "场景", "领域"}
    subjects.sort(key=lambda row: (
        -sum(kinds.get(term) in roles for term in links[row["topic"]]),
        -len(links[row["topic"]]), -row["counts"]["current"],
    ))
    return [row["id"] for row in subjects]


@pytest.mark.parametrize("window", ["24h", "7d", "30d"])
def test_graph_and_trends_share_a_window_and_rendering(
    page: Page, site_url: str, public_dir: Path, window: str
) -> None:
    base = public_dir / "data/stack-trends"
    index = json.loads((base / "index.json").read_text())
    data = json.loads((base / index["windows"][window]["path"]).read_text())
    expected = [item["id"] for item in data["trends"]]
    page.set_viewport_size({"width": 1440, "height": 920})
    page.goto(f"{site_url}/trends/?view=matrix&window={window}", wait_until="networkidle")
    expect(page.locator("#trend-workbench")).to_have_attribute("data-load-state", "ready")
    collected = json.loads((public_dir / "data/lineage/index.json").read_text())["generated_at"]
    assert data["basis"]["as_of"] == index["refresh_as_of"] == collected
    expect(page.locator("#trend-workbench")).to_have_attribute(
        "data-snapshot-sha256", index["windows"]["30d"]["sha256"]
    )
    expect(page.locator("#trend-refresh-as-of")).to_have_attribute("datetime", collected)
    expect(page.locator("#trend-data-as-of")).to_have_attribute("datetime", index["data_as_of"])
    expect(page.locator("#trend-refresh-as-of")).to_contain_text("最近采集")

    def ranking(selector: str, caption: str) -> list[list[str]]:
        return page.locator(selector).evaluate_all(
            """(rows, caption) => rows.map(row => [
              row.dataset.topicId, row.querySelector(caption).textContent,
              row.querySelector(".kw-mini-ink")?.getAttribute("d") || "",
              row.querySelector(".kw-mini")
                ? getComputedStyle(row.querySelector(".kw-mini")).color : ""
            ])""",
            caption,
        )

    rows = ranking("#trend-list [data-topic-id]", ".trend-card__meta")
    kinds = json.loads(page.locator("[data-matrix-words]").get_attribute("data-kinds") or "{}")
    ordered = sorted(data["trends"], key=lambda item: kinds.get(item["topic"]) in {"机构", "品牌"})
    assert [row[0] for row in rows] == [item["id"] for item in ordered]
    assert page.locator("#trend-list .trend-card__rank").all_text_contents() == [
        f"{expected.index(item['id']) + 1:02d}" for item in ordered
    ]
    # Check actual pixels on all layers at fixed geometry. The graph now
    # shows an evidence-filtered neighbourhood rather than the heat board.
    def matrix_images() -> list[str]:
        page.locator("#trend-matrix").evaluate(
            """canvas => {
              canvas.style.cssText = "width: 880px; height: 610px; flex: none; min-height: 0";
              canvas.parentElement.style.cssText = "width: 882px; flex: none";
            }"""
        )
        page.wait_for_function(
            """() => document.querySelector('#trend-matrix').width === 880 &&
               document.querySelector('.trend-matrix-light').width === 880"""
        )
        return page.locator("#trend-matrix-panel canvas").evaluate_all(
            "canvases => canvases.map(canvas => canvas.toDataURL())"
        )

    reference = matrix_images() if expected else []
    nav = page.locator('.site-header__nav a[href*="/scenarios/"]')
    expect(nav).to_have_attribute("href", re.compile("window=" + window))
    nav.click()
    page.wait_for_load_state("networkidle")
    expect(page.locator("#graph-workbench")).to_have_attribute("data-signal-state", "ready")
    expect(page.locator("#signal-as-of")).to_have_attribute("datetime", collected)
    expect(page.locator("#signal-as-of")).to_contain_text("最近采集")
    assert not page.evaluate("Boolean(window.graphEngine)")
    technical = _technical_order(page, base, index, data)
    by_id = {row[0]: row for row in rows}
    assert ranking("#signal-list [data-topic-id]", "small") == [by_id[key] for key in technical]
    total = data.get("basis", {}).get("current", {}).get("total")
    if window == "24h" and not technical and total is not None:
        kinds = json.loads(page.locator("[data-matrix-words]").get_attribute("data-kinds") or "{}")
        brands = len(expected) or sum(kinds.get(item["name"]) in {"机构", "品牌"} for item in data["discovery"])
        expect(page.locator("[data-signal-filter=brands] span")).to_have_text(str(brands))
        expect(page.locator("#signal-message")).to_be_hidden()
        expect(page.locator("#trend-matrix")).to_be_hidden()
        expect(page.locator(".orbit-total strong")).to_have_text(str(total))
        if total:
            expect(page.locator(".orbit-preview")).to_be_visible()
        else:
            expect(page.locator(".orbit-summary")).to_be_visible()
            expect(page.locator(".orbit-times button, .orbit-preview[href]")).to_have_count(0)
        if expected:
            page.locator("[data-signal-filter=brands]").click()
            expect(page.locator("[data-event-orbit]")).to_be_hidden()
            expect(page.locator("#trend-matrix")).to_be_visible()
            page.locator("[data-signal-filter=all]").click()
            expect(page.locator(".orbit-total strong")).to_have_text(str(total))
            expect(page.locator(".orbit-preview")).to_be_visible()
        return
    expect(page.locator("[data-signal-filter=brands] span")).to_have_text(str(len(rows) - len(technical)))
    if not technical:
        expect(page.locator("#signal-message")).to_be_visible()
        expect(page.locator("#trend-matrix")).to_be_hidden()
        expect(page.locator("#signal-selection")).to_be_hidden()
        return

    graph = matrix_images()
    assert len(reference) == len(graph) == 3
    assert all(image.startswith("data:image/png") and len(image) > 1000 for image in reference + graph)
    assert matrix_images() == graph
    points = page.evaluate("graphSignals.model.points")
    assert points[0]["id"] == technical[0]
    assert all(point["id"] in technical and point["shared"] > 0 for point in points[1:])
    assert all(facet["role"] in {"场景", "方法", "架构", "协议", "工艺"}
               for point in points for facet in point["facets"])
    matrix = page.locator("#trend-matrix")
    matrix.focus()
    matrix.press("ArrowRight")
    expect(page.locator("#trend-matrix-tooltip")).to_be_visible()
    matrix.press("Enter")
    selected_id = points[1 % len(points)]["id"]
    selected = next(row for row in data["trends"] if row["id"] == selected_id)
    expect(page.locator("#signal-topic")).to_have_text(selected["topic"])
    expect(page.locator("#signal-change")).to_have_text(by_id[selected_id][1])
    assert parse_qs(urlparse(page.url).query)["topic"] == [selected["id"]]
    page.locator("#signal-focus").click()
    expect(page.locator("#detail-name")).to_have_text(selected["topic"], timeout=15_000)
    expect(page.locator("#detail-signal-summary")).to_contain_text(by_id[selected_id][1])
    link = page.locator("#detail-trend-link")
    expect(link).to_be_visible()
    params = parse_qs(urlparse(link.get_attribute("href") or "").query)
    assert params["window"] == [window]
    assert params["topic"] == [selected["id"]]
    topic = json.loads((base / index["topics"][selected["id"]]["path"]).read_text())
    end = datetime.fromisoformat(data["basis"]["as_of"].replace("Z", "+00:00"))
    start = end - timedelta(days={"24h": 1, "7d": 7, "30d": 30}[window])
    # The graph serialises Unicode slugs, while the evidence can contain
    # literal Chinese. Compare browser destinations, including the origin,
    # query and fragment. A reserved escape such as %2F must stay escaped.
    article_paths = [
        entry["internal_url"]
        for entry in topic["evidence"]
        if start <= datetime.fromisoformat(entry["published_at"].replace("Z", "+00:00")) <= end
    ][:6]
    destinations = page.evaluate(
        "paths => paths.map(path => new URL(path, location.origin).href)", article_paths
    )
    assert page.locator(".detail-article-link").evaluate_all(
        "links => links.map(a => a.href)"
    ) == destinations
    page.go_back()
    expect(page.locator("#signal-topic")).to_have_text(selected["topic"])
    expect(page.locator("#trend-matrix")).to_be_visible()
    assert not page.evaluate("Boolean(window.graphEngine)")
    # A detour through the full archive must not replace the chosen subject
    # with the default core node when opening a neighbourhood.
    page.locator('[data-graph-mode="overview"]').click()
    page.wait_for_selector(".graph-badges button")
    page.locator('[data-graph-mode="focus"]').click()
    expect(page.locator("#detail-name")).to_have_text(selected["topic"], timeout=15_000)
    expect(page.locator("#detail-signal-summary")).to_contain_text(by_id[selected_id][1])


@pytest.mark.parametrize("route,prefix", [("scenarios", "graph"), ("trends", "trend")])
def test_sparse_day_clock_matches_event_archive_and_clears_on_switch(
    page: Page, site_url: str, public_dir: Path, route: str, prefix: str
) -> None:
    base = public_dir / "data/stack-trends"
    manifest = json.loads((base / "index.json").read_text())
    day = json.loads((base / manifest["windows"]["24h"]["path"]).read_text())
    if day["trends"] or not day.get("basis", {}).get("current", {}).get("total"):
        pytest.skip("no sparse day in the current archive")
    end = datetime.fromisoformat(day["basis"]["as_of"].replace("Z", "+00:00"))
    events = [
        row for chunk in manifest["history"]
        for row in json.loads((base / chunk["path"]).read_text())["rows"]
        if end - timedelta(hours=24) <= datetime.fromisoformat(row["at"].replace("Z", "+00:00")) <= end
    ]
    events.sort(key=lambda row: datetime.fromisoformat(row["at"].replace("Z", "+00:00")), reverse=True)
    page.set_viewport_size({"width": 393, "height": 796})
    page.goto(site_url + f"/{route}/?window=24h&signal=rising", wait_until="networkidle")
    orbit = page.locator("[data-event-orbit]")
    expect(orbit).to_be_visible()
    assert "signal" not in parse_qs(urlparse(page.url).query)
    assert "24h" in page.url and not page.evaluate("window.innerWidth < document.documentElement.scrollWidth")
    more = orbit.locator("[data-orbit-more]")
    for _ in range((len(events) - 1) // 12):
        more.click()
    expect(more).to_be_hidden()
    expected = page.evaluate(
        "paths => paths.map(path => new URL(path, location.origin).href)",
        [r["url"] for r in events],
    )
    assert orbit.locator("ol a").evaluate_all("links => links.map(link => link.href)") == expected
    for url in expected:
        path = unquote(urlparse(url).path).strip("/")
        assert (public_dir / path / "index.html").is_file()
    buttons = orbit.locator(".orbit-times button")
    assert 0 < buttons.count() <= min(12, len(events))
    buttons.first.click()
    expect(buttons.first).to_have_attribute("aria-pressed", "true")
    active = orbit.locator("ol a[aria-current=true]")
    expect(active).to_have_count(1)
    expect(orbit.locator(".orbit-preview")).to_have_attribute("href", active.get_attribute("href") or "")
    page.locator(f'[data-{prefix}-window="7d"]').click()
    expect(orbit).to_be_hidden()
    expect(orbit.locator("ol a, canvas.graph-nebula, .orbit-times button")).to_have_count(0)
    expect(orbit.locator(".orbit-preview")).not_to_have_attribute("href", re.compile(".+"))
    expect(page.locator(f'[data-{prefix}-window="7d"]')).to_have_attribute("aria-pressed", "true")


@pytest.mark.parametrize("route,prefix", [("scenarios", "graph"), ("trends", "trend")])
def test_sparse_day_can_show_verified_totals_without_event_details(
    page: Page, site_url: str, public_dir: Path, route: str, prefix: str
) -> None:
    base = public_dir / "data/stack-trends"
    manifest = json.loads((base / "index.json").read_text())
    day = json.loads((base / manifest["windows"]["24h"]["path"]).read_text())
    if day["trends"] or not day.get("basis") or not manifest.get("history"):
        pytest.skip("no sparse day with history")
    current = day["basis"]["current"]["total"]
    previous = day["basis"]["previous"]["total"]
    page.set_viewport_size({"width": 320, "height": 740})
    pending: list[Route] = []
    pattern = "**/data/stack-trends/windows/keywords-*.json"
    page.route(pattern, lambda route: pending.append(route))
    with page.expect_request(pattern):
        page.goto(site_url + f"/{route}/?window=24h", wait_until="domcontentloaded")
    orbit = page.locator("[data-event-orbit]")
    expect(orbit).to_be_visible()
    expect(orbit.locator(".orbit-summary strong")).to_have_text(f"{previous} → {current}")
    expect(orbit.locator(".orbit-total strong")).to_have_text(str(current))
    expect(orbit.locator(".orbit-times button, a[href]")).to_have_count(0)
    assert not page.evaluate("document.documentElement.scrollWidth > innerWidth")
    assert pending
    for request in pending:
        request.abort()
    page.unroute(pattern)
    page.wait_for_load_state("networkidle")
    expect(orbit.locator(".orbit-summary")).to_be_visible()
    expect(orbit.locator(".orbit-times button, a[href]")).to_have_count(0)
    orbit.get_by_role("button", name="查看近 7 天").click()
    expect(orbit).to_be_hidden()
    expect(page.locator(f'[data-{prefix}-window="7d"]')).to_have_attribute("aria-pressed", "true")


def test_graph_quick_filters_share_keyword_board_ranks_and_links(
    page: Page, site_url: str, public_dir: Path
) -> None:
    base = public_dir / "data/stack-trends"
    index = json.loads((base / "index.json").read_text())
    data = json.loads((base / index["windows"]["30d"]["path"]).read_text())
    page.set_viewport_size({"width": 1440, "height": 900})
    page.goto(f"{site_url}/scenarios/?word=Claude&word=OpenAI", wait_until="networkidle")
    buttons = page.locator("#signal-list button")
    nav = page.locator('.site-header__nav a[href*="/trends/"]')
    technical = _technical_order(page, base, index, data)
    kinds = json.loads(page.locator("[data-matrix-words]").get_attribute("data-kinds") or "{}")
    for signal in ("new", "rising", "all"):
        # The word board includes title-only terms without graph nodes. Keep
        # their slots so matrix and word board always agree on a term's rank.
        states = {"new": {"emerging", "returning"}, "rising": {"rising"}, "all": set()}
        matches = [row for row in data["discovery"] if row["state"] in states[signal]]
        matches.sort(key=lambda row: kinds.get(row["name"]) in {"机构", "品牌"})
        order = {word["name"]: i for i, word in enumerate(matches, 1)}
        expected = []
        for item in data["trends"]:
            if signal != "all" and item.get("comparison", item)["state"] != signal:
                continue
            rank = order.setdefault(item["topic"], len(order) + 1)
            expected.append([item["id"], f"{rank:02d}"])
        expected.sort(key=lambda row: int(row[1]))
        all_ranks = expected
        expected = ([[key, f"{i:02d}"] for i, key in enumerate(technical, 1)] if signal == "all"
                    else [row for row in all_ranks if row[0] in technical])
        tab = page.locator(f'[data-signal-filter="{signal}"]')
        expect(tab.locator("span")).to_have_text(str(len(expected)))
        if not expected and signal != "all":
            expect(tab).to_be_disabled()
            continue
        tab.click()
        expect(tab).to_have_attribute("aria-pressed", "true")
        assert buttons.evaluate_all(
            """rows => rows.map(row => [
              row.dataset.topicId, row.querySelector('.signal-rank').textContent
            ])"""
        ) == expected
        params = parse_qs(urlparse(nav.get_attribute("href") or "").query)
        assert params.get("signal", ["all"]) == [signal]
        assert params["word"] == ["Claude", "OpenAI"]
        if not expected or signal == "all":
            continue
        buttons.last.click()
        nav.click()
        expect(page.locator("#trend-workbench")).to_have_attribute("data-load-state", "ready")
        expect(page.locator("#trend-signal")).to_have_value(signal)
        assert page.locator("#trend-list [data-topic-id]").evaluate_all(
            """rows => rows.map(row => [
              row.dataset.topicId, row.querySelector('.trend-card__rank').textContent
            ])"""
        ) == all_ranks
        page.go_back()
        expect(tab).to_have_attribute("aria-pressed", "true")
        expect(buttons.last).to_have_attribute("aria-pressed", "true")


def test_graph_board_links_to_the_same_keywords_counts_and_curves(
    page: Page, site_url: str, public_dir: Path
) -> None:
    base = public_dir / "data/stack-trends"
    index = json.loads((base / "index.json").read_text())
    data = json.loads((base / index["windows"]["30d"]["path"]).read_text())
    words = {item["name"]: item for item in data["discovery"]}
    if not words:
        pytest.skip("window has no keyword candidates")
    page.goto(site_url + "/scenarios/", wait_until="networkidle")
    page.locator("[data-words-open]").click()
    modal = page.get_by_role("dialog", name="关键词榜")
    expect(modal).to_be_visible()

    def board(selector: str) -> list[list[str]]:
        return page.locator(selector).evaluate_all(
            """rows => rows.map(row => [
              row.querySelector('strong').textContent,
              row.querySelector('.kw-mini-ink').getAttribute('d')
            ])"""
        )

    groups = {}
    for group in ("new", "rising", "popular", "watch", "brands", "all"):
        modal.locator(f'[data-board="{group}"]').click()
        groups[group] = board("[data-words-list] a")
    assert [row[0] for row in groups["all"]] == list(words)
    kinds = json.loads(page.locator("[data-matrix-words]").get_attribute("data-kinds") or "{}")
    brands = {name for name in words if kinds.get(name) in {"机构", "品牌"}}
    assert {row[0] for row in groups["brands"]} == brands
    for group in ("new", "rising", "popular", "watch"):
        assert not brands.intersection(row[0] for row in groups[group])
    all_counts = modal.locator(".matrix-word-change b").all_text_contents()
    assert all_counts == [
        f"{entry['previous'] if data['basis']['previous']['total'] else '—'} → "
        f"{entry['current']} 条"
        for entry in words.values()
    ]
    page.keyboard.press("Escape")
    expect(modal).to_be_hidden()

    links = page.locator("[data-matrix-peers] a")
    expect(links.first).to_be_visible()
    first = links.first.locator("strong").inner_text()
    params = parse_qs(urlparse(links.first.get_attribute("href") or "").query)
    assert params["window"] == ["30d"]
    assert params["word"][0] == first
    technical = _technical_order(page, base, index, data)
    if technical:
        selected = next(row for row in data["trends"] if row["id"] == technical[0])
        center = selected["topic"]
        if first != center:
            assert params["word"] == [first, center]
    if page.locator("[data-matrix-peers] > span").first.inner_text() == "同现 / 本期":
        for link in links.all():
            name = link.locator("strong").inner_text()
            common, total = map(int, link.locator("small").inner_text().split(" / "))
            assert 0 < common <= total == words[name]["current"]
            assert common <= selected["counts"]["current"]
    links.first.click()
    expect(page.locator("[data-kw-body]")).to_be_visible()
    expect(page.locator(".kw-focus").first).to_contain_text(first)
    expect(page.locator("[data-kw-evidence-title]")).to_contain_text(
        f"{words[first]['current']} 条"
    )
    for group in ("new", "rising", "popular", "watch", "brands"):
        page.locator(f'[data-kw-group="{group}"]').click()
        assert board(".kw-row") == groups[group]


def test_graph_query_finds_unranked_words_without_creating_a_topic(
    page: Page, site_url: str, public_dir: Path
) -> None:
    base = public_dir / "data/stack-trends"
    index = json.loads((base / "index.json").read_text())
    data = json.loads((base / index["windows"]["30d"]["path"]).read_text())
    topics = [item["topic"].casefold() for item in data["trends"]]
    choices = [
        word for word in data["discovery"]
        if word["state"] == "watch"
        and not any(word["name"].casefold() in topic for topic in topics)
    ]
    if not topics or not choices:
        pytest.skip("need a candidate without a matching ranked topic")
    item = max(choices, key=lambda value: len(value["name"]))
    page.set_viewport_size({"width": 1440, "height": 900})
    page.goto(site_url + "/scenarios/", wait_until="networkidle")
    page.locator("#signal-query").fill(item["name"])
    expect(page.locator("#signal-message-title")).to_contain_text("匹配词")
    expect(page.locator("#signal-list button")).to_have_count(0)
    expect(page.locator("#trend-matrix")).to_be_hidden()
    link = page.locator("[data-matrix-peers] a").filter(
        has=page.get_by_text(item["name"], exact=True)
    )
    expect(link.locator("small")).to_have_text(f"{item['current']} 条")
    link.click()
    expect(page.locator(".kw-focus").first).to_contain_text(item["name"])
    expect(page.locator("[data-kw-evidence-title]")).to_contain_text(f"{item['current']} 条")
    assert parse_qs(urlparse(page.url).query)["word"] == [item["name"]]


def test_graph_failure_clears_old_evidence_and_recovers(
    page: Page, site_url: str
) -> None:
    page.goto(f"{site_url}/scenarios/", wait_until="networkidle")
    expect(page.locator("#graph-workbench")).to_have_attribute("data-signal-state", "ready")
    pattern = "**/data/stack-trends/windows/7d-*.json"
    page.route(pattern, lambda route: route.fulfill(status=200, body="{}"))
    page.locator('[data-graph-window="7d"]').click()
    expect(page.locator("#graph-workbench")).to_have_attribute("data-signal-state", "error")
    expect(page.locator("#signal-selection")).to_be_hidden()
    expect(page.locator("#signal-intro")).to_be_empty()
    expect(page.locator("[data-matrix-words]")).to_be_hidden()
    expect(page.locator("[data-matrix-peers] a")).to_have_count(0)
    assert page.locator(".trend-matrix-light").evaluate(
        "c => !c.getContext('2d').getImageData(0, 0, c.width, c.height).data.some(Boolean)"
    )
    assert page.locator("#signal-trend").get_attribute("href") is None
    expect(page.locator("#trend-matrix")).to_be_hidden()
    expect(page.locator("#signal-list button")).to_have_count(0)
    assert page.evaluate("graphSignals.model.points.length") == 0
    page.unroute(pattern)
    page.locator("#signal-retry").click()
    expect(page.locator("#graph-workbench")).to_have_attribute("data-signal-state", "ready")
    assert page.evaluate("graphSignals.model.windowData.window") == "7d"


@pytest.mark.parametrize(
    ("path", "asset", "panel"),
    [
        ("/scenarios/", "**/data/stack-trends/index.json*", ".signal-stage"),
        ("/scenarios/?window=24h", "**/data/stack-trends/index.json*", "#signal-message"),
        ("/scenarios/?mode=overview", "**/js/graph-archive.*.js", "#graph-loading"),
        ("/trends/", "**/data/stack-trends/index.json*", ".trend-status-line"),
    ],
)
def test_loading_light_respects_motion_and_finishes_with_data(
    page: Page, site_url: str, path: str, asset: str, panel: str
) -> None:
    page.set_viewport_size({"width": 320, "height": 740})
    pending: list[Route] = []
    page.route(asset, lambda route: pending.append(route))
    with page.expect_request(asset):
        page.goto(site_url + path, wait_until="commit")
    light = page.locator(panel + " .site-light-trail:visible")
    expect(light).to_be_visible()
    expect(light).to_have_attribute("aria-hidden", "true")
    assert light.evaluate("el => el.getAnimations({subtree: true}).length") == 0
    assert light.evaluate(
        """el => {
            const {left, right} = el.getBoundingClientRect();
            return left >= 0 && right <= innerWidth;
        }"""
    )
    page.emulate_media(reduced_motion="no-preference")
    expect(page.locator("html")).to_have_attribute("data-motion", "on")
    assert light.evaluate("el => el.getAnimations({subtree: true}).length") == 2
    page.locator("[data-motion-toggle]:visible").first.click()
    assert light.evaluate("el => el.getAnimations({subtree: true}).length") == 0
    assert pending
    for route in pending:
        route.continue_()
    page.unroute(asset)
    expect(light).to_be_hidden(timeout=15_000)


@pytest.mark.parametrize("mode", ["overview", "focus"])
def test_structure_shows_window_counts_before_slow_history(
    page: Page, public_dir: Path, site_url: str, mode: str
) -> None:
    base = public_dir / "data/stack-trends"
    index = json.loads((base / "index.json").read_text())
    data = json.loads((base / index["windows"]["7d"]["path"]).read_text())
    if not index.get("history") or not data.get("basis") or not data["trends"]:
        pytest.skip("snapshot lacks an active week with history")
    selected = data["trends"][0]
    query = {"window": "7d", "mode": mode}
    if mode == "focus":
        query["node"] = selected["graph_node_id"]
    pending: list[Route] = []
    pattern = "**/data/stack-trends/windows/keywords-*.json"
    page.route(pattern, lambda route: pending.append(route))
    with page.expect_request(pattern) if mode == "focus" else nullcontext():
        page.goto(site_url + "/scenarios/?" + urlencode(query), wait_until="domcontentloaded")
    root = page.locator("#graph-workbench")
    expect(root).to_have_attribute("data-signal-state", "ready")
    assert page.evaluate("graphSignals.model.windowData.window") == "7d"
    assert not page.evaluate("graphSignals.model.hits || graphSignals.model.traces")
    if mode == "overview":
        expect(page.locator(".graph-badge").first).to_be_visible()
        assert not pending
        assert not page.evaluate(
            """performance.getEntriesByType("resource").some(
                entry => entry.name.includes("/windows/30d-"))"""
        )
        with page.expect_request(pattern):
            page.locator('[data-graph-mode="trends"]').click()
        expect(root).to_have_attribute("data-signal-state", "loading")
        expect(page.locator("#signal-events a")).to_have_count(0)
        page.locator('[data-graph-mode="overview"]').click()
        expect(root).to_have_attribute("data-signal-state", "ready")
        expect(page.locator(".graph-badge").first).to_be_visible()
        page.locator('[data-graph-mode="trends"]').click()
        expect(root).to_have_attribute("data-signal-state", "loading")
    else:
        expect(page.locator("#detail-name")).to_have_text(selected["topic"], timeout=15_000)
        expect(page.locator("#detail-signal-title")).to_contain_text("7 天")
        expect(page.locator("#detail-signal-trace svg")).to_have_count(0)
    assert pending
    for route in pending:
        route.continue_()
    page.unroute(pattern)
    page.wait_for_function("() => graphSignals.model.traces?.size")
    expect(root).to_have_attribute("data-signal-state", "ready")
    if mode == "focus":
        expect(page.locator("#detail-signal-trace svg")).to_have_count(1)
    else:
        assert page.evaluate("graphSignals.model.hits.size") > 0


def test_graph_touch_motion_and_archive_labels(page: Page, site_url: str) -> None:
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(f"{site_url}/scenarios/", wait_until="networkidle")
    snapshot = page.locator("#graph-live-state").inner_text()
    assert snapshot in {"静态快照", "数据延迟", "数据过期"}
    toggle = page.locator("#signal-list-toggle")
    expect(page.locator("#signal-list svg")).to_have_count(0)
    toggle.click()
    expect(page.locator("#signal-browser")).to_be_visible()
    rows = page.locator("#signal-list button")
    if rows.count():
        expect(page.locator("#signal-list .kw-mini")).to_have_count(rows.count())
        selected = rows.last.locator("strong").text_content()
        rows.last.click()
        expect(page.locator("#signal-topic")).to_have_text(selected or "")
    else:
        toggle.click()
    expect(page.locator("#signal-browser")).to_be_hidden()
    page.locator('[data-graph-mode="overview"]').click()
    page.wait_for_selector(".graph-badges button")
    expect(page.locator("#graph-live-state")).to_have_text(snapshot)
    assert page.evaluate("graphEngine.reducedMotion === true")
    expect(page.locator(".graph-nebula")).to_have_count(1)
    expect(page.locator(".graph-nebula")).to_have_css("pointer-events", "none")
    counts = page.evaluate("graphEngine.getVisibleCounts()")
    expect(page.locator("#graph-capacity")).to_have_text(
        f"全期 {counts['nodes']} 项分类 · {counts['covered']} 项有文章 · {counts['edges']} 条关联"
    )
    assert 0 < counts["covered"] < counts["nodes"]
    assert page.locator('.graph-badge[data-graph-id="tech:ai_ml"]').count() == 0
    page.locator("#graph-layers-toggle").click()
    expect(page.locator(".layer-filters")).to_be_visible()
    page.locator("#graph-layers-toggle").click()
    expect(page.locator(".layer-filters")).to_be_hidden()
    for width, height in [
        (320, 568), (375, 667), (568, 320), (844, 390),
        (320, 844), (390, 844), (768, 844), (1280, 844), (1440, 844),
    ]:
        page.set_viewport_size({"width": width, "height": height})
        page.wait_for_function(
            """() => graphEngine._resizeFitTimer == null && !graphEngine._fieldFrame &&
              graphEngine._fieldWidth === Math.round(document.querySelector('#graph-container')
                 .getBoundingClientRect().width)"""
        )
        assert page.evaluate(
            """() => {
              const badges = [...document.querySelectorAll('.graph-badge')];
              const boxes = badges.map(b => b.getBoundingClientRect());
              const toolbar = document.querySelector('.graph-toolbar').getBoundingClientRect();
              const fields = graphEngine._communityFields;
              const allLayers = fields.length === 5 && fields.every(field =>
                badges.some(b => b.dataset.graphId === field.nodeId));
              boxes.push(toolbar);
              const ok = boxes.every((a, i) => boxes.slice(i + 1).every(b =>
                a.right <= b.left || b.right <= a.left || a.bottom <= b.top || b.bottom <= a.top));
              return ok && allLayers && document.documentElement.scrollWidth <= innerWidth;
            }"""
        ), (width, height)
    # Keep a reference to a real label before opening the detail sheet.
    # Landscape mode can hide every label while this sheet is on top.
    old = page.locator(".graph-badge").first.evaluate_handle(
        "badge => ({engine: graphEngine, badge, group: badge.parentNode})"
    )
    page.locator(".graph-badge").first.click()
    expect(page.locator("#graph-detail")).to_be_visible()
    page.set_viewport_size({"width": 667, "height": 375})
    expect(page.locator("#graph-detail-close")).to_be_in_viewport()
    page.locator('[data-graph-mode="trends"]').click()
    expect(page.locator(".graph-badges")).to_have_count(0)
    expect(page.locator("#graph-detail")).to_be_hidden()
    assert old.evaluate("""({engine, badge, group}) => !badge.parentNode && !group.childElementCount
        && engine.isDestroyed && !engine.worker && !engine._activeLayout
        && !engine.cy && !engine._projection""")
    old.dispose()



def test_trend_matrix_badge_is_a_pointer_and_click_target(
    page: Page, site_url: str
) -> None:
    response = page.goto(f"{site_url}/trends/?window=30d", wait_until="networkidle")
    assert response is not None and response.ok

    workbench = page.locator("#trend-workbench")
    expect(page.locator("#trend-status")).to_contain_text(_STATUS_READY_OR_EMPTY, timeout=15_000)
    _skip_when_no_trend_evidence(page)
    matrix = page.locator("#trend-matrix")
    box = matrix.bounding_box()
    assert box is not None

    width = box["width"]
    height = box["height"]
    center_y = round(height * 0.51, 3)
    cell_radius_y = max(72, min(height * 0.2, width * 0.18))
    badge_height = 42 if round(width) >= 900 else 38
    badge_position = {
        "x": width / 2,
        "y": max(
            8 + (badge_height / 2),
            center_y - cell_radius_y - 4 - (badge_height / 2),
        ),
    }

    matrix.hover(position=badge_position)
    expect(matrix).to_have_css("cursor", "pointer")
    matrix.click(position=badge_position)
    expect(workbench).to_have_attribute("data-detail", "open", timeout=15_000)
    expect(page.locator("#trend-detail .trend-link--graph")).to_be_visible(timeout=15_000)


def test_trend_matrix_canvas_keyboard_opens_the_first_visible_topic(
    page: Page, site_url: str
) -> None:
    response = page.goto(f"{site_url}/trends/?window=30d", wait_until="networkidle")
    assert response is not None and response.ok

    workbench = page.locator("#trend-workbench")
    expect(page.locator("#trend-status")).to_contain_text(_STATUS_READY_OR_EMPTY, timeout=15_000)
    _skip_when_no_trend_evidence(page)
    # The list preserves absolute heat rank. The default diagram starts at
    # the highest ranked technical topic, falling back to all if necessary.
    buttons = page.locator("#trend-list .trend-card__button")
    rows = buttons.evaluate_all("els => els.map(b => b.dataset.topicId)")
    kinds = json.loads(page.locator("[data-matrix-words]").get_attribute("data-kinds") or "{}")
    expected_topic_id = next(
        (key for key in rows if kinds.get(key.removeprefix("tag:")) not in {"机构", "品牌"}), rows[0]
    )
    first_topic = buttons.nth(rows.index(expected_topic_id))

    matrix = page.locator("#trend-matrix")
    expect(matrix).to_have_attribute("aria-keyshortcuts", "Enter Space")
    expect(matrix).to_have_attribute("tabindex", "0")
    matrix.focus()
    expect(matrix).to_be_focused()
    page.keyboard.press("Enter")
    expect(workbench).to_have_attribute("data-detail", "open", timeout=15_000)
    assert parse_qs(urlparse(page.url).query).get("topic") == [expected_topic_id]

    page.locator("#trend-detail [data-close-trend-detail]").click()
    expect(workbench).to_have_attribute("data-detail", "closed")
    expect(matrix).to_be_focused()
    page.keyboard.press("Space")
    expect(workbench).to_have_attribute("data-detail", "open", timeout=15_000)
    assert parse_qs(urlparse(page.url).query).get("topic") == [expected_topic_id]

    page.locator('[data-trend-view="list"]').click()
    page.locator("#trend-detail [data-close-trend-detail]").click()
    expect(workbench).to_have_attribute("data-detail", "closed")
    expect(first_topic).to_be_focused()


def test_trends_fails_closed_without_presenting_phantom_data_controls(
    page: Page, site_url: str
) -> None:
    page.route(
        "**/data/stack-trends/index.json",
        lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body='{"schema_version":"stack_trends_index_v2","stats":{"unexpected":1}}',
        ),
    )
    response = page.goto(f"{site_url}/trends/?window=30d", wait_until="networkidle")
    assert response is not None and response.ok

    expect(page.locator("#trend-status")).to_have_class(re.compile(r"\bis-error\b"))
    expect(page.locator("#trend-workbench")).to_have_attribute("data-load-state", "error")
    expect(page.locator("#trend-workbench")).to_have_attribute("aria-busy", "false")
    expect(page.locator('[data-trend-window="30d"]')).to_be_disabled()
    expect(page.locator('[data-trend-view="list"]')).to_be_disabled()
    expect(page.locator("#trend-query")).to_be_disabled()
    expect(page.locator("#trend-signal-trigger")).to_be_disabled()
    expect(page.locator("#trend-source-trigger")).to_be_disabled()
    expect(page.locator("#trend-scenario-trigger")).to_be_disabled()
    expect(page.locator("#trend-clear")).to_be_disabled()

    # Layout disclosure remains usable even when the external data contract is rejected.
    page.set_viewport_size({"width": 390, "height": 844})
    toggle = page.locator("#trend-mobile-filter-toggle")
    expect(toggle).to_be_enabled()
    toggle.click()
    expect(toggle).to_have_attribute("aria-expanded", "true")


def test_trends_window_shard_failure_keeps_window_recovery_actionable(
    page: Page, site_url: str, public_dir: Path
) -> None:
    trend_index = json.loads(
        (public_dir / "data" / "stack-trends" / "index.json").read_text(
            encoding="utf-8"
        )
    )
    expected_trend_count = trend_index["windows"]["7d"]["trend_count"]
    window_requests = 0

    def fail_first_window_shard(route: Route) -> None:
        nonlocal window_requests
        window_requests += 1
        if window_requests == 1:
            route.fulfill(
                status=200,
                content_type="application/json",
                body='{"schema_version":"invalid_window_fixture"}',
            )
            return
        route.continue_()

    page.route("**/data/stack-trends/windows/30d-*.json", fail_first_window_shard)
    response = page.goto(f"{site_url}/trends/?window=30d", wait_until="networkidle")
    assert response is not None and response.ok

    workbench = page.locator("#trend-workbench")
    expect(page.locator("#trend-status")).to_have_class(re.compile(r"\bis-error\b"))
    expect(workbench).to_have_attribute("data-load-state", "window-error")
    expect(workbench).to_have_attribute("aria-busy", "false")
    expect(page.locator('[data-trend-window="30d"]')).to_be_enabled()
    expect(page.locator('[data-trend-window="7d"]')).to_be_enabled()
    expect(page.locator('[data-trend-view="list"]')).to_be_disabled()
    expect(page.locator("#trend-query")).to_be_disabled()
    expect(page.locator("#trend-signal-trigger")).to_be_disabled()
    expect(page.locator("#trend-source-trigger")).to_be_disabled()
    expect(page.locator("#trend-scenario-trigger")).to_be_disabled()
    expect(page.locator("#trend-clear")).to_be_disabled()
    expect(page.locator("#trend-matrix")).to_have_attribute("aria-disabled", "true")
    expect(page.locator("#trend-matrix")).to_have_attribute("tabindex", "-1")

    page.locator('[data-trend-window="7d"]').click()
    expect(workbench).to_have_attribute("data-load-state", "ready", timeout=15_000)
    expect(workbench).to_have_attribute("aria-busy", "false")
    expect(page.locator("#trend-status")).not_to_have_class(re.compile(r"\bis-error\b"))
    expect(page.locator("#trend-result-count")).to_have_text(
        f"{expected_trend_count:,} 个主题"
    )
    expect(page.locator("#trend-stat-topics")).to_have_text(
        f"{expected_trend_count:,}"
    )
    if expected_trend_count:
        expect(page.locator("#trend-status")).to_contain_text(
            f"已发现 {expected_trend_count:,} 个可解释趋势"
        )
        expect(page.locator("#trend-list .trend-card__button")).to_have_count(
            expected_trend_count
        )
        expect(page.locator("#trend-empty")).to_be_hidden()
    else:
        expect(page.locator("#trend-status")).to_have_text("当前筛选没有趋势信号。")
        expect(page.locator("#trend-list .trend-card__button")).to_have_count(0)
        expect(page.locator("#trend-empty")).to_be_visible()
        expect(page.locator("#trend-matrix-panel")).to_be_hidden()
    expect(page.locator("#trend-stat-window")).to_have_text("7 天")
    expect(page.locator('[data-trend-window="30d"]')).to_be_enabled()
    expect(page.locator('[data-trend-view="list"]')).to_be_enabled()
    expect(page.locator("#trend-query")).to_be_enabled()
    expect(page.locator("#trend-signal-trigger")).to_be_enabled()
    source_has_facets = page.locator('#trend-source option:not([value=""])').count() > 0
    scenario_has_facets = page.locator('#trend-scenario option:not([value=""])').count() > 0
    if source_has_facets:
        expect(page.locator("#trend-source-trigger")).to_be_enabled()
    else:
        expect(page.locator("#trend-source-trigger")).to_be_disabled()
    if scenario_has_facets:
        expect(page.locator("#trend-scenario-trigger")).to_be_enabled()
    else:
        expect(page.locator("#trend-scenario-trigger")).to_be_disabled()
    expect(page.locator("#trend-clear")).to_be_enabled()
    expect(page.locator("#trend-matrix")).to_have_attribute("aria-disabled", "false")
    expect(page.locator("#trend-matrix")).to_have_attribute("tabindex", "0")
    assert window_requests == 1


def test_trend_matrix_cannot_activate_stale_nodes_while_a_window_is_loading(
    page: Page, site_url: str
) -> None:
    pending_routes: list[Route] = []
    page.route(
        "**/data/stack-trends/windows/7d-*.json",
        lambda route: pending_routes.append(route),
    )
    response = page.goto(f"{site_url}/trends/?window=30d", wait_until="networkidle")
    assert response is not None and response.ok
    expect(page.locator("#trend-status")).to_contain_text(_STATUS_READY_OR_EMPTY, timeout=15_000)
    _skip_when_no_trend_evidence(page)

    workbench = page.locator("#trend-workbench")
    matrix = page.locator("#trend-matrix")
    first_topic = page.locator("#trend-list .trend-card__button").first
    expected_topic_id = first_topic.get_attribute("data-topic-id")
    expected_topic_name = first_topic.locator(".trend-card__title").inner_text()
    assert expected_topic_id and expected_topic_name
    first_topic.click()
    expect(page.locator("#trend-detail .trend-link--graph")).to_be_visible(timeout=15_000)
    expect(page.locator("#trend-detail-title")).to_have_text(expected_topic_name)

    page.locator('[data-trend-window="7d"]').click()
    expect(workbench).to_have_attribute("data-load-state", "loading")
    expect(matrix).to_have_attribute("aria-disabled", "true")
    assert pending_routes
    expect(page.locator("#trend-detail-title")).to_have_text("正在切换观察窗口")
    expect(page.locator("#trend-detail .trend-link--graph")).to_have_count(0)
    expect(page.locator("#trend-stat-topics")).to_have_text("—")
    expect(page.locator("#trend-stat-sources")).to_have_text("—")
    expect(page.locator("#trend-stat-window")).to_have_text("7 天")
    expect(page.locator("#trend-result-count")).to_have_text("— 个主题")

    matrix.click(force=True)
    matrix.press("Enter")
    expect(workbench).to_have_attribute("data-detail", "open")
    assert parse_qs(urlparse(page.url).query).get("topic") == [expected_topic_id]

    pending_routes[0].abort()
    expect(workbench).to_have_attribute("data-load-state", "window-error")
    expect(page.locator("#trend-detail-title")).to_have_text("观察窗口暂不可用")
    expect(page.locator("#trend-detail")).not_to_contain_text(expected_topic_name)
    expect(page.locator("#trend-filter-summary")).to_contain_text("当前窗口数据不可用")


def test_article_outline_targets_the_same_headings_on_desktop_and_phone(
    page: Page, site_url: str, public_dir: Path
) -> None:
    article = next(
        path
        for path in (public_dir / "posts").glob("*/index.html")
        if "article-outline--mobile" in path.read_text(encoding="utf-8")
    )
    url = f"{site_url}/{article.parent.relative_to(public_dir).as_posix()}/"
    links = []
    for width in [1440, 390]:
        page.set_viewport_size({"width": width, "height": 850})
        page.goto(url, wait_until="domcontentloaded")
        if width == 390:
            menu = page.locator(".article-outline--mobile")
            expect(menu.locator("nav")).to_be_hidden()
            menu.locator("summary").click()
        nav = page.get_by_role("navigation", name="文章目录")
        expect(nav).to_be_visible()
        headings = nav.locator("a").evaluate_all(
            """anchors => anchors.map(a => {
              const id = decodeURIComponent(a.hash.slice(1));
              const target = document.getElementById(id);
              return [id, target?.matches("[data-pagefind-body] :is(h2,h3), .article-story :is(h2,h3), [data-reading-tree]")];
            })"""
        )
        assert headings and all(valid for _, valid in headings)
        links.append(headings)
        nav.locator("a").last.click()
        expect(page.locator("main :target")).to_be_in_viewport()
        assert unquote(urlparse(page.url).fragment) == headings[-1][0]
    assert links[0] == links[1]


def test_pagefind_index_contains_article_body_and_facets(public_dir: Path) -> None:
    article = next(
        path
        for path in public_dir.rglob("index.html")
        if path.parent.name != "search" and "data-pagefind-body" in path.read_text(encoding="utf-8")
    )
    soup = BeautifulSoup(article.read_text(encoding="utf-8"), "html.parser")

    assert soup.select_one("[data-pagefind-body]") is not None
    assert soup.select_one('[data-pagefind-meta="title[content]"]') is not None
    assert soup.select_one('[data-pagefind-filter="source[content]"]') is not None
    assert soup.select_one('[data-pagefind-filter="date[content]"]') is not None
    assert any((public_dir / "pagefind").rglob("*.pf_index"))
    assert not any((public_dir / "pagefind").rglob("*.pf_fragment"))
    catalog = json.loads((public_dir / "pagefind/catalog.json").read_text(encoding="utf-8"))
    manifest = json.loads(
        (public_dir / "pagefind/catalog.manifest.json").read_text(encoding="utf-8")
    )
    assert catalog["schema_version"] == "pagefind_result_catalog_v1"
    assert catalog["record_count"] == len(catalog["records"])
    assert manifest["catalog_gzip_bytes"] <= 1024 * 1024


def test_rss_items_match_original_titles_in_pages_and_search(public_dir: Path) -> None:
    """An editorial headline can differ. The source title must still match everywhere."""
    channel = ET.parse(public_dir / "index.xml").find("channel")
    assert channel is not None and channel.findall("item")
    home = urlparse(channel.findtext("link") or "")
    assert home.scheme in {"http", "https"} and home.netloc
    catalog = json.loads((public_dir / "pagefind/catalog.json").read_text(encoding="utf-8"))
    titles = {
        unquote(urlparse(row["url"]).path): row["title"] for row in catalog["records"].values()
    }
    assert len(titles) == catalog["record_count"]
    seen: set[str] = set()
    for item in channel.findall("item"):
        link = item.findtext("link") or ""
        assert item.findtext("guid") == link
        url = urlparse(link)
        assert (url.scheme, url.netloc) == (home.scheme, home.netloc)
        assert not (url.query or url.params or url.fragment)
        path = unquote(url.path, errors="strict")
        assert re.fullmatch(r"/posts/[^/]+/", path) and path not in seen
        seen.add(path)
        page = public_dir / path.strip("/") / "index.html"
        assert page.resolve().is_relative_to((public_dir / "posts").resolve())
        soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
        original = soup.select_one("main [data-original-title]") or soup.select_one("main h1")
        title = " ".join((item.findtext("title") or "").split())
        assert title and original and " ".join(original.get_text().split()) == title, path
        if soup.select_one('meta[name="robots"][content*="noindex"]'):
            assert path not in titles
            continue
        meta = soup.select_one('[data-pagefind-meta="title[content]"]')
        assert meta and " ".join(meta["content"].split()) == title, path
        # Pagefind normalizes text and limits result titles to 300 characters.
        normalized = unicodedata.normalize("NFKC", title)
        visible = "".join(c for c in normalized if not unicodedata.category(c).startswith("C"))
        assert titles[path] == " ".join(visible.split())[:300].rstrip(), path


def test_keyword_chart_evidence_and_comparison_links(
    page: Page, site_url: str, public_dir: Path
) -> None:
    page.goto(site_url + "/", wait_until="networkidle")
    base = public_dir / "data/stack-trends"
    index = json.loads((base / "index.json").read_text())
    data = json.loads((base / index["windows"]["30d"]["path"]).read_text())
    if not data["discovery"]:
        expect(page.locator("[data-kw-status]")).not_to_contain_text("无法读取")
        expect(page.locator("[data-kw-highlights] button")).to_have_count(0)
        return
    expect(page.locator("[data-kw-body]")).to_be_visible()
    expect(page.locator(".site-header__motion")).to_have_attribute("aria-label", "开启动效（全站）")
    page.locator(".site-header__motion").click()
    expect(page.locator(".site-header__motion")).to_have_attribute("aria-label", "暂停动效（全站）")
    page.locator(".site-header__motion").click()
    assert _basic_wcag_violations(page) == []

    page.locator(".kw-focus").first.click()
    evidence = page.locator("[data-kw-evidence]")
    expect(evidence).to_have_attribute("open", "")
    expect(evidence.locator(".kw-article").first).to_be_visible()
    expect(evidence.locator("[data-kw-context]")).to_contain_text("首次命中")
    expect(page.locator("[data-kw-intro]")).not_to_be_empty()
    url = urlparse(evidence.locator(".kw-article").first.get_attribute("href") or "")
    assert not url.netloc and url.path.startswith("/posts/")
    assert parse_qs(url.query)["return_to"][0].startswith("/?window=30d")
    chart = page.locator("[data-kw-plot]")
    chart.focus()
    chart.press("Home")
    expect(chart).to_have_attribute("aria-valuenow", "0")
    chart.press("ArrowRight")
    expect(chart).to_have_attribute("aria-valuenow", "1")
    expect(page.locator("[data-kw-tip]")).to_be_visible()
    chart.press("Enter")
    page.locator("[data-kw-reset-day]").click()
    expect(page.locator("[data-kw-evidence-title]")).to_contain_text("本期")
    page.locator('[data-kw-metric="count"]').click()
    expect(page.locator("[data-kw-legend]")).to_contain_text("去重事件数")
    page.locator('[data-kw-group="popular"]').click()
    expect(page.locator(".kw-row").first).to_be_visible()
    chosen = page.locator(".kw-focus span").all_text_contents()
    page.locator("[data-kw-deep]").click()
    page.wait_for_url("**/trends/?*")
    expect(page.locator(".kw-focus span")).to_have_text(chosen)
    assert parse_qs(urlparse(page.url).query)["word"] == chosen


def test_early_leads_are_not_reported_as_confirmed_new_trends(
    page: Page, site_url: str, public_dir: Path
) -> None:
    base = public_dir / "data/stack-trends"
    index = json.loads((base / "index.json").read_text())
    data = json.loads((base / index["windows"]["30d"]["path"]).read_text())
    if not data["discovery"]:
        return
    page.goto(f"{site_url}/trends/", wait_until="networkidle")
    page.locator('[data-kw-group="new"]').click()
    kinds = json.loads(page.locator("[data-matrix-words]").get_attribute("data-kinds") or "{}")
    expected = [
        i for i in data["discovery"]
        if i["state"] in ("emerging", "returning") and kinds.get(i["name"]) not in {"机构", "品牌"}
    ]
    actual = page.locator(".kw-row:not([data-state=watch]) .kw-name strong")
    expect(actual).to_have_text([item["name"] for item in expected])
    leads = page.locator(".kw-row[data-state=watch]")
    for i in range(leads.count()):
        item = leads.nth(i)
        expect(item.locator(".kw-change")).to_have_text("待观察")
        label = item.locator(".kw-name strong").inner_text()
        record = next(row for row in data["discovery"] if row["name"] == label)
        assert kinds.get(label) not in {"机构", "品牌"}
        assert record["state"] == "watch" and record["current"] < 3
        assert record["previous"] == 0


def test_custom_words_restore_and_respond_to_browser_navigation(page: Page, site_url: str) -> None:
    page.goto(site_url + "/trends/?window=30d&word=RAG&word=MCP", wait_until="networkidle")
    terms = page.locator(".kw-focus span")
    expect(terms).to_have_text(["RAG", "MCP"])
    form = page.locator("[data-kw-input]")
    for custom in ["C++", "Unknown-term-example", "fifth"]:
        form.fill(custom)
        form.press("Enter")
    expect(terms).to_have_text(["RAG", "MCP", "C++", "Unknown-term-example"])
    expect(page.locator("[data-kw-note]")).to_contain_text("最多")
    page.locator('button[aria-label="移除 MCP"]').click()
    expect(terms).to_have_count(3)
    page.go_back()
    expect(terms).to_have_count(4)
    page.locator("[data-kw-restore]").click()
    assert "word" not in parse_qs(urlparse(page.url).query)
    page.locator('[data-trend-window="24h"]').click()
    expect(page.locator("[data-kw-plot]")).to_have_attribute("aria-valuemax", "47")
    expect(page.locator("[data-kw-coverage]")).to_contain_text("小时")


def _canvas_moves(page: Page, selector: str) -> bool:
    """Compare actual pixels across rendered frames without copying them into Python."""
    return page.locator(selector).evaluate(
        """async canvas => {
            const before = canvas.toDataURL();
            for (let i = 0; i < 9; i++) {
                await new Promise(resolve => requestAnimationFrame(resolve));
            }
            return before !== canvas.toDataURL();
        }"""
    )


def test_motion_is_opt_in_for_reduced_motion_and_survives_navigation(
    page: Page, site_url: str
) -> None:
    page.goto(site_url + "/", wait_until="networkidle")
    expect(page.locator("html")).to_have_attribute("data-motion", "off")
    assert not _canvas_moves(page, "[data-particles]")
    page.locator(".site-header__motion").click()
    assert _canvas_moves(page, "[data-particles]")
    page.goto(site_url + "/search/", wait_until="networkidle")
    expect(page.locator(".site-header__motion")).to_have_accessible_name("暂停动效（全站）")
    assert _canvas_moves(page, "[data-particles]")
    page.locator(".site-header__motion").click()
    page.goto(site_url + "/tags/", wait_until="networkidle")
    expect(page.locator(".site-header__motion")).to_have_accessible_name("开启动效（全站）")
    assert not _canvas_moves(page, "[data-particles]")


def test_solar_banner_respects_mobile_snapshot_and_motion(page: Page, site_url: str) -> None:
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_viewport_size({"width": 390, "height": 840})
    page.goto(site_url + "/trends/", wait_until="networkidle")
    canvas = page.locator(".trend-hero [data-particles]")
    expect(canvas).to_have_attribute("aria-hidden", "true")
    status = page.locator(".trend-hero__status")
    stamp = status.inner_text()
    toggle = page.locator(".site-header__motion")
    expect(page.locator(".trend-hero [data-motion-toggle]")).to_have_count(0)
    assert status.evaluate("el => el.getBoundingClientRect().right <= innerWidth")
    assert canvas.evaluate(
        """el => {
            const c = el.getContext('2d');
            const { data } = c.getImageData(0, 0, el.width, el.height);
            return data.some((n, i) => i % 4 === 3 && n > 200);
        }"""
    )
    assert not _canvas_moves(page, "[data-particles]")
    toggle.click()
    assert _canvas_moves(page, "[data-particles]")
    toggle.click()
    assert not _canvas_moves(page, "[data-particles]")
    assert status.inner_text() == stamp
    assert not errors


def test_graph_particle_motion_preserves_picking_and_obeys_pause(page: Page, site_url: str) -> None:
    page.set_viewport_size({"width": 1440, "height": 900})
    page.goto(site_url + "/scenarios/", wait_until="networkidle")
    if not page.locator("#signal-list button").count():
        pytest.skip("no visible topics in this window")
    overlay = ".trend-matrix-light"
    expect(page.locator(overlay)).to_have_css("pointer-events", "none")
    assert not _canvas_moves(page, overlay)
    assert page.locator(overlay).evaluate(
        """canvas => {
          const { width: w, height: h } = canvas;
          const frame = canvas.getContext("2d").getImageData(0, 0, w, h).data;
          let stars = 0;
          for (let i = 3; i < frame.length; i += 4) {
            if (frame[i] > 90) stars++;
          }
          return stars > 200;
        }"""
    )
    page.locator(".site-header__motion").click()
    assert _canvas_moves(page, overlay)
    assert not _canvas_moves(page, "#trend-matrix")
    point = page.evaluate("graphSignals.model.points.at(-1)")
    canvas = page.locator("#trend-matrix")
    position = {"x": point["x"], "y": point["y"]}
    canvas.hover(position=position)
    expect(page.locator("#trend-matrix-tooltip")).to_contain_text(point["topic"])
    assert _canvas_moves(page, overlay)
    canvas.click(position=position)
    expect(page.locator("#signal-topic")).to_have_text(point["topic"])
    page.locator(".site-header__motion").click()
    assert not _canvas_moves(page, overlay)


def test_high_dpi_particles_have_a_separate_pixel_budget(browser: Browser, site_url: str) -> None:
    context = browser.new_context(
        viewport={"width": 1920, "height": 1080}, device_scale_factor=2, reduced_motion="reduce"
    )
    try:
        page = context.new_page()
        page.goto(site_url + "/scenarios/", wait_until="networkidle")
        if not page.locator("#signal-list button").count():
            pytest.skip("no visible topics in this window")
        layer = page.locator(".trend-matrix-light")
        expect(layer).to_be_visible()
        # The rounded dimensions may each add half a device pixel.
        assert layer.evaluate("c => c.width * c.height") <= 578_000
        assert page.locator("#trend-matrix").evaluate("c => c.width > c.clientWidth")
        # The overlay follows integer clientHeight, while the flex layout
        # can allocate fractional CSS pixels to the data canvas.
        assert layer.bounding_box() == pytest.approx(page.locator("#trend-matrix").bounding_box(), abs=0.5)
    finally:
        context.close()


def test_matrix_motion_does_not_move_the_data_and_keyboard_links_to_rows(
    page: Page, site_url: str
) -> None:
    page.emulate_media(reduced_motion="no-preference")
    page.goto(site_url + "/trends/", wait_until="networkidle")
    _skip_when_no_trend_evidence(page)
    matrix = page.locator("#trend-matrix")
    matrix.scroll_into_view_if_needed()
    expect(page.locator("html")).to_have_attribute("data-motion", "on")
    assert _canvas_moves(page, ".trend-matrix-light")
    assert not _canvas_moves(page, "#trend-matrix")
    expect(page.locator(".trend-stage__actions [data-motion-toggle]")).to_have_count(0)
    page.locator(".site-header__motion").click()
    assert not _canvas_moves(page, ".trend-matrix-light")
    expect(page.locator(".site-header__motion")).to_have_accessible_name("开启动效（全站）")
    matrix.focus()
    page.keyboard.press("ArrowRight")
    linked = page.locator(".trend-card__button.is-linked")
    expect(linked).to_have_count(1)
    expect(page.locator("#trend-matrix-tooltip")).to_be_visible()
    topic_id = linked.get_attribute("data-topic-id")
    assert topic_id
    page.keyboard.press("Enter")
    expect(page.locator(".trend-detail__trace svg")).to_be_visible()
    expect(page.locator(".trend-detail__trace figcaption")).to_contain_text("峰值")
    assert parse_qs(urlparse(page.url).query).get("topic") == [topic_id]


def test_chart_uses_separate_gradients_and_responds_to_legend_hover(
    page: Page, site_url: str
) -> None:
    page.goto(site_url + "/trends/?window=7d&word=MCP&word=Claude&word=RAG&word=OpenAI")
    chart = page.locator("[data-kw-plot]")
    expect(chart.locator(".kw-ink")).to_have_count(4)
    expect(chart.locator(".kw-flow")).to_have_count(4)
    expect(chart.locator("feGaussianBlur")).to_have_count(1)
    gradients = chart.locator(".kw-ink").evaluate_all(
        "items => items.map(i=>i.getAttribute('stroke'))"
    )
    assert len(set(gradients)) == 4
    assert all(gradient.startswith("url(#") for gradient in gradients)
    page.locator(".kw-focus").first.hover()
    expect(chart.locator('.kw-lines [data-curve="0"].is-lit')).to_have_count(1)
    expect(chart.locator(".kw-lines .is-muted")).to_have_count(3)
    page.mouse.move(1, 1)
    expect(chart.locator(".kw-lines .is-muted")).to_have_count(0)
    page.locator('[data-trend-window="30d"]').click()
    expect(chart).to_have_attribute("aria-valuemax", "59")
    ids = page.locator("svg defs [id]").evaluate_all("nodes => nodes.map(n=>n.id)")
    assert ids and len(ids) == len(set(ids))
    _skip_when_no_trend_evidence(page)
    expect(page.locator(".trend-card__trace svg")).to_have_count(
        page.locator(".trend-card__button").count()
    )


def test_keyword_trails_preserve_shared_values_and_obey_motion(
    page: Page, site_url: str, public_dir: Path
) -> None:
    base = public_dir / "data/stack-trends"
    index = json.loads((base / "index.json").read_text())
    data = json.loads((base / index["windows"]["30d"]["path"]).read_text())
    words = ["zz-no-hit-76142", "zz-no-hit-87153"]
    query = urlencode({"window": "30d", "word": words}, doseq=True)
    page.goto(f"{site_url}/trends/?{query}")
    plot = page.locator("[data-kw-plot]")
    expect(plot.locator(".kw-ink")).to_have_count(2)
    expect(plot.locator("canvas")).to_have_count(0)
    if not data["discovery"]:
        return

    # Use a real term from this release. The other two terms tie at zero.
    term = data["discovery"][0]["name"]
    page.goto(f"{site_url}/trends/?{query}&{urlencode({'word': term})}")
    canvas = plot.locator(".kw-sparks")
    expect(canvas).to_have_count(1)
    expect(canvas).to_have_attribute("aria-hidden", "true")
    expect(page.locator("html")).to_have_attribute("data-motion", "off")
    assert not _canvas_moves(page, ".kw-sparks")
    paths = plot.locator(".kw-ink").evaluate_all(
        "lines => lines.map(l => document.querySelector(l.getAttribute('href')).getAttribute('d'))"
    )
    toggle = page.locator("[data-motion-toggle]:visible").first
    toggle.click()
    plot.scroll_into_view_if_needed()
    expect(canvas).to_be_in_viewport()
    assert _canvas_moves(page, ".kw-sparks")
    assert canvas.evaluate("el => getComputedStyle(el).pointerEvents") == "none"
    peak = plot.locator(".kw-markers .kw-ring").first.bounding_box()
    assert peak
    page.mouse.move(peak["x"] + peak["width"] / 2, peak["y"] + peak["height"] / 2)
    expect(page.locator(".kw-tip-line")).to_have_count(3)
    expect(plot.locator(".kw-cursor .kw-ring")).to_have_count(2)
    expect(plot.locator(".kw-cursor [stroke-dasharray][data-curve]")).to_have_count(2)
    assert paths == plot.locator(".kw-ink").evaluate_all(
        "lines => lines.map(l => document.querySelector(l.getAttribute('href')).getAttribute('d'))"
    )
    page.locator('[data-kw-metric="count"]').click()
    page.set_viewport_size({"width": 390, "height": 844})
    plot.scroll_into_view_if_needed()
    page.wait_for_function(
        """() => {
          const c = document.querySelector('.kw-sparks');
          return c && c.width === Math.round(c.parentElement.clientWidth * devicePixelRatio);
        }"""
    )
    expect(canvas).to_have_count(1)
    assert _canvas_moves(page, ".kw-sparks")
    toggle.click()
    plot.scroll_into_view_if_needed()
    expect(page.locator("html")).to_have_attribute("data-motion", "off")
    assert not _canvas_moves(page, ".kw-sparks")


def test_phone_can_opt_into_the_matrix_and_inspect_topic_bars(page: Page, site_url: str) -> None:
    page.set_viewport_size({"width": 320, "height": 840})
    page.goto(site_url + "/trends/", wait_until="networkidle")
    _skip_when_no_trend_evidence(page)
    expect(page.locator('[data-trend-view="list"]')).to_have_attribute("aria-pressed", "true")
    page.locator("[data-show-matrix]").click()
    expect(page.locator("#trend-matrix")).to_be_visible()
    page.reload(wait_until="networkidle")
    expect(page.locator("#trend-matrix")).to_be_visible()
    assert page.locator(".trend-matrix-legend").evaluate(
        """legend => legend.getBoundingClientRect().top >=
            document.querySelector('#trend-matrix').getBoundingClientRect().bottom"""
    )
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.goto(site_url + "/trends/rag/", wait_until="networkidle")
    bars = page.locator(".topic-bars")
    expect(bars).to_have_attribute("aria-valuenow", "59")
    bars.press("Home")
    expect(bars).to_have_attribute("aria-valuenow", "0")
    bars.press("PageUp")
    expect(bars).to_have_attribute("aria-valuenow", "7")
    expect(page.locator(".topic-readout")).to_have_text(bars.get_attribute("aria-valuetext") or "")


def test_archive_disclosure_preserves_title_space(page: Page, site_url: str) -> None:
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(site_url + "/posts/", wait_until="networkidle")
    filters = page.locator("#archive-filters")
    expect(filters).to_be_hidden()
    page.locator(".archive-disclosure").click()
    expect(filters).to_be_visible()
    page.set_viewport_size({"width": 1100, "height": 860})
    expect(page.locator(".archive-disclosure")).to_be_hidden()
    expect(filters).to_be_visible()
    assert page.locator(".site-ledger-row__title").first.evaluate("e => e.clientWidth > 188")


def test_mobile_search_keeps_the_active_topic_in_view(page: Page, site_url: str) -> None:
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(site_url + "/search/?tag=RAG", wait_until="networkidle")
    toggle = page.locator("#search-filter-toggle")
    assert page.locator(".search-field--query").evaluate(
        "el => Math.abs(el.getBoundingClientRect().left * 2 + el.offsetWidth - innerWidth) < 1"
    )
    summary = page.locator("#search-active-filters")
    expect(summary).to_be_visible()
    expect(summary).to_have_text("标签 RAG")
    expect(toggle).to_have_accessible_name("更多筛选")
    expect(toggle).to_have_attribute("aria-expanded", "false")
    expect(page.locator("#search-additional")).to_be_hidden()
    expect(page.locator("#search-results li").first).to_be_in_viewport()
    expect(page.locator("#search-results")).not_to_contain_text("基本信息 来源:")
    toggle.click()
    expect(page.locator("#search-tag")).to_have_value("RAG")
    page.locator("#search-submit").click()
    expect(summary).to_be_visible()
    expect(summary).to_have_text("标签 RAG")
    expect(page.locator("#search-additional")).to_be_hidden()
    page.locator('#search-form [type="reset"]').click()
    expect(toggle).to_have_accessible_name("更多筛选")
    expect(summary).to_be_hidden()
    expect(page.locator("#search-results li")).to_have_count(0)
    assert "tag" not in parse_qs(urlparse(page.url).query)
    page.set_viewport_size({"width": 1250, "height": 844})
    expect(toggle).to_be_visible()
    expect(page.locator("#search-additional")).to_be_hidden()
    toggle.click()
    expect(page.locator("#search-additional")).to_be_visible()
    expect(toggle).to_have_accessible_name("收起筛选")
    page.locator("#search-tag").fill("RAG")
    page.locator("#search-tag").press("Escape")
    page.locator("#search-tag").press("Enter")
    expect(toggle).to_be_focused()
    expect(summary).to_have_text("标签 RAG")
    expect(page.locator("#search-results li").first).to_be_visible()


def test_keyword_failure_preserves_matrix_and_can_recover(page: Page, site_url: str) -> None:
    pattern = "**/data/stack-trends/windows/keywords-*.json"
    page.route(pattern, lambda route: route.abort())
    page.goto(site_url + "/trends/", wait_until="networkidle")
    expect(page.locator("[data-kw-status]")).to_contain_text("无法读取")
    expect(page.locator("[data-kw-body]")).to_be_hidden()
    expect(page.locator("#trend-workbench")).to_have_attribute("data-load-state", "ready")
    page.unroute(pattern)
    page.locator('[data-trend-window="7d"]').click()
    expect(page.locator("[data-kw-plot]")).to_have_attribute("aria-valuemax", "13")
    expect(page.locator("[data-kw-status]")).to_be_hidden()


def test_catalog_filter_and_pagefind_count_agree(page: Page, site_url: str) -> None:
    page.goto(site_url + "/tags/", wait_until="networkidle")
    page.locator("#topic-query").fill("检索增强生成")
    expect(page.locator('[data-topic-name="RAG"]')).to_be_visible()
    expect(page.locator('[data-topic-name="MCP"]')).to_be_hidden()
    page.locator("#topic-query").fill("RAG")
    expect(page.locator('[data-topic-name*="Storage"]')).to_be_hidden()
    visible = page.locator("[data-topic-name]:visible").count()
    expect(page.locator("[data-topic-count]")).to_have_text(f"{visible} 个主题")
    page.locator('[data-topic-group="智能体与检索"]').click()
    page.locator("#topic-query").fill("RAG")
    expect(page.locator('[data-topic-name="RAG"]')).to_be_visible()
    assert parse_qs(urlparse(page.url).query)["group"] == ["智能体与检索"]
    page.reload()
    expect(page.locator("#topic-query")).to_have_value("RAG")
    tile = page.locator('[data-topic-name="RAG"]')
    count = int(tile.locator("small").inner_text().split()[0])
    assert parse_qs(urlparse(tile.locator("a").last.get_attribute("href") or "").query) == {
        "word": ["RAG"]
    }
    expect(tile.locator("a").first).to_have_attribute("href", "/trends/rag/")
    expect(tile.locator("p")).to_contain_text("检索增强生成")
    tile.locator('a[href*="/search/"]').click()
    expect(page.locator("#search-tag")).to_have_value("RAG")
    expect(page.locator("#search-status")).to_contain_text(f"找到 {count} 条", timeout=15_000)


def test_keyword_pages_fit_small_screens_and_pass_wcag(page: Page, site_url: str) -> None:
    for route in ["/", "/trends/", "/scenarios/", "/tags/", "/trends/rag/", "/trends/aws-iam/"]:
        page.goto(site_url + route, wait_until="networkidle")
        for width in [320, 390, 768, 1024, 1440]:
            page.set_viewport_size({"width": width, "height": 900})
            fits = page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert fits, (route, width)
        assert _basic_wcag_violations(page) == []
        assert page.evaluate(
            """async () => (await axe.run(document, {
                runOnly: {type: "tag", values: [
                    "wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"
                ]},
            })).violations.map(item => [item.id, item.nodes[0].target])"""
        ) == []


def test_keyword_definitions_follow_selection_and_keep_evidence(page: Page, site_url: str) -> None:
    page.goto(f"{site_url}/trends/?word=RAG&word=MCP", wait_until="networkidle")
    intro = page.locator("[data-kw-intro]")
    expect(intro).to_contain_text("检索增强生成")
    expect(intro.locator("a")).to_have_attribute("href", "/trends/rag/")
    page.locator(".kw-focus").nth(1).click()
    expect(intro).to_contain_text("模型上下文协议")
    expect(intro.locator("a")).to_have_attribute("href", "/trends/mcp/")
    expect(page.locator("[data-kw-evidence-title]")).to_contain_text("MCP")
    page.locator("[data-kw-only]").click()
    expect(page.locator(".kw-focus span")).to_have_text(["MCP"])
    expect(intro).to_contain_text("模型上下文协议")
    page.locator("[data-kw-input]").fill("this-custom-term-has-no-articles-9851")
    page.locator("[data-kw-input]").press("Enter")
    expect(intro).to_contain_text("按标题匹配")
    expect(intro.locator("a")).to_have_count(0)


def test_topics_and_trends_can_be_read_without_javascript(browser: Browser, site_url: str) -> None:
    page = browser.new_page(java_script_enabled=False)
    try:
        page.goto(f"{site_url}/tags/")
        tile = page.locator('[data-topic-name="RAG"]')
        expect(tile.locator("p")).to_contain_text("检索增强生成")
        tile.locator("a").first.click()
        expect(page.locator("h1")).to_have_text("RAG")
        expect(page.locator(".topic-definition")).to_contain_text("检索增强生成")
        expect(page.locator(".topic-articles h3 a").first).to_be_visible()
        expect(page.locator(".topic-bars > span")).to_have_count(60)
        page.locator(".topic-articles h3 a").first.click()
        glossary = page.locator(".article-glossary")
        expect(glossary.locator("summary")).to_contain_text("术语速览")
        if glossary.get_attribute("open") is None:
            glossary.locator("summary").click()
        term = glossary.locator("dt a").first
        definition = glossary.locator("dd").first.inner_text()
        linked = json.loads(page.locator('script[type="application/ld+json"]').first.text_content())
        subject = linked["about"][0]
        assert subject["@type"] == "DefinedTerm"
        assert subject["description"] == definition
        assert urlparse(subject["url"]).path == term.get_attribute("href")
        term.click()
        expect(page.locator("h1")).to_have_text(subject["name"])
        expect(page.locator(".topic-definition")).to_have_text(definition)
        page.goto(f"{site_url}/trends/")
        expect(page.locator(".trend-layout")).to_be_hidden()
        expect(page.locator(".kw-periods")).to_be_hidden()
        brief = page.locator("[data-kw-snapshot]")
        if brief.count():
            expect(page.locator("#trend-refresh-as-of")).to_contain_text("最近采集")
            expect(page.locator("#trend-data-as-of")).to_contain_text("数据截止")
            brief.locator("summary").click()
            link = brief.locator("li a").first
            word = link.locator("b").inner_text()
            target = urlparse(link.get_attribute("href") or "")
            if target.query:
                assert parse_qs(target.query)["word"] == [word]
            else:
                link.click()
                expect(page.locator("h1")).to_have_text(word)
    finally:
        page.close()


def test_published_sitemap_and_page_metadata_are_consistent(public_dir: Path) -> None:
    sitemap = ET.parse(public_dir / "sitemap.xml")
    urls = [str(e.text) for e in sitemap.findall(".//{*}loc")]
    assert len(urls) == len(set(urls))
    site = urlparse(urls[0])
    base = f"{site.scheme}://{site.netloc}/"
    assert f"Sitemap: {base}sitemap.xml" in (public_dir / "robots.txt").read_text()
    assert base + "search/" not in urls
    assert base + "trends/rag/" in urls
    # Both the board and the topic histories roll even when the latest event stays put.
    collected = json.loads((public_dir / "data/lineage/index.json").read_text())["generated_at"]
    cutoff = datetime.fromisoformat(collected)
    trend_dates = {
        str(entry.findtext("{*}loc")): datetime.fromisoformat(str(entry.findtext("{*}lastmod")))
        for entry in sitemap.findall("{*}url")
        if str(entry.findtext("{*}loc")).startswith(base + "trends/")
    }
    assert trend_dates[base + "trends/"] == cutoff
    assert all(stamp >= cutoff for stamp in trend_dates.values())
    share_card = (public_dir / "img/ai-stack-share.png").read_bytes()
    assert share_card.startswith(b"\x89PNG\r\n\x1a\n")
    assert int.from_bytes(share_card[16:20], "big") == 1200
    assert int.from_bytes(share_card[20:24], "big") == 630
    types: set[str] = set()
    for url in urls:
        parsed = urlparse(url)
        assert parsed.netloc == site.netloc and not parsed.query and not parsed.fragment
        path = public_dir / unquote(parsed.path).lstrip("/") / "index.html"
        assert path.is_file(), url
        head = path.read_text(encoding="utf-8").split("</head>", 1)[0]
        soup = BeautifulSoup(head, "html.parser")
        assert soup.find("link", rel="canonical")["href"] == url, url
        assert not soup.select_one('meta[name="robots"][content*="noindex"]'), url
        title = soup.title.get_text(strip=True)
        description = soup.find("meta", attrs={"name": "description"})["content"]
        assert title and description, url
        properties = (("og:title", title), ("og:description", description), ("og:url", url))
        for key, expected in properties:
            assert soup.find("meta", property=key)["content"] == expected, url
        image = soup.find("meta", property="og:image")["content"]
        assert soup.find("meta", attrs={"name": "twitter:image"})["content"] == image, url
        if image == base + "img/ai-stack-share.png":
            assert soup.find("meta", property="og:image:width")["content"] == "1200", url
            assert soup.find("meta", property="og:image:height")["content"] == "630", url
        elif url == base:
            pytest.fail(f"Missing default share image for {url}")
        for script in soup.select('script[type="application/ld+json"]'):
            data = json.loads(script.string)
            assert isinstance(data, dict) and data["@context"] == "https://schema.org", url
            types.add(data["@type"])
            if "description" in data:
                assert data["description"] == description, url
            if "url" in data:
                assert data["url"] == url, url
    assert {"WebSite", "BlogPosting", "BreadcrumbList", "CollectionPage"} <= types
    for name in ("404.html", "search/index.html"):
        page = BeautifulSoup((public_dir / name).read_text(), "html.parser")
        assert page.select_one('meta[name="robots"][content*="noindex"]')


def test_subject_pages_match_keyword_windows_and_search_counts(public_dir: Path) -> None:
    trends = public_dir / "data" / "stack-trends"
    index = json.loads((trends / "index.json").read_text())
    window = json.loads((trends / index["windows"]["30d"]["path"]).read_text())
    known = {row["name"]: row for row in window["discovery"]}
    # Include terms outside the short leaderboard. In particular, a dormant
    # topic must not gain matches from a different product with a similar name.
    end = datetime.fromisoformat(window["basis"]["as_of"])
    counts: dict[str, Counter[str]] = {"current": Counter(), "previous": Counter()}
    for part in index["history"]:
        for event in json.loads((trends / part["path"]).read_text())["rows"]:
            stamp = datetime.fromisoformat(event["at"])
            assert end - timedelta(days=60) <= stamp <= end
            period = "current" if stamp >= end - timedelta(days=30) else "previous"
            counts[period].update(set(event["terms"]))
    catalog = BeautifulSoup((public_dir / "tags/index.html").read_text(), "html.parser")
    for tile in catalog.select("[data-topic-name]"):
        path = tile.find("a")["href"]
        if not path.startswith("/trends/"):
            continue  # A newly discovered, uncurated term can still go straight to search.
        name = tile["data-topic-name"]
        file = public_dir / path.strip("/") / "index.html"
        topic = BeautifulSoup(file.read_text(), "html.parser")
        assert topic.h1.get_text(strip=True) == name
        assert topic.select_one(".topic-definition").text == tile.find("p").text
        assert tile.small.text in topic.select_one(".topic-actions").text
        schema = json.loads(topic.select_one('script[type="application/ld+json"]').string)
        assert schema["about"]["@type"] == "DefinedTerm"
        assert schema["about"]["name"] == name
        urls = [urlparse(item["url"]).path for item in schema["mainEntity"]["itemListElement"]]
        assert urls == [a["href"] for a in topic.select(".topic-articles h3 a")]
        assert [el.text for el in topic.select(".topic-plot__counts strong")] == [
            str(counts[k][name]) if window["basis"][k]["total"] else "—"
            for k in ("previous", "current")
        ], name
        if name in known:
            for period, totals in counts.items():
                assert totals[name] == known[name][period], name


def test_graph_pair_evidence_and_brand_navigation(page: Page, site_url: str, public_dir: Path) -> None:
    base = public_dir / "data/stack-trends"
    index = json.loads((base / "index.json").read_text())
    data = json.loads((base / index["windows"]["30d"]["path"]).read_text())
    page.set_viewport_size({"width": 1490, "height": 930})
    page.goto(site_url + "/scenarios/", wait_until="networkidle")
    technical = _technical_order(page, base, index, data)
    vendors = [item for item in data["trends"] if item["id"] not in technical]
    if vendors:
        tab = page.locator("[data-signal-filter=brands]")
        tab.click()
        expect(tab).to_have_attribute("aria-pressed", "true")
        assert parse_qs(urlparse(page.url).query)["scope"] == ["brands"]
        assert page.locator("#signal-list button").evaluate_all("els => els.map(el => el.dataset.topicId)") == [
            item["id"] for item in vendors
        ]
        assert all(point["id"] in technical for point in page.evaluate("graphSignals.model.points")[1:])
        page.reload(wait_until="networkidle")
        expect(page.locator("#signal-topic")).to_have_text(vendors[0]["topic"])
        page.go_back(wait_until="networkidle")
        expect(page.locator("[data-signal-filter=all]")).to_have_attribute("aria-pressed", "true")
        # A search unique to this scope auto-selects it, but the user can
        # explicitly leave the scope without first clearing the search box.
        vendor = next((item for item in vendors if not any(
            item["topic"].casefold() in key.casefold() for key in technical
        )), None)
        if vendor and technical:
            query = page.locator("#signal-query")
            query.fill(vendor["topic"])
            expect(tab).to_have_attribute("aria-pressed", "true")
            page.locator("[data-signal-filter=all]").click()
            expect(query).to_have_value("")
            expect(page.locator("[data-signal-filter=all]")).to_have_attribute("aria-pressed", "true")
            assert "scope" not in parse_qs(urlparse(page.url).query)
    if not technical or not page.locator("#signal-peer option").count():
        pytest.skip("no co-occurrence in current snapshot")
    center = next(item for item in data["trends"] if item["id"] == technical[0])
    matrix = page.locator("#trend-matrix")
    expect(matrix).to_have_attribute("aria-keyshortcuts", "Enter Space Shift+Enter")
    link = page.evaluate("""() => {
      const [center, ...outer] = graphSignals.model.points;
      const t = window.AIStackTrends;
      for (const [i, point] of outer.entries()) {
        const r = t.topologyRoute(center, point, i);
        const mid = k => (r.start[k] + 3*r.firstControl[k] + 3*r.secondControl[k] + r.end[k]) / 8;
        const x = mid("x"), y = mid("y");
        if (!t.hitTestMatrix([center, ...outer], x, y)) return { x, y, id: point.id };
      }
    }""")
    assert link
    matrix.click(position={"x": link["x"], "y": link["y"]})
    expect(page.locator("#signal-peer")).to_have_value(link["id"])
    assert parse_qs(urlparse(page.url).query)["peer"] == [link["id"]]
    matrix.focus()
    matrix.press("End")
    last_node = page.evaluate("graphSignals.model.points.at(-1).id")
    matrix.press("Shift+Enter")
    expect(page.locator("#signal-peer")).to_have_value(last_node)
    expect(page.locator("#signal-topic")).to_have_text(center["topic"])
    peer_id = page.locator("#signal-peer option").evaluate_all(
        "els => els.map(o => o.value)[Math.min(1, els.length - 1)]"
    )
    peer = next(item for item in data["trends"] if item["id"] == peer_id)
    page.locator("#signal-peer").select_option(peer_id)
    end = datetime.fromisoformat(data["basis"]["as_of"].replace("Z", "+00:00"))
    start = end - timedelta(days=30)
    previous = 0
    current = []
    for ref in index["history"]:
        for row in json.loads((base / ref["path"]).read_text())["rows"]:
            if not {center["topic"], peer["topic"]}.issubset(row["terms"]):
                continue
            date = datetime.fromisoformat(row["at"].replace("Z", "+00:00"))
            if start <= date <= end:
                current.append((date, row))
            elif start - timedelta(days=30) <= date < start:
                previous += 1
    current.sort(key=lambda entry: entry[0], reverse=True)
    previous_text = f"{previous} 条" if data["basis"]["previous"]["total"] else "无数据"
    expect(page.locator("#signal-totals")).to_have_text(f"本期 {len(current)} 条 上期 {previous_text}")
    expected_words = [center["topic"], peer["topic"]]
    compare = page.locator("#signal-compare").get_attribute("href") or ""
    assert parse_qs(urlparse(compare).query)["word"] == expected_words
    assert parse_qs(urlparse(page.url).query)["peer"] == [peer_id]
    anchors = page.locator("#signal-events a")
    expect(anchors).to_have_count(min(len(current), 5))
    for _ in range(5, len(current), 5):
        page.locator("#signal-more").click()
    expect(page.locator("#signal-more")).to_be_hidden()
    assert [(unquote(a), t) for a, t in anchors.evaluate_all(
        "els => els.map(a => [a.getAttribute('href'), a.querySelector('span').textContent])"
    )] == [(unquote(row["url"]), row["title"]) for _, row in current]
    leads = anchors.evaluate_all("els => els.map(a => a.querySelector('strong')?.textContent)")
    questions = anchors.evaluate_all("els => els.map(a => a.querySelector('[data-kind=ask]')?.textContent)")
    prompts = anchors.evaluate_all("els => els.map(a => a.querySelector('[data-kind=prompt]')?.textContent)")
    intros = anchors.evaluate_all("els => els.map(a => a.querySelector('[data-kind=intro]')?.textContent)")
    assert all(not leads[i] for i, (_, row) in enumerate(current) if row["kind"] == "title")
    assert all(not questions[i] for i, (_, row) in enumerate(current) if row["kind"] != "title")
    assert all(not prompts[i] for i, (_, row) in enumerate(current) if row["kind"] == "title")
    assert all(not intros[i] for i, (_, row) in enumerate(current) if row["kind"] != "analysis")
    anchors.first.click()
    original = page.locator("main [data-original-title]")
    expect(original if original.count() else page.locator("main h1").first).to_have_text(current[0][1]["title"])
    expect(page.locator(".article-reading")).to_be_visible()
    if "编辑导读" in page.locator(".reading-byline").inner_text():
        assert leads[0] == page.locator("#reading-title").inner_text()
    else:
        assert not leads[0]
    if questions[0]:
        assert questions[0] == page.locator("#reading-title").inner_text()
        expect(page.locator(".article-reading")).to_contain_text("如何核实")
    if prompts[0]:
        assert prompts[0] == page.locator("#reading-title").inner_text()
    if intros[0]:
        expect(page.locator(".article-reading")).to_contain_text(intros[0])
    page.go_back(wait_until="networkidle")
    expect(page.locator("#signal-peer")).to_have_value(peer_id)
    for width in (320, 390, 768, 1280):
        page.set_viewport_size({"width": width, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        expect(page.locator("#signal-peer")).to_be_visible()


def test_corrupt_history_hides_relationships_and_can_retry(page: Page, site_url: str) -> None:
    pattern = "**/data/stack-trends/windows/keywords-*.json"
    page.route(pattern, lambda route: route.fulfill(content_type="application/json", body="{}"))
    page.goto(site_url + "/scenarios/", wait_until="networkidle")
    if not page.locator("#signal-list button").count():
        pytest.skip("no topics in current snapshot")
    expect(page.locator("#signal-history-retry")).to_be_visible()
    expect(page.locator("#signal-events a")).to_have_count(0)
    expect(page.locator("#signal-compare")).to_be_hidden()
    expect(page.locator("#signal-peer option")).to_have_count(0)
    assert not page.evaluate("graphSignals.model.hits || graphSignals.model.points.length > 1")
    page.unroute(pattern)
    page.locator("#signal-history-retry").click()
    expect(page.locator("#signal-events a").first).to_be_visible()
    expect(page.locator("#signal-history-retry")).to_be_hidden()
    assert page.evaluate("graphSignals.model.hits.size") > 0


def test_graph_no_script_topics_and_brands_are_distinct(browser: Browser, site_url: str) -> None:
    context = browser.new_context(java_script_enabled=False)
    try:
        page = context.new_page()
        page.goto(site_url + "/scenarios/")
        fallback = page.locator("#signal-fallback")
        expect(fallback).to_be_visible()
        groups = fallback.locator("ul")
        expect(groups).to_have_count(2)
        for title in groups.first.locator("a").all_inner_texts():
            assert title not in {"OpenAI", "Anthropic", "Hacker News", "掘金", "博客与播客"}
        assert not set(groups.first.locator("a").all_inner_texts()) & set(groups.last.locator("a").all_inner_texts())
    finally:
        context.close()


def test_graph_native_topics_link_survives_a_failed_runtime(page: Page, site_url: str) -> None:
    page.route("**/js/knowledge*.js", lambda route: route.abort())
    page.goto(site_url + "/scenarios/", wait_until="networkidle")
    page.locator(".signal-fallback-open").click()
    expect(page.locator("#signal-fallback")).to_be_visible()
    expect(page.locator("#signal-fallback ul")).to_have_count(2)


@pytest.mark.parametrize("width", (393, 1440))
def test_graph_reserves_the_control_rows_while_scripts_load(
    page: Page, site_url: str, width: int
) -> None:
    page.set_viewport_size({"width": width, "height": 840})
    page.route("**/js/knowledge*.js", lambda route: route.abort())
    page.goto(site_url + "/scenarios/")
    controls = page.locator(".mode-switcher, .graph-window")
    expect(controls).to_have_count(2)
    assert controls.evaluate_all("groups => groups.every(group => group.inert)")
    stage = page.locator("#graph-signals")
    initial = stage.bounding_box()
    assert initial is not None

    page.unroute("**/js/knowledge*.js")
    page.reload()
    expect(page.locator("#graph-workbench")).to_have_attribute("data-signal-state", "ready")
    assert controls.evaluate_all("groups => groups.every(group => !group.inert)")
    ready = stage.bounding_box()
    assert ready is not None
    assert abs(initial["y"] - ready["y"]) <= 1


def test_article_meter_particles_preserve_readings_and_motion_preference(
    page: Page, site_url: str, public_dir: Path
) -> None:
    sample = next(
        (
            path.parent.name
            for path in sorted((public_dir / "posts").glob("*/index.html"), reverse=True)
            if path.read_text(encoding="utf-8").count("story-bar-fill") == 2
        ),
        None,
    )
    assert sample, "missing comparison chart"
    page.set_viewport_size({"width": 393, "height": 844})
    page.goto(f"{site_url}/posts/{sample}/#实验读数")
    figure = page.locator("figure#实验读数")
    expect(figure).to_be_in_viewport()
    expect(figure.locator('.story-bar-track[aria-hidden="true"] canvas')).to_have_count(2)
    marks = figure.locator(".story-bars dd")
    measure = """rows => rows.map(row => [
        parseFloat(row.innerText),
        row.querySelector('.story-bar-fill').getBoundingClientRect().width /
          row.querySelector('.story-bar-track').getBoundingClientRect().width * 100
    ])"""
    readings = marks.evaluate_all(measure)
    for value, drawn in readings:
        assert drawn == pytest.approx(value, abs=0.02)
    selector = ".story-bars > div:first-child canvas"
    expect(page.locator("html")).to_have_attribute("data-motion", "off")
    assert not _canvas_moves(page, selector)
    toggle = page.locator("[data-motion-toggle]:visible").first
    toggle.click()
    assert _canvas_moves(page, selector)
    assert marks.evaluate_all(measure) == readings
    toggle.click()
    assert not _canvas_moves(page, selector)
    assert marks.evaluate_all(measure) == readings


def test_article_guidance_preserves_source_boundaries(page: Page, site_url: str, public_dir: Path) -> None:
    examples = {}
    for path in sorted((public_dir / "posts").glob("*/index.html"), reverse=True):
        source = path.read_text(encoding="utf-8")
        if "article-reading" not in source:
            continue
        if "标题线索 · 待核实" in source:
            examples.setdefault("title", path.parent.name)
        elif "编辑导读 ·" in source and "核对来源原句" in source:
            examples.setdefault("editorial", path.parent.name)
        elif "阅读提示 ·" in source and "来源原句" in source:
            examples.setdefault("excerpt", path.parent.name)
        elif "对照整理正文" in source:
            examples.setdefault("rewrite", path.parent.name)
        if len(examples) == 4:
            break
    assert examples, "missing article reader"
    for mode, slug in examples.items():
        page.goto(f"{site_url}/posts/{slug}/", wait_until="domcontentloaded")
        reader = page.locator("section.article-reading")
        expect(reader).to_be_visible()
        expect(reader).to_have_attribute("data-pagefind-ignore", "all")
        expect(reader.locator(".reading-byline a")).to_have_attribute("href", re.compile("^https?://"))
        expect(reader.locator("h2")).not_to_be_empty()
        if mode == "title":
            expect(reader.locator("blockquote, details")).to_have_count(0)
            expect(reader).not_to_contain_text("为什么值得看")
        if mode in ("editorial", "rewrite"):
            if reader.locator(".story-diagram").count() and "article-story" in reader.get_attribute("class"):
                expect(reader.locator(".story-closing")).not_to_be_empty()
                expect(reader.locator("h3")).to_have_count(2)
                expect(reader.locator("figure figcaption")).not_to_be_empty()
            elif mode == "editorial":
                expect(reader).to_contain_text("为什么值得看")
            reader.locator("summary").click()
            expect(reader.locator("details blockquote").first).to_be_visible()
        if mode == "excerpt":
            expect(reader.locator("blockquote").first).not_to_be_empty()


def _story_with_tree(public_dir: Path) -> str:
    for path in sorted((public_dir / "posts").glob("*/index.html"), reverse=True):
        source = path.read_text(encoding="utf-8")
        if all(token in source for token in ("story-diagram", "data-original-title", "tree-bud", "id=source-record")):
            return "/posts/" + path.parent.name + "/"
    raise AssertionError("missing illustrated story with related reading and folded evidence")


@pytest.mark.parametrize("width", [320, 1440])
def test_reading_light_stops_at_the_source_before_the_tree(
    page: Page, site_url: str, public_dir: Path, width: int
) -> None:
    page.set_viewport_size({"width": width, "height": 600})
    page.goto(site_url + _story_with_tree(public_dir), wait_until="domcontentloaded")
    beam = page.locator(".site-reading-progress")
    expect(beam).to_be_hidden()
    expect(beam).to_have_attribute("aria-hidden", "true")
    # Move relative to the end of the copy. Changing the number of suggested
    # articles must never affect the measured fraction.
    def scroll(fraction: float) -> None:
        page.locator("article").evaluate(
            """(article, fraction) => {
                const main = article.closest("main");
                const first = article.getBoundingClientRect().top;
                const last = article.querySelector("#source-record").getBoundingClientRect().bottom;
                const top = main.scrollTop + first - main.getBoundingClientRect().top;
                main.scrollTo({top: top + (last - first - main.clientHeight) * fraction,
                    behavior: "instant"});
            }""", fraction
        )
        page.wait_for_function(
            """ratio => {
                const bar = document.querySelector(".site-reading-progress").getBoundingClientRect();
                return Math.abs(bar.right / innerWidth - ratio) < .01;
            }""", arg=fraction
        )

    scroll(0.08)
    expect(beam).to_be_visible()
    assert beam.evaluate("el => el.getBoundingClientRect().width === innerWidth")
    assert beam.evaluate("el => el.getAnimations({subtree:true}).length") == 0
    page.emulate_media(reduced_motion="no-preference")
    expect(page.locator("html")).to_have_attribute("data-motion", "on")
    assert beam.evaluate("el => el.getAnimations({subtree:true}).length") == 1
    scroll(0.62)
    page.locator("[data-motion-toggle]:visible").first.click()
    assert beam.evaluate("el => el.getAnimations({subtree:true}).length") == 0
    page.locator("#source-record").evaluate("el => { el.open = true; }")
    scroll(1)
    # Tree controls are loaded only when the reader reaches that section.
    page.locator("[data-reading-tree]").evaluate(
        "el => el.scrollIntoView({block: 'start', behavior: 'instant'})"
    )
    expect(page.locator("[data-tree-expand]")).to_be_visible()
    page.locator("[data-tree-expand]").click()
    expect(page.locator("[data-tree-expand]")).to_have_attribute("aria-expanded", "true")
    assert beam.evaluate("el => Math.abs(el.getBoundingClientRect().right - innerWidth) < 2")
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    page.locator("main").evaluate("el => el.scrollTo({top: 0, behavior: 'instant'})")
    expect(beam).to_be_hidden()


def test_illustrations_and_history_are_accessible_without_javascript(
    browser: Browser, site_url: str, public_dir: Path
) -> None:
    context = browser.new_context(java_script_enabled=False, viewport={"width": 390, "height": 844})
    try:
        reader = context.new_page()
        reader.goto(site_url + _story_with_tree(public_dir), wait_until="domcontentloaded")
        expect(reader.locator("figure.story-diagram figcaption")).not_to_be_empty()
        expect(reader.locator("[data-tree-expand]")).to_be_hidden()
        tree = reader.locator("[data-reading-tree]")
        expect(tree).to_have_attribute("data-pagefind-ignore", "all")
        branch = tree.locator("details").first
        branch.locator("summary").click()
        bud = branch.locator("a").first
        expect(bud).to_be_visible()
        href = bud.get_attribute("href")
        assert href and href.startswith("/posts/")
        title = bud.get_attribute("title")
        assert title
        bud.click()
        expect(reader).to_have_url(site_url + href)
        original = reader.locator("[data-original-title]")
        expect(original if original.count() else reader.locator("main h1").first).to_have_text(title)
    finally:
        context.close()


def test_story_outline_tree_disclosure_and_responsive_layout(page: Page, site_url: str, public_dir: Path) -> None:
    url = site_url + _story_with_tree(public_dir)
    for width in (1440, 1024, 768, 390, 320):
        page.set_viewport_size({"width": width, "height": 850})
        page.goto(url, wait_until="domcontentloaded")
        if width == 1440:
            nav = page.get_by_role("navigation", name="文章目录")
            nav.locator('a[href="#story-decision"]').click()
            expect(page.locator("#story-decision")).to_be_in_viewport()
            nav.locator('a[data-level="2"]').nth(1).click()
            expect(page.locator("#source-record")).to_have_attribute("open", "")
            expect(page.locator("#source-record :target")).to_be_in_viewport()
            nav.get_by_text("相关文章", exact=True).click()
        else:
            page.locator("[data-reading-tree]").evaluate(
                "el => el.scrollIntoView({block: 'start', behavior: 'instant'})"
            )
        tree = page.locator("[data-reading-tree]")
        expect(tree).to_be_in_viewport()
        expect(tree.locator(".tree-field")).to_have_attribute("data-drawn", "")
        expect(page.locator('[id="相关文章"]')).to_have_count(1)
        expect(tree.locator(".tree-origin")).to_have_text(page.locator("main h1").first.inner_text())
        expect(tree.locator(".tree-seed svg")).to_have_count(0)
        assert tree.locator(".tree-branch").evaluate_all("""items => items.every(item =>
          Number(item.dataset.more) === item.querySelectorAll(".tree-bud a").length
        )""")
        links = tree.locator("a").evaluate_all(
            """els => els.map(el => [el.pathname, el.querySelector("time").dateTime, el.title])"""
        )
        assert len(links) == len({href for href, _, _ in links}) <= 24
        assert all(href.startswith("/posts/") and title for href, _, title in links)
        dates = tree.locator(".branch-main time").evaluate_all("els => els.map(el => el.dateTime)")
        assert dates == sorted(dates, reverse=True)
        expand = tree.locator("[data-tree-expand]")
        expect(expand).to_have_attribute("aria-expanded", "false")
        label = expand.inner_text()
        expand.click()
        expect(expand).to_have_attribute("aria-expanded", "true")
        expect(tree.locator("details:not([open])")).to_have_count(0)
        assert tree.evaluate("""el => {
          const main = el.closest('main');
          const {left, right} = main.getBoundingClientRect();
          return [...el.querySelectorAll('a, summary, button, .tree-pin, canvas'), ...main.querySelectorAll('figure')]
              .every(child => {
                const rect = child.getBoundingClientRect();
                return rect.width > 0 && rect.left >= left - 1 && rect.right <= right + 1;
              }) && main.scrollWidth <= main.clientWidth + 1;
        }""")
        expect(tree.locator("[data-grow],[data-spark]")).to_have_count(0)
        expand.click()
        expect(expand).to_have_text(label)
        first = tree.locator("details").first
        first.locator("summary").press("Enter")
        expect(first.locator(".tree-bud").first).to_be_visible()
        first.locator("a").first.press("Escape")
        expect(first.locator("summary")).to_be_focused()
        expect(first.locator(".tree-bud").first).to_be_hidden()


def test_tree_light_width_tracks_visible_links_and_stem_has_independent_gaps(
    page: Page, site_url: str, public_dir: Path
) -> None:
    # Measure actual canvas paths, leaving the real drawing implementation in place.
    page.add_init_script("""
      (() => {
        const ctx = CanvasRenderingContext2D.prototype;
        const stroke = ctx.stroke;
        const mark = CanvasGradient.prototype.addColorStop;
        const gaps = new WeakMap();
        CanvasGradient.prototype.addColorStop = function (at, color) {
          if (/^#[a-f0-9]{6}00$/i.test(color)) {
            if (!gaps.has(this)) gaps.set(this, []);
            gaps.get(this).push(at);
          }
          return mark.apply(this, arguments);
        };
        window.treeWidths = { bundle: [], lines: [], dashed: false };
        ctx.stroke = function (...args) {
          if (this.canvas.classList.contains("tree-limbs")) {
            if (this.getLineDash().length) treeWidths.dashed = true;
            if (gaps.has(this.strokeStyle)) {
              treeWidths.bundle.push([this.lineWidth, gaps.get(this.strokeStyle)]);
            } else if (typeof this.strokeStyle === "string" && this.globalAlpha >= .4) {
              treeWidths.lines.push(this.lineWidth);
            }
          }
          return stroke.apply(this, args);
        };
      })();
    """)
    url = site_url + _story_with_tree(public_dir) + "#相关文章"
    for width in (1440, 390):
        page.set_viewport_size({"width": width, "height": 920})
        page.goto(url, wait_until="networkidle")
        expect(page.locator(".tree-field")).to_have_attribute("data-drawn", "")
        counts = page.locator(".tree-branch").evaluate_all(
            'els => els.map(el => el.querySelectorAll(".tree-bud a").length)'
        )
        drawing = page.evaluate("window.treeWidths")
        widths = drawing["lines"][-len(counts):]
        parts = drawing["bundle"]
        assert not drawing["dashed"]
        assert len({tuple(stops) for _, stops in parts if len(stops) > 4}) >= 5
        assert len(widths) == len(counts) and 0 < max(widths) < sum(w for w, _ in parts) / 3
        for left, w in zip(counts, widths, strict=True):
            assert all(w > v for right, v in zip(counts, widths, strict=True) if left > right)


def test_tree_comet_respects_motion_and_leaves_text_clickable(page: Page, site_url: str, public_dir: Path) -> None:
    page.set_viewport_size({"width": 1440, "height": 900})
    page.goto(site_url + _story_with_tree(public_dir) + "#相关文章", wait_until="networkidle")
    tree = page.locator("[data-reading-tree]")
    expect(tree).to_be_in_viewport()
    expect(tree.locator(".tree-field")).to_have_attribute("data-drawn", "")
    assert not _canvas_moves(page, ".tree-sparks")
    assert not _canvas_moves(page, ".tree-depth")
    haze = tree.locator(".tree-haze")
    assert haze.evaluate("el => el.width * el.height <= 10000")
    assert not _canvas_moves(page, ".tree-haze")
    tree.evaluate("""el => {
      el.addEventListener("animationstart", event => {
        if (event.animationName === "title-spark") event.target.dataset.litOnce = "yes";
      });
    }""")
    page.locator(".site-header__motion").click()
    branch = tree.locator(".branch-main").first
    expect(tree.locator(".tree-field")).to_have_attribute("data-live", "")
    assert branch.locator(".branch-caption").evaluate(
        'el => el.getAnimations().some(a => a.animationName === "tree-float" && a.playState === "running")'
    )
    assert tree.locator(".tree-depth").evaluate(
        """async el => {
          const start = el.style.transform;
          for (let i = 0; i < 9; i++) await new Promise(resolve => requestAnimationFrame(resolve));
          return el.style.transform !== start;
        }"""
    )
    assert _canvas_moves(page, ".tree-depth")
    haze.scroll_into_view_if_needed()
    # The light changes hue and shape within the canvas. A CSS translation
    # of a static bitmap would satisfy neither condition.
    assert haze.evaluate("""async canvas => {
      const ctx = canvas.getContext('2d');
      const pixels = () => ctx.getImageData(0, 0, canvas.width, canvas.height).data;
      const initial = pixels();
      for (let i = 0; i < 28; i++) await new Promise(next => requestAnimationFrame(next));
      const final = pixels();
      let hue = 0, brighter = 0, dimmer = 0;
      for (let i = 0; i < final.length; i += 4) {
        if (final[i+3] < 12) continue;
        if (Math.abs(final[i] - initial[i]) > 2) hue++;
        if (final[i+3] > initial[i+3]) brighter++;
        if (final[i+3] < initial[i+3]) dimmer++;
      }
      return hue > 10 && brighter > 10 && dimmer > 10;
    }""")
    branch.scroll_into_view_if_needed()
    # A moving canvas alone is insufficient. Check the actual title gradient
    # between the brief comet highlights, before any pointer interaction.
    page.wait_for_function("""() => {
      const branches = [...document.querySelectorAll('.tree-branch')];
      return branches.some(item => {
        const title = item.querySelector('.branch-main .branch-title:not([data-spark])');
        if (!title) return false;
        const tint = parseFloat(item.style.getPropertyValue('--mist'));
        const gradient = getComputedStyle(title).backgroundImage;
        if (!Number.isFinite(tint) || !gradient.startsWith('linear-gradient')) return false;
        if (!title.dataset.gradient) title.dataset.gradient = gradient;
        return title.dataset.gradient !== gradient;
      });
    }""", timeout=5000)
    branch.hover()
    expect(branch.locator(".branch-caption")).to_have_css("animation-play-state", "paused")
    branch.focus()
    expect(branch.locator("[data-lit-once]")).to_have_count(1)
    assert _canvas_moves(page, ".tree-sparks")
    assert not _canvas_moves(page, ".tree-limbs")
    page.locator(".site-header__motion").click()
    expect(branch.locator(".branch-caption")).to_have_css("animation-name", "none")
    expect(tree.locator(".tree-depth")).to_have_css("transform", "none")
    expect(branch.locator(".branch-title")).to_have_css("background-image", "none")
    assert tree.locator(".tree-branch").evaluate_all("""els => els.every(el =>
      !el.style.getPropertyValue('--mist') && !el.style.getPropertyValue('--mist-ink'))""")
    assert not _canvas_moves(page, ".tree-depth")
    assert not _canvas_moves(page, ".tree-haze")
    expect(tree.locator("[data-grow],[data-spark]")).to_have_count(0)
    assert not _canvas_moves(page, ".tree-sparks")
    assert branch.evaluate("el => {const r=el.getBoundingClientRect(); return el.contains(document.elementFromPoint(r.x+10,r.y+10))}")


def test_model_radar_compares_language_values_and_matrix_preserves_positions(
    page: Page, site_url: str, public_dir: Path
) -> None:
    # Fix the facet values only in the served fixture. This stays meaningful
    # if the next public export does not yet contain the matching breakdown.
    scores = json.loads((ROOT / "blog/data/model_benchmarks.json").read_bytes())
    board = scores["arena"]
    _with_costs(board)
    roster = board["rows"]
    board["breakdown"] = {
        "revision": "e" * 40,
        "as_of": board["as_of"],
        "rows": [
            ["vendor", "MIT" if i % 2 else "Proprietary", *[1400 + j - i for j in range(25)]]
            for i in range(len(roster))
        ],
    }
    board["breakdown"]["rows"][1][11] = None
    roster[0]["p50_usd"], roster[1]["p50_usd"] = 2, 0.5
    _serve_scores(page, site_url, public_dir, scores)
    page.goto(f"{site_url}/models/?board=arena")
    radar = page.locator("#rank-radar")
    expect(radar.locator(".web-main .web-dot")).to_have_count(8)
    radar.locator(".ability-tabs button", has_text="语言").click()
    expect(radar.locator(".web-main .web-dot")).to_have_count(9)
    expect(radar.locator(".ability-readout")).to_contain_text("1,408")
    expect(radar.locator(".ability-source")).to_have_attribute(
        "href",
        "https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/tree/"
        + "e" * 40
        + "/text_style_control",
    )
    radar.locator(".ability-choice").select_option("1")
    expect(radar.locator(".web-peer .web-dot")).to_have_count(8)
    expect(radar.locator(".web-peer polygon")).to_have_count(0)
    expect(radar.locator(".ability-readout .ability-peer")).to_have_text("1,407")
    dial = radar.get_by_role("slider", name="选择雷达分项", exact=False)
    dial.press("Home")
    dial.press("ArrowRight")
    expect(dial).to_have_attribute("aria-valuenow", "2")
    expect(dial).to_have_attribute("aria-valuetext", re.compile("缺测"))
    expect(radar.locator(".ability-readout .ability-result")).to_have_text("1,409")
    expect(radar.locator(".ability-readout .ability-peer")).to_have_text("—")
    dial.press("End")
    expect(dial).to_have_attribute("aria-valuenow", "9")
    dial.press("Home")
    expect(dial).to_have_attribute("aria-valuenow", "1")
    radar.locator(".ability-info summary").click()
    expect(radar.locator("tbody tr")).to_have_count(9)
    expect(radar.locator("tbody tr").nth(1).locator("td").last).to_have_text(str(len(roster) - 1))
    expect(radar.locator("tbody tr").nth(1).locator(".ability-peer")).to_have_text("—")
    radar.locator(".ability-cost").click()
    expect(radar.locator(".web-main .web-dot")).to_have_count(10)
    expect(radar.locator("a.ability-caption")).to_have_attribute(
        "href", "https://arena.ai/leaderboard/chat/text"
    )
    radar.locator(".ability-info summary").click()
    cost = radar.locator("tbody tr").last
    expect(cost).to_contain_text("成本")
    expect(cost.locator(".ability-result")).to_have_text("$2")
    expect(cost.locator(".ability-peer")).to_have_text("$0.5")
    params = parse_qs(urlparse(page.url).query)
    assert params["radar"] == ["languages"] and params["p50"] == ["1"]
    assert params["peer"] == [roster[1].get("record", roster[1]["name"])]
    page.reload()
    expect(radar.locator(".ability-tabs [aria-pressed=true]")).to_have_text("语言")
    expect(radar.locator(".web-peer .web-dot")).to_have_count(9)
    expect(radar.locator(".ability-cost")).to_have_attribute("aria-pressed", "true")
    cell = page.locator('#rank-access [data-slot="arena-open"]')
    expect(cell).to_have_text(f"{len(roster) // 2:,}")
    cell.click()
    expect(cell).to_be_focused()
    expect(cell).to_have_attribute("aria-pressed", "true")
    expect(page.locator(".rank-entry").first).to_have_attribute("data-position", "2")
    expect(page.locator("#rank-model")).to_have_text(roster[1]["name"])
    assert parse_qs(urlparse(page.url).query)["license"] == ["open"]
    page.reload()
    expect(cell).to_have_attribute("aria-pressed", "true")
    expect(page.locator(".rank-entry .model-permit").first).to_have_text("开源许可")
    cell.click()
    assert "license" not in parse_qs(urlparse(page.url).query)
    page.locator('[data-slot="arena-zh-all"]').click()
    expect(page.locator("#rank-board")).to_have_attribute("data-mode", "arena-zh")
    for width in (320, 360, 430, 820, 961, 1024, 1260):
        page.set_viewport_size({"width": width, "height": 780})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert page.locator("#rank-access").evaluate("el=>el.scrollWidth<=el.clientWidth+1")
    assert _basic_wcag_violations(page) == []


def test_two_axes_need_a_verified_cost_to_show_a_tradeoff(
    page: Page, site_url: str, public_dir: Path
) -> None:
    scores = json.loads((ROOT / "blog/data/model_benchmarks.json").read_bytes())
    board = scores["arena"]
    _with_costs(board)
    board["breakdown"] = {
        "revision": "e" * 40,
        "as_of": board["as_of"],
        "rows": [
            ["vendor", "MIT", 1440 - i, 1420 - i, *[None] * 23] for i in range(len(board["rows"]))
        ],
    }
    board["rows"][0]["p50_usd"] = 0.03
    board["rows"][1]["p50_usd"] = None
    board["rows"][2]["p50_usd"] = 0.04
    _serve_scores(page, site_url, public_dir, scores)
    page.goto(f"{site_url}/models/?board=arena")
    radar = page.locator("#rank-radar")
    expect(radar.locator("h3")).to_have_text("表现与成本")
    expect(radar.locator(".web-main .web-dot")).to_have_count(3)
    expect(radar.locator("a.ability-caption")).to_contain_text("成本中位数")
    radar.locator(".ability-cost").click()
    expect(radar.locator(".ability-web")).to_have_count(0)
    assert parse_qs(urlparse(page.url).query)["p50"] == ["0"]
    page.reload()
    expect(radar.locator(".ability-web")).to_have_count(0)
    page.goto(f"{site_url}/models/?board=arena&p50=1")
    page.locator('.rank-entry[data-position="2"]').click()
    expect(radar.locator(".ability-cost")).to_be_hidden()
    expect(radar.locator(".ability-web")).to_have_count(0)
    expect(radar.locator("h3")).to_have_text("能力分项")


def test_model_control_frame_tracks_the_full_selected_card_and_respects_reduced_motion(
    page: Page, site_url: str
) -> None:
    page.set_viewport_size({"width": 1400, "height": 970})
    page.emulate_media(reduced_motion="no-preference")
    page.goto(f"{site_url}/models/")
    page.evaluate("""() => {
      const original = Element.prototype.animate;
      window.framesSeen = [];
      Element.prototype.animate = function(keys, options) {
        if (this.classList.contains('choice-flight')) {
          const r = this.getBoundingClientRect();
          framesSeen.push([r.x,r.y,r.width,r.height,keys[0].transform]);
        }
        return original.call(this,keys,options);
      };
    }""")
    for selector, target in [
        ('[data-rank-group="语音"]', "#rank-controls [aria-current]"),
        ('.rank-task[data-key="asr-en"] button', "#rank-options [data-active=true]"),
    ]:
        before = page.evaluate("framesSeen.length")
        page.locator(selector).click()
        page.wait_for_function("n => framesSeen.length > n", arg=before)
        rect = page.locator(target).bounding_box()
        assert rect
        frame = page.evaluate("framesSeen.at(-1)")
        assert frame[:4] == pytest.approx([rect[k] for k in ("x", "y", "width", "height")], abs=1)
        assert frame[4].startswith("translate(")
    page.emulate_media(reduced_motion="reduce")
    page.locator('.rank-task[data-key="asr-zh"] button').click()
    page.evaluate("new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)))")
    assert page.evaluate("framesSeen.length") == 2
    expect(page.locator(".choice-flight")).to_have_count(0)


def test_model_dark_horse_uses_real_adjacent_rankings_not_filters(
    page: Page, site_url: str, public_dir: Path
) -> None:
    scores = json.loads((ROOT / "blog/data/model_benchmarks.json").read_bytes())
    board = scores["arena"]
    roster = board["rows"]
    board["previous"] = {
        "source": "archive",
        "as_of": "2026-01-02",
        "rows": [[r["name"], r["score"]] for r in roster[1:]],
    }
    _serve_scores(page, site_url, public_dir, scores)
    page.goto(f"{site_url}/models/?board=arena&period=recent")
    button = page.locator("#rank-surprise")
    expect(button).to_be_visible()
    expect(button).to_contain_text(roster[0]["name"])
    expect(button).to_contain_text("上期未上榜 → 本期第 1 名")
    horse = button.locator(".dark-horse")
    assert not horse.evaluate("e=>e.getAnimations({subtree:true}).length")
    page.emulate_media(reduced_motion="no-preference")
    page.wait_for_function(
        "() => document.querySelector('#rank-surprise .horse-stride').getAnimations().length > 0"
    )
    page.locator("#rank-filter").fill("no-matching-result-00000")
    expect(button).to_contain_text(roster[0]["name"])
    button.click()
    expect(page.locator("#rank-model")).to_have_text(roster[0]["name"])
    expect(page.locator("#rank-model")).to_be_focused()
    page.locator('[data-period="year"]').click()
    expect(button).to_be_hidden()


def test_catalog_matrix_keeps_weight_license_and_vendor_routes_separate(
    page: Page, site_url: str
) -> None:
    data = json.loads((ROOT / "blog/static/data/model-catalog.json").read_bytes())
    sample = next(
        (model, proof)
        for sheet in data.values()
        for model, proof in sheet.get("cards", {}).items()
        if proof[0] in ("mit", "apache-2.0")
    )
    page.set_viewport_size({"width": 360, "height": 844})
    page.goto(f"{site_url}/models/?board=catalog&" + urlencode({"q": sample[0]}))
    cell = page.locator('#catalog-bands [data-slot="-open"]')
    expect(cell).to_be_enabled()
    cell.click()
    first = (
        page.locator("#catalog-list li").filter(has=page.get_by_text(sample[0], exact=True)).first
    )
    label = first.locator(".model-permit")
    expect(label).to_have_text(re.compile("开源许可"))
    expect(label).to_have_attribute(
        "href", "https://huggingface.co/" + sample[0] + "/tree/" + sample[1][2]
    )
    page.reload()
    expect(cell).to_have_attribute("aria-pressed", "true")
    page.locator("#catalog-clear").click()
    expect(page.locator('#catalog-bands [data-slot="-all"]')).to_have_attribute(
        "aria-pressed", "true"
    )
    page.select_option("#catalog-source", "channel")
    negative = page.locator('#catalog-bands [data-slot="-closed"]')
    if any(r.get("open_weight") is False for r in data["OpenRouter"]["items"]):
        negative.click()
        expect(page.locator("#catalog-list .model-permit").first).to_contain_text("未开放权重")
        expect(page.locator("#catalog-list .model-permit").first).to_contain_text("平台标注")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
