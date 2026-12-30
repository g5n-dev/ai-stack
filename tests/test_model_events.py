"""Offline, miniature vendor pages exercise the same collectors CI runs."""

from __future__ import annotations

import json
from copy import deepcopy
from datetime import date
from pathlib import Path

import pytest
import requests
import yaml

from crawler.model_events import lifecycle, products, releases, seed
from crawler.model_events.archive import FILE, canonical, collect, validate

TODAY = date(2026, 12, 30)
EMPTY = {"schema": 1, "events": [], "sources": {}}


def pairs(rows):
    return [(row.date, row.kind, row.model) for row in rows]


def test_status_dates_are_not_guesses_and_replacements_are_never_retired():
    table = """
## Upcoming deprecations
| **Jan 3, 2027** | @gpt-6.4@ | Deprecated | @gpt-7@ | Aug 2, 2026 |
## Past deprecations
| **Feb 17, 2026** | <a id="old"></a>@chatgpt-4o-latest@ | @gpt-5.1-chat-latest@ | Nov 18, 2025 |
""".replace("@", chr(96))
    assert pairs(lifecycle.openai_models(table)) == [
        ("2026-08-02", "sunset", "gpt-6.4"),
        ("2026-02-17", "shutdown", "chatgpt-4o-latest"),
    ]
    assert pairs(
        lifecycle.claude_api("""
| claude-x | Active | N/A | Not sooner than November 9, 2027 |
| claude-y | Deprecated | June 9, 2026 | To be announced |
| claude-z | Retired | February 1, 2026 | April 2, 2026 |
""")
    ) == [
        ("2026-06-09", "sunset", "claude-y"),
        ("2026-02-01", "sunset", "claude-z"),
        ("2026-04-02", "shutdown", "claude-z"),
    ]
    assert pairs(
        lifecycle.chat_retirements(
            "<article><p>GPT-4o and additional models were deprecated in ChatGPT on "
            "February 13, 2026. The API remains available.</p></article>"
        )
    ) == [("2026-02-13", "retire", "GPT-4o")]
    (event,) = lifecycle.gemini_api("""
| gemini-9 | Earliest shutdown: December 5, 2026 | gemini-10 |

> Effective December 15, 2026, API requests to gemini-4-argon from
> existing projects automatically route to [gemini-4-carbon](/model).
""")
    assert (event.kind, event.date, event.model, event.to) == (
        "transfer",
        "2026-12-15",
        "gemini-4-argon",
        "gemini-4-carbon",
    )
    assert pairs(
        lifecycle.grok_api(
            "grok-8 reached end of life on December 5, 2026 and is no longer served on the API."
        )
    ) == [("2026-12-05", "shutdown", "grok-8")]


def test_new_models_and_separate_pricing_changes_are_discovered_without_a_board():
    assert pairs(
        releases.openai("""
### December, 2026
#### Dec 18
Feature · Model: gpt-7.3-astra · API: v1/responses

GPT-7.3 Astra is available in the Responses API.
#### Dec 19
Update · Model: gpt-7.3-astra · Model: gpt-7.4

GPT-7.3 Astra costs 70% less, while GPT-7.4 costs 5% less.
#### Dec 20
Update · Model: gpt-7.3-astra

GPT-7.3 Astra costs 70% less than an earlier version.
""")
    ) == [
        ("2026-12-18", "launch", "gpt-7.3-astra"),
        ("2026-12-19", "price", "gpt-7.3-astra"),
        ("2026-12-19", "price", "gpt-7.4"),
    ]
    assert pairs(
        releases.google(
            "## October 1, 2026 {#10-1-2026}\n* Released @gemini-new-preview@ in preview.".replace(
                "@", chr(96)
            )
        )
    ) == [("2026-10-01", "preview", "gemini-new-preview")]
    assert pairs(
        releases.anthropic(
            "### October 1, 2026\n* We’ve launched [Claude Sonnet 6.7](/url), built for tests."
        )
    ) == [("2026-10-01", "launch", "Claude Sonnet 6.7")]
    assert pairs(
        releases.deepseek("""
## 时间: 2026-01-29

### DeepSeek-V7.2-Flash 发布

随着 DeepSeek-V7.2-Flash 上线，API 价格同步下调。

### DeepSeek-V6 更新

价格见文档。
""")
    ) == [
        ("2026-01-29", "launch", "DeepSeek-V7.2-Flash"),
        ("2026-01-29", "price", "DeepSeek-V7.2-Flash"),
        ("2026-01-29", "boost", "DeepSeek-V6"),
    ]
    assert pairs(
        releases.repository(
            "- 2026-09-11: Qwen4-35B is now available on [Hugging Face Hub](https://huggingface.co)"
        )
    ) == [("2026-09-11", "open", "Qwen4-35B")]
    assert pairs(
        releases.minimax("## 2026 年 9 月 1 日\n> [card] [MiniMax M5](/blog)\n>\n> 一个开源模型。")
    ) == [("2026-09-01", "open", "MiniMax M5")]
    assert pairs(
        releases.kimi(
            '<div class="card-body"><h2 class="card-title">Kimi K4.1 Pro</h2>'
            '<p class="card-date">2026-06-10</p></div>'
        )
    ) == [("2026-06-10", "launch", "Kimi K4.1 Pro")]


def test_features_and_reset_banking_are_scoped_to_the_product():
    fragment = """
    <article><h1>June 11, 2026</h1><h2>Codex updates</h2>
    <p>Eligible Plus and Pro users now have rate-limit reset banking, including
    one free reset at launch in Codex.</p>
    <p>You can see remaining usage and when your limits reset.</p>
    <p>ChatGPT usage limits were not reset.</p>
    <h1>December 14, 2026</h1>
    <h2>Skydive in ChatGPT for Mac</h2>
    <p>With Skydive, you can ask ChatGPT to point to a control on your Mac.</p>
    <h1>December 18, 2026</h1>
    <h2>Updates in ChatGPT Voice</h2><p>We’re rolling out Live 1.2 in ChatGPT.</p>
    <h1>December 20, 2026</h1>
    <h2>Introducing ChatGPT Images 3.0</h2><p>Better at preserving details across edits.</p>
    </article>
    """
    rows = list(products.chatgpt(fragment))
    assert pairs(rows) == [
        ("2026-06-11", "reset", "Codex"),
        ("2026-12-14", "guide", "ChatGPT Skydive"),
        ("2026-12-18", "voice", "ChatGPT Voice / Live 1.2"),
        ("2026-12-20", "portrait", "ChatGPT Images 3.0"),
    ]
    assert all(e.family == "GPT" for e in rows)
    assert not list(products.chatgpt("<article><p>ChatGPT usage limits were reset.</p></article>"))
    assert not list(products.reports("2026-11-02", "<p>I wish OpenAI usage limits were reset.</p>"))


def test_sitemap_and_rss_never_choose_arbitrary_download_urls():
    raw = """
    <loc>http://localhost/blog/seed-2-3</loc>
    <loc>https://seed.bytedance.com/blog/seed-2-3?redirect=foo</loc>
    <loc>https://seed.bytedance.com/blog/seed-2-3/../</loc>
    <loc>https://seed.bytedance.com/blog/new-seed-2-3</loc>
    <loc>https://seed.bytedance.com/blog/new-seed-2-3</loc>
    <loc>https://seed.bytedance.com/blog/seedance-3-1</loc>
    """
    first = f"{seed.HOST}/en/blog/new-seed-2-3"
    assert list(seed.discover(raw, set(), 1)) == [first]
    assert list(seed.discover(raw, {first}, 3)) == [f"{seed.HOST}/en/blog/seedance-3-1"]
    assert pairs(
        seed.parse("<header><p>Feb 14, 2026</p><h1>Seed 2.0 Official Launch</h1></header>")
    ) == [
        ("2026-02-14", "launch", "Seed 2.0"),
    ]
    rss = """
    <rss xmlns:content="http://purl.org/rss/1.0/modules/content/"><channel><item>
    <link>https://latent.space/p/ainews-valid</link>
    <pubDate>Wed, 02 Sep 2026 05:44:39 GMT</pubDate>
    <content:encoded><![CDATA[<p>Usage limits were reset by 8pm PST (@thsottiaux).</p>]]>
    </content:encoded></item></channel></rss>"""
    assert pairs(products.news(rss)) == [("2026-09-02", "reset", "ChatGPT / Codex")]
    assert not list(products.news(rss.replace("latent.space/", "latent.space.other/")))
    assert not list(products.news(rss.replace("@thsottiaux", "anonymous")))
    assert not list(products.news(rss.replace("were reset", "were not reset")))


def test_publication_is_idempotent_and_partial_failures_preserve_evidence():
    page = """
**2026-06-01**
GLM-5.2

**2026-06-01**
GLM-5.2

**2026-06-02**
GLM-5.3

**2027-01-01**
GLM-6
"""

    def read(url):
        if "z.ai" in url:
            return page
        raise requests.Timeout("transient")

    data = collect(EMPTY, TODAY, sources=["glm", "openai", "seed"], read=read)
    assert [e["model"] for e in data["events"]] == ["GLM-5.2", "GLM-5.3"]
    assert EMPTY["events"] == []
    again = collect(data, TODAY, sources=["openai", "glm"], read=read)
    assert canonical(again) == canonical(data)
    assert collect(data, TODAY, sources=["glm"], read=lambda _: "bad markup") == data
    for item in [
        {"kind": "new"},
        {"to": "unrelated"},
        {"date": "2026-02-29"},
        {"proof": ""},
        {"note": "<b>unexpected</b>"},
        {"source": "test"},
        {"family": "x"},
        {"date": "2027-01-01"},
    ]:
        other = deepcopy(data)
        other["events"][0].update(item)
        with pytest.raises(ValueError):
            validate(other, TODAY)
    duplicate = deepcopy(data)
    duplicate["events"].append(duplicate["events"][0])
    with pytest.raises(ValueError, match="duplicate"):
        validate(duplicate, TODAY)
    data["sources"]["glm"] = "https://unapproved.invalid/"
    with pytest.raises(ValueError, match="unexpected publisher"):
        validate(data, TODAY)


def test_saved_evidence_and_ci_scope():
    data = json.loads(FILE.read_bytes())
    validate(data, date.max)
    assert canonical(data) == FILE.read_bytes()
    assert {e["kind"] for e in data["events"]} >= {
        "reset",
        "guide",
        "voice",
        "portrait",
        "price",
        "boost",
        "open",
        "launch",
        "preview",
        "transfer",
        "retire",
        "sunset",
        "shutdown",
    }
    assert any(
        e["kind"] == "guide" and e["date"] == "2026-12-14" and "Skydive" in e["proof"]
        for e in data["events"]
    )
    workflow = Path(".github/workflows/deploy.yml").read_text()
    job = yaml.safe_load(workflow)["jobs"]["validate"]
    (step,) = [s for s in job["steps"] if "crawler.model_events --refresh" in s.get("run", "")]
    assert "github.event_name == 'schedule'" in step["if"]
    assert "github.event_name == 'workflow_dispatch' && inputs.refresh_data" in step["if"]
    assert "secrets." not in str(job)
    assert workflow.count("--allowed-path 'data/model-events/feed.json'") == 1
    assert workflow.count("$root/data/model-events/feed.json") == 1
    assert workflow.count("cp /tmp/persist-input/data/model-events/feed.json") == 1
    assert "crawler.model_events --check" in Path("scripts/rebuild_release_data.sh").read_text()
    checks = Path(".github/workflows/ci.yml").read_text()
    assert "tests/test_model_events.py" in checks and "crawler.model_events --refresh" not in checks
