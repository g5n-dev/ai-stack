from __future__ import annotations

import base64
import json
import logging
import re
import shutil
import subprocess
import textwrap
import xml.etree.ElementTree as ET
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

import pytest

from scripts import notify_search_engines

ROOT = Path(__file__).resolve().parents[1]
THEMES_DIR = ROOT / "blog" / "themes"


class _DummyResponse:
    def __init__(
        self,
        status_code: int = 200,
        *,
        text: str = "",
        json_data: Any = None,
    ) -> None:
        self.status_code = status_code
        self.text = text
        self._json_data = json_data

    def json(self) -> Any:
        if self._json_data is not None:
            return self._json_data
        return json.loads(self.text)


def _generate_test_rsa_pem() -> str:
    proc = subprocess.run(
        ["openssl", "genrsa", "2048"],
        capture_output=True,
        text=True,
        check=True,
        timeout=15,
    )
    return proc.stdout


def test_sitemap_fetches_remote_url_when_local_file_is_absent(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    xml_body = """<?xml version="1.0" encoding="utf-8"?>
    <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
      <url>
        <loc>https://ai-stack.site/posts/new-article/</loc>
        <lastmod>2026-12-21T12:00:00+08:00</lastmod>
      </url>
      <url>
        <loc>https://ai-stack.site/</loc>
        <lastmod>2026-12-21T12:00:00+08:00</lastmod>
      </url>
    </urlset>
    """
    requested: list[str] = []

    def fake_get(url: str, **_kwargs: Any) -> _DummyResponse:
        requested.append(url)
        return _DummyResponse(200, text=xml_body)

    monkeypatch.setattr(notify_search_engines.requests, "get", fake_get)
    notifier = notify_search_engines.SearchEngineNotifier(base_url="https://ai-stack.site/")

    entries = notifier.get_sitemap_entries("/nonexistent/blog/public/sitemap.xml")

    assert requested == ["https://ai-stack.site/sitemap.xml"]
    assert dict(entries)["https://ai-stack.site/posts/new-article/"] == datetime(
        2026, 12, 21, 4, 0, tzinfo=UTC
    )
    assert "https://ai-stack.site/" in dict(entries)


def test_sitemap_index_merges_same_origin_children_and_blocks_cross_origin(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    index_xml = """<?xml version="1.0" encoding="utf-8"?>
    <sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
      <sitemap><loc>https://ai-stack.site/sitemap-posts.xml</loc></sitemap>
      <sitemap><loc>https://evil.example/sitemap.xml</loc></sitemap>
    </sitemapindex>
    """
    child_xml = """<?xml version="1.0" encoding="utf-8"?>
    <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
      <url>
        <loc>https://ai-stack.site/posts/child-post/</loc>
        <lastmod>2026-12-21T10:00:00Z</lastmod>
      </url>
    </urlset>
    """
    requested: list[str] = []

    def fake_get(url: str, **_kwargs: Any) -> _DummyResponse:
        requested.append(url)
        if url.endswith("/sitemap.xml"):
            return _DummyResponse(200, text=index_xml)
        return _DummyResponse(200, text=child_xml)

    monkeypatch.setattr(notify_search_engines.requests, "get", fake_get)
    notifier = notify_search_engines.SearchEngineNotifier(base_url="https://ai-stack.site/")
    entries = notifier.get_sitemap_entries("/nonexistent/sitemap.xml")

    assert requested == [
        "https://ai-stack.site/sitemap.xml",
        "https://ai-stack.site/sitemap-posts.xml",
    ]
    assert [loc for loc, _ in entries] == ["https://ai-stack.site/posts/child-post/"]


@pytest.mark.skipif(shutil.which("openssl") is None, reason="OpenSSL is not installed")
def test_google_service_account_submits_gsc_sitemap_and_indexing_api(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    pem = _generate_test_rsa_pem()
    sa_json = json.dumps(
        {
            "type": "service_account",
            "client_email": "seo-bot@ai-stack-test.iam.gserviceaccount.com",
            "private_key": pem,
            "token_uri": "https://oauth2.googleapis.com/token",
        }
    )
    sa_b64 = base64.b64encode(sa_json.encode("utf-8")).decode("ascii")
    secret_token = "ya29.super-secret-oauth-token"

    post_calls: list[tuple[str, dict[str, Any]]] = []
    put_calls: list[tuple[str, dict[str, Any]]] = []

    def fake_post(url: str, **kwargs: Any) -> _DummyResponse:
        post_calls.append((url, kwargs))
        if url == "https://oauth2.googleapis.com/token":
            assert kwargs["data"]["grant_type"] == "urn:ietf:params:oauth:grant-type:jwt-bearer"
            assert kwargs["data"]["assertion"].count(".") == 2
            return _DummyResponse(200, json_data={"access_token": secret_token})
        return _DummyResponse(
            200,
            json_data={"urlNotificationMetadata": {"url": kwargs["json"]["url"]}},
        )

    def fake_put(url: str, **kwargs: Any) -> _DummyResponse:
        put_calls.append((url, kwargs))
        return _DummyResponse(204)

    monkeypatch.setattr(notify_search_engines.requests, "post", fake_post)
    monkeypatch.setattr(notify_search_engines.requests, "put", fake_put)

    notifier = notify_search_engines.SearchEngineNotifier(
        base_url="https://ai-stack.site/",
        google_service_account_json=sa_b64,
        google_search_console_site_url="sc-domain:ai-stack.site",
    )

    with caplog.at_level(logging.INFO):
        assert notifier.notify_google_sitemap() is True
        assert notifier.notify_google(["https://ai-stack.site/posts/fresh-1/"]) is True

    assert len(put_calls) == 1
    assert (
        put_calls[0][0]
        == "https://www.googleapis.com/webmasters/v3/sites/sc-domain%3Aai-stack.site/sitemaps/https%3A%2F%2Fai-stack.site%2Fsitemap.xml"
    )
    assert put_calls[0][1]["headers"]["Authorization"] == f"Bearer {secret_token}"

    indexing_calls = [c for c in post_calls if "urlNotifications:publish" in c[0]]
    assert len(indexing_calls) == 1
    assert indexing_calls[0][1]["json"] == {
        "url": "https://ai-stack.site/posts/fresh-1/",
        "type": "URL_UPDATED",
    }
    assert indexing_calls[0][1]["headers"]["Authorization"] == f"Bearer {secret_token}"

    logs = "\n".join(r.getMessage() for r in caplog.records)
    assert secret_token not in logs
    assert "PRIVATE KEY" not in logs
    assert "seo-bot@ai-stack-test" not in logs


def test_google_indexing_stops_immediately_on_429_quota_exhaustion(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = 0

    def fake_post(_url: str, **_kwargs: Any) -> _DummyResponse:
        nonlocal calls
        calls += 1
        return _DummyResponse(429, text='{"error":{"code":429}}')

    monkeypatch.setattr(notify_search_engines.requests, "post", fake_post)
    notifier = notify_search_engines.SearchEngineNotifier(
        base_url="https://ai-stack.site/",
        google_api_key="legacy-proxy-token",
        google_search_console_url="https://indexing.example/v3/publish",
    )

    result = notifier.notify_google(
        [
            "https://ai-stack.site/posts/a/",
            "https://ai-stack.site/posts/b/",
            "https://ai-stack.site/posts/c/",
        ]
    )

    assert result is False
    assert calls == 1


def test_baidu_push_filters_same_origin_posts_text_plain_and_redacts_token(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    captured: list[tuple[str, dict[str, Any]]] = []
    secret_token = "baidu-secret-token-xyz"

    def fake_post(url: str, **kwargs: Any) -> _DummyResponse:
        captured.append((url, kwargs))
        return _DummyResponse(
            200,
            json_data={"remain": 9, "success": 2, "not_same_site": [], "not_valid": []},
        )

    monkeypatch.setattr(notify_search_engines.requests, "post", fake_post)
    notifier = notify_search_engines.SearchEngineNotifier(
        base_url="https://ai-stack.site/",
        baidu_push_token=secret_token,
        baidu_max_urls=5,
    )

    with caplog.at_level(logging.INFO):
        ok = notifier.notify_baidu(
            [
                "https://ai-stack.site/posts/a/",
                "https://ai-stack.site/posts/a/",
                "https://other.example/posts/bad/",
                "https://ai-stack.site/posts/b/",
            ]
        )

    assert ok is True
    assert len(captured) == 1
    req_url, req_kwargs = captured[0]
    parsed = urlparse(req_url)
    assert parsed.scheme == "https"
    assert req_kwargs["allow_redirects"] is False
    assert parsed.netloc == "data.zz.baidu.com"
    assert parse_qs(parsed.query) == {
        "site": ["https://ai-stack.site"],
        "token": [secret_token],
    }
    assert req_kwargs["headers"]["Content-Type"] == "text/plain; charset=utf-8"
    assert req_kwargs["data"] == b"https://ai-stack.site/posts/a/\nhttps://ai-stack.site/posts/b/"

    logs = "\n".join(r.getMessage() for r in caplog.records)
    assert "accepted=2" in logs
    assert "remain=9" in logs
    assert secret_token not in logs


def test_baidu_selection_skips_stale_urls_and_exits_cleanly_when_idle(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    stale = datetime.now(UTC) - timedelta(days=5)
    monkeypatch.setenv("SITE_BASE_URL", "https://ai-stack.site/")
    monkeypatch.setenv("BAIDU_PUSH_TOKEN", "baidu-token-123")
    monkeypatch.delenv("BING_INDEXNOW_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_SERVICE_ACCOUNT_JSON", raising=False)
    monkeypatch.delenv("GOOGLE_INDEXING_API_KEY", raising=False)

    monkeypatch.setattr(
        notify_search_engines.SearchEngineNotifier,
        "get_sitemap_entries",
        lambda self, _path: [("https://ai-stack.site/posts/old/", stale)],
    )
    called = False

    def fail_if_called(*_args: Any, **_kwargs: Any) -> bool:
        nonlocal called
        called = True
        return True

    monkeypatch.setattr(notify_search_engines.SearchEngineNotifier, "notify_baidu", fail_if_called)

    with pytest.raises(SystemExit) as raised:
        notify_search_engines.main()

    assert raised.value.code == 0
    assert called is False


def test_indexnow_sends_key_location_and_accepts_http_202(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: list[tuple[str, dict[str, Any]]] = []

    def fake_post(url: str, **kwargs: Any) -> _DummyResponse:
        captured.append((url, kwargs))
        return _DummyResponse(202)

    monkeypatch.setattr(notify_search_engines.requests, "post", fake_post)
    notifier = notify_search_engines.SearchEngineNotifier(
        base_url="https://ai-stack.site/",
        bing_api_key="IndexNowKey-1234",
    )

    assert (
        notifier.notify_bing(
            [
                "https://ai-stack.site/posts/one/",
                "https://ai-stack.site/posts/one/",
                "https://elsewhere.example/posts/two/",
            ]
        )
        is True
    )
    assert len(captured) == 1
    assert captured[0][0] == "https://api.indexnow.org/indexnow"
    assert captured[0][1]["json"] == {
        "host": "ai-stack.site",
        "key": "IndexNowKey-1234",
        "keyLocation": "https://ai-stack.site/IndexNowKey-1234.txt",
        "urlList": ["https://ai-stack.site/posts/one/"],
    }


@pytest.mark.skipif(shutil.which("hugo") is None, reason="Hugo is not installed")
def test_hugo_seo_outputs_valid_robots_clean_sitemap_and_unquoted_jsonld(
    tmp_path: Path,
) -> None:
    site = tmp_path / "site"
    (site / "content/posts").mkdir(parents=True)
    (site / "content/search").mkdir(parents=True)
    (site / "content/trends").mkdir(parents=True)
    (site / "content/about").mkdir(parents=True)
    (site / "static/css").mkdir(parents=True)
    (site / "static/js").mkdir(parents=True)
    for css_name in ("tailwind.css", "style.css", "lineage.css", "search.css", "trends.css"):
        (site / "static/css" / css_name).write_text("/* fixture */", encoding="utf-8")
    for js_name in ("search.js", "trends.js"):
        (site / "static/js" / js_name).write_text("// fixture", encoding="utf-8")

    (site / "hugo.toml").write_text(
        textwrap.dedent(
            f"""\
            baseURL = "https://ai-stack.site/"
            languageCode = "zh-CN"
            title = "AI Stack"
            theme = "terminal-theme"
            themesDir = "{THEMES_DIR.as_posix()}"
            enableRobotsTXT = true

            [params]
            description = "探索 AI 技术前沿"
            author = "AI Stack"
            profile_image = "/img/profile-holo.png"
            default_og_image = "/img/profile-holo.png"

            [params.seo]
            google_site_verification = "google-verify-code"
            baidu_site_verification = "baidu-verify-code"

            [outputs]
            home = ["HTML", "RSS"]
            page = ["HTML"]
            section = ["HTML"]
            taxonomy = ["HTML"]
            term = ["HTML"]
            """
        ),
        encoding="utf-8",
    )
    (site / "content/search/_index.md").write_text(
        "---\ntitle: 搜索\nnoindex: true\nsitemap:\n  disable: true\n---\n",
        encoding="utf-8",
    )
    (site / "content/trends/_index.md").write_text(
        "---\ntitle: 趋势洞察\n---\n",
        encoding="utf-8",
    )
    (site / "content/about/index.md").write_text(
        "---\ntitle: 关于\ndate: 2026-01-24T00:00:00+08:00\n---\n关于内容。\n",
        encoding="utf-8",
    )
    (site / "content/posts/valid.md").write_text(
        textwrap.dedent(
            """\
            ---
            title: "Valid SEO Post"
            date: 2026-12-21T10:00:00+08:00
            tags: ["LLM", "SEO"]
            categories: ["AI 工程"]
            ---

            Structured content for SEO verification.
            """
        ),
        encoding="utf-8",
    )
    (site / "content/posts/dup.md").write_text(
        textwrap.dedent(
            """\
            ---
            title: "Duplicate Post"
            date: 2026-12-20T10:00:00+08:00
            lineage_noindex: true
            lineage_canonical_url: /posts/valid/
            ---

            Duplicate observation body.
            """
        ),
        encoding="utf-8",
    )

    public = site / "public"
    result = subprocess.run(
        [
            "hugo",
            "--source",
            str(site),
            "--destination",
            str(public),
            "--minify",
            "--quiet",
        ],
        check=False,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stderr

    robots = (public / "robots.txt").read_text(encoding="utf-8")
    assert "User-agent: *" in robots
    assert "Allow: /" in robots
    assert "Sitemap: https://ai-stack.site/sitemap.xml" in robots

    sitemap_root = ET.parse(public / "sitemap.xml").getroot()
    ns = {"ns": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    sitemap_urls = {
        el.findtext("ns:loc", "", ns): el.findtext("ns:lastmod", "", ns)
        for el in sitemap_root.findall(".//ns:url", ns)
    }
    assert "https://ai-stack.site/posts/valid/" in sitemap_urls
    assert "https://ai-stack.site/posts/dup/" not in sitemap_urls
    assert "https://ai-stack.site/search/" not in sitemap_urls
    assert sitemap_urls["https://ai-stack.site/trends/"] != ""

    for rel, expected_types in (
        ("index.html", ["WebSite"]),
        ("posts/valid/index.html", ["BlogPosting", "BreadcrumbList"]),
        ("posts/index.html", ["BreadcrumbList"]),
        ("trends/index.html", ["CollectionPage", "BreadcrumbList"]),
    ):
        html = (public / rel).read_text(encoding="utf-8")
        blocks = [
            json.loads(match.group(1))
            for match in re.finditer(
                r"<script[^>]*ld\+json[^>]*>(.*?)</script>",
                html,
                re.S,
            )
        ]
        assert all(isinstance(block, dict) for block in blocks), rel
        assert [block["@type"] for block in blocks] == expected_types
        if rel == "index.html":
            assert blocks[0]["publisher"]["@type"] == "Organization"
        if rel == "posts/valid/index.html":
            assert set(blocks[0]["keywords"].split(", ")) == {"LLM", "SEO"}

    post_html = (public / "posts/valid/index.html").read_text(encoding="utf-8")
    assert "google-verify-code" in post_html
    assert "baidu-verify-code" in post_html
    assert "application/rss+xml" in post_html
    assert "og:locale" in post_html
    assert "article:published_time" in post_html
    from bs4 import BeautifulSoup

    post_soup = BeautifulSoup(post_html, "html.parser")
    keywords_meta = post_soup.select_one('meta[name="keywords"]')
    assert keywords_meta is not None
    assert {part.strip() for part in str(keywords_meta["content"]).split(",")} == {"LLM", "SEO"}

    search_html = (public / "search/index.html").read_text(encoding="utf-8")
    assert "noindex, follow" in search_html

    not_found_html = (public / "404.html").read_text(encoding="utf-8")
    assert "noindex, nofollow" in not_found_html


def test_canonical_candidates_before_quota_and_stale_cutoff() -> None:
    now = datetime(2026, 12, 29, tzinfo=UTC)
    entries = [
        ("https://another.example/posts/foreign/", now),
        ("https://ai-stack.site/posts/latest/", now),
        ("https://ai-stack.site/posts/latest/", now),
        ("https://ai-stack.site/posts/earlier/", now - timedelta(hours=1)),
        ("https://ai-stack.site/posts/old/", now - timedelta(days=2)),
    ]
    assert notify_search_engines.select_urls(
        entries,
        "https://ai-stack.site/",
        include_prefixes=["/posts/"],
        exclude_prefixes=[],
        window=timedelta(hours=2),
        fallback_when_empty=False,
        max_urls=2,
        now=now,
    ) == ["https://ai-stack.site/posts/latest/", "https://ai-stack.site/posts/earlier/"]


def test_baidu_requires_positive_receipt(monkeypatch: pytest.MonkeyPatch) -> None:
    notifier = notify_search_engines.SearchEngineNotifier(
        "https://ai-stack.site/", baidu_push_token="fixture"
    )
    for body in ({"error": 1}, {"success": 0}, {"success": True}, {"success": 12}, {}):
        response = _DummyResponse(200, json_data=body)
        monkeypatch.setattr(
            notify_search_engines.requests, "post", lambda *a, response=response, **k: response
        )
        assert not notifier.notify_baidu(["https://ai-stack.site/posts/example/"])
