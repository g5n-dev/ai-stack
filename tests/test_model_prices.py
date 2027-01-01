"""All pricing tests run without contacting the providers."""

import json
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import requests
from bs4 import BeautifulSoup

from scripts import model_prices as prices


@pytest.fixture
def rates():
    return json.loads(prices.FILE.read_bytes())


def test_each_sheet_uses_the_reviewed_origin_and_is_in_the_artifact(rates):
    prices.verify(rates, datetime.now(UTC).date())
    deploy = Path(".github/workflows/deploy.yml").read_text()
    assert "python3 -m scripts.model_prices --refresh" in deploy
    assert (
        "python3 -m scripts.model_prices --check"
        in Path("scripts/rebuild_release_data.sh").read_text()
    )
    assert deploy.count("--allowed-path 'blog/data/model_prices.json'") == 1
    assert deploy.count("cp /tmp/persist-input/blog/data/model_prices.json") == 1
    assert deploy.count('cp blog/data/model_prices.json "$root/blog/data/model_prices.json"') == 1
    assert "blog/data/model_prices.json" in Path("scripts/artifact_guard.py").read_text()
    assert "tests/test_model_prices.py" in Path(".github/workflows/ci.yml").read_text()
    for vendor, data in rates.items():
        assert data["source"] == prices.URLS[vendor]
        assert all(r["output"] >= 0 for r in data["rates"])


@pytest.mark.parametrize(
    "issue", ["negative", "infinite", "missing", "duplicate", "timeout", "unit", "name"]
)
def test_prices_fail_independently_and_keep_last_check_time(rates, issue):
    today = datetime.now(UTC).date() + timedelta(days=1)

    def read(vendor):
        rows = deepcopy(rates[vendor]["rates"])
        if vendor != "Alibaba Cloud":
            return rows
        if issue == "timeout":
            raise requests.Timeout()
        if issue == "negative":
            rows[0]["output"] = -0.2
        if issue == "infinite":
            rows[0]["output"] = float("inf")
        if issue == "missing":
            rows.pop()
        if issue == "duplicate":
            rows.append(rows[0])
        if issue == "unit":
            rows[0]["basis"] = "short"
        if issue == "name":
            rows[0]["name"] = "<a>vendor</a>"
        return rows

    result = prices.refresh(rates, today, read)
    assert result["Alibaba Cloud"] == dict(rates["Alibaba Cloud"], retained=True)
    assert all(
        v["checked"] == today.isoformat() and not v["retained"]
        for k, v in result.items()
        if k != "Alibaba Cloud"
    )
    with pytest.raises(ValueError, match="No verified"):
        prices.refresh({}, today, read)


def test_extractors_check_units_and_avoid_discount_tiers():
    source = (
        "<div>grok-imagine-video-1.5</div><table>"
        "<tr><td>Output</td><td>$0.08 per second</td></tr></table>"
    )
    assert list(prices.grok(BeautifulSoup(source, "html.parser")))[0]["output"] == 0.08
    with pytest.raises(ValueError):
        list(prices.grok(BeautifulSoup(source.replace("second", "minute"), "html.parser")))
    text = (
        "<table><tr><th>Base tokens</th></tr><tr><th>Name</th><th>Input</th><th>Output</th></tr>"
        "<tr><td data-featured>Claude Test</td><td>$3 / MTok</td><td>$15 / MTok</td></tr>"
        "<tr><td data-featured>Claude B</td><td>$2 / MTok tier</td><td>$10 / MTok</td></tr>"
        "<tr><td>Other</td><td>$1 / MTok</td><td>$5 / MTok</td></tr></table>"
    )
    assert list(prices.anthropic(BeautifulSoup(text, "html.parser"))) == [
        {"name": "Claude Test", "input": 3, "output": 15, "basis": "base"}
    ]


def test_provider_cannot_change_the_displayed_destination(rates):
    rates["Google"]["source"] = "https://example.org/rates"
    with pytest.raises(ValueError, match="unexpected source"):
        prices.verify(rates, datetime.now(UTC).date())


def test_deepseek_compares_peak_and_off_peak_without_using_cache_hits():
    doc = (
        "Peak hours are 01:00 - 04:00 and 06:00 - 10:00 UTC, Monday through Friday, "
        "excluding Chinese public holidays."
        "<table><tr><th>MODEL VERSION</th><th>Flash</th><th>Pro</th></tr>"
        "<tr><td>1M INPUT TOKENS (CACHE MISS)</td><td>OFF-PEAK</td><td>$1</td><td>$2</td></tr>"
        "<tr><td>PEAK</td><td>$2</td><td>$4</td></tr>"
        "<tr><td>1M OUTPUT TOKENS</td><td>OFF-PEAK</td><td>$3</td><td>$4</td></tr>"
        "<tr><td>PEAK</td><td>$6</td><td>$8</td></tr></table>"
    )
    assert [
        (r["name"], r["basis"], r["input"], r["output"])
        for r in prices.deepseek(BeautifulSoup(doc, "html.parser"))
    ] == [
        ("Flash", "off-peak", 1, 3),
        ("Pro", "off-peak", 2, 4),
        ("Flash", "peak", 2, 6),
        ("Pro", "peak", 4, 8),
    ]
    with pytest.raises(ValueError):
        list(prices.deepseek(BeautifulSoup(doc.replace("01:00", "01:30"), "html.parser")))


def test_qwen_tiers_and_video_resolutions_are_not_combined(rates):
    rows = rates["Alibaba Cloud"]["rates"]
    assert len({row["resolution"] for row in rows if row["basis"] == "duration"}) == 3
    text = [r for r in rows if r["basis"] in ("qwen", "qwen-thinking", "qwen-plain")]
    assert len({row["band"] for row in text}) > 1
    assert all("band" not in r for r in rows if r not in text)
    assert {"qwen-asr", "qwen-tts", "qwen-image-generation-and-editing"} <= {
        r["basis"] for r in rows
    }
    assert {r["basis"] for r in rates["DeepSeek"]["rates"]} == {"peak", "off-peak"}


def test_media_price_units_and_distinct_resolution_rows():
    html = ""
    for kind in ("qwen-asr", "qwen-asr-realtime", "qwen-tts", "qwen-tts-realtime"):
        tts = "tts" in kind
        unit = " (per 10,000 characters)" if tts else ""
        amount = "$1" if tts else "$0.003/s"
        html += (
            f'<h3 id="{kind}"></h3><h4>Singapore</h4><table><tr><th>Model ID</th>'
            f"<th>Service Deployment Scope</th><th>Input unit price{unit}</th></tr>"
            f"<tr><td>{kind}</td><td>International</td><td>{amount}</td></tr></table>"
        )
    for key, unit in [
        ("wan-t2v", "Output video resolution"),
        ("wanx-i2v", "Output video resolution"),
        ("happywan-video-generation", "Output video specifications"),
        ("qwen-image-generation-and-editing", "Output image resolution"),
    ]:
        columns = ["Model ID", "Service Deployment Scope", unit, "Output unit price"]
        if not key.startswith("wan"):
            columns.insert(3, "Input unit price")
        html += f'<h3 id="{key}"></h3><h4>Singapore</h4><table><tr>'
        html += "".join(f"<th>{name}</th>" for name in columns) + "</tr>"
        if key.startswith("qwen"):
            html += (
                "<tr><td>qwen-image</td><td>International</td><td>1K</td>"
                '<td rowspan="2">$0.02/image</td><td>$0.04/image</td></tr>'
                "<tr><td>2K</td><td>$0.09/image</td></tr>"
                "<tr><td>qwen-image</td><td>Global</td><td>1K</td>"
                "<td>$0.01/image</td><td>$0.02/image</td></tr>"
            )
        html += "</table>"
    parsed = list(prices.alibaba_media(BeautifulSoup(html, "html.parser")))
    assert [(r["resolution"], r["input"], r["output"]) for r in parsed[4:]] == [
        ("1k", 0.02, 0.04),
        ("2k", 0.02, 0.09),
    ]
    for find, new in (("/s", "/hour"), ("/image", "/pixel"), ("10,000", "1,000")):
        with pytest.raises(ValueError):
            list(prices.alibaba_media(BeautifulSoup(html.replace(find, new), "html.parser")))


def test_grok_text_rows_must_match_a_complete_first_party_tier(rates):
    today = datetime.now(UTC).date()
    vendor = "Grok API"
    raw = """
### Text API Pricing

| Model | Context | Input / 1M tokens | Cached input / 1M tokens | Output / 1M tokens |
| --- | --- | --- | --- | --- |
| grok-7 (< 200k prompt tokens) | 500k | $2.00 | $0.50 | $6.00 |
| grok-7 (≥ 200k prompt tokens) | 500k | $4.00 | $1.00 | $12.00 |

Requests are billed at the higher rate for all tokens in the request.
"""
    parsed = list(prices.grok_text(raw))
    prices.validate(vendor, dict(rates[vendor], rates=parsed), today)
    assert parsed[1]["threshold"] == 200000 and parsed[1]["cached"] == 1
    for rows in (parsed[:-1], [parsed[0], dict(parsed[1], context=1000000)]):
        with pytest.raises(ValueError):
            prices.validate(vendor, dict(rates[vendor], rates=rows), today)
    for source in (
        raw.replace("1M tokens", "1K tokens"),
        raw.replace("≥", "≤"),
        raw.replace("grok-7 (", "grok-7 (Beta) ("),
        raw.replace("$6.00", "$6.00 (list price $7)"),
    ):
        with pytest.raises(ValueError):
            list(prices.grok_text(source))
