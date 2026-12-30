from __future__ import annotations

import re
import shutil
import subprocess
import textwrap
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
LAYOUT_ROOT = ROOT / "blog/themes/terminal-theme/layouts"
PAGE_TEMPLATES = (
    LAYOUT_ROOT / "404.html",
    LAYOUT_ROOT / "index.html",
    LAYOUT_ROOT / "_default/archive.html",
    LAYOUT_ROOT / "_default/list.html",
    LAYOUT_ROOT / "_default/single.html",
    LAYOUT_ROOT / "_default/terms.html",
    LAYOUT_ROOT / "about/single.html",
    LAYOUT_ROOT / "search/list.html",
    LAYOUT_ROOT / "scenarios/list.html",
    LAYOUT_ROOT / "scenarios/single.html",
)


def _template_text() -> str:
    return "\n".join(path.read_text(encoding="utf-8") for path in PAGE_TEMPLATES)


def test_all_page_templates_share_the_strict_local_head() -> None:
    head = (LAYOUT_ROOT / "partials/site-head.html").read_text(encoding="utf-8")

    assert "default-src 'self'" in head
    assert "script-src 'self'" in head
    assert "object-src 'none'" in head
    assert "base-uri 'none'" in head
    assert '"css/tailwind.css" | relURL' in head
    assert '"css/style.css" | relURL' in head
    assert 'md5 (readFile "static/css/tailwind.css")' in head
    assert 'md5 (readFile "static/css/style.css")' in head
    assert 'printf "%s?v=%s" ("css/tailwind.css" | relURL)' in head
    assert 'printf "%s?v=%s" ("css/style.css" | relURL)' in head
    for template in PAGE_TEMPLATES:
        source = template.read_text(encoding="utf-8")
        if template.name == "terms.html" and 'partial "compact-taxonomy.html"' in source:
            source = (LAYOUT_ROOT / "partials/compact-taxonomy.html").read_text(
                encoding="utf-8"
            )
        assert 'partial "site-head.html"' in source, template


def test_templates_do_not_depend_on_remote_or_inline_executable_scripts() -> None:
    templates = _template_text()

    assert "cdn.tailwindcss.com" not in templates
    assert "fonts.googleapis.com" not in templates
    assert "fonts.gstatic.com" not in templates
    assert not re.search(r'<script[^>]+src=["\']https?://', templates, re.IGNORECASE)
    assert not re.search(
        r"<script(?![^>]*type=\"application/ld\+json\")(?![^>]*\bsrc=)[^>]*>",
        templates,
        re.IGNORECASE,
    )


def test_article_related_posts_use_the_offline_index_without_site_scan() -> None:
    template = (LAYOUT_ROOT / "_default/single.html").read_text(encoding="utf-8")

    assert ".Site.Data.related.index.by_route" in template
    assert ".Site.Data.related.index.by_id" in template
    assert 'data-related-source="offline-index"' in template
    assert ".Site.RegularPages" not in template


def test_templates_have_no_unsafe_casts_or_hard_coded_trust_claims() -> None:
    templates = _template_text()

    assert "safeHTML" not in templates
    assert "INTEGRITY_VERIFIED" not in templates
    assert "99.9%" not in templates
    assert "CITATION_GRAPH: LINKED" not in templates


def test_visible_build_identifiers_use_the_content_clock_not_wall_time() -> None:
    index = (LAYOUT_ROOT / "index.html").read_text(encoding="utf-8")
    about = (LAYOUT_ROOT / "about/single.html").read_text(encoding="utf-8")

    assert "$latestPost.Date" in index
    assert ".Site.Data.related.index.data_as_of" not in index
    assert ".Site.Data.related.index.data_as_of | time.AsTime" in about
    for template in (index, about):
        assert "now." not in template

    assert '$buildTime.Format "15:04:05"' in index
    assert '$buildTime.Format "20060102-150405"' in about
    assert "$buildTime.Year" in about


def test_graph_template_uses_the_self_hosted_progressive_runtime() -> None:
    template = (LAYOUT_ROOT / "scenarios/list.html").read_text(encoding="utf-8")

    assert "GRAPH_UI_PENDING_INTEGRATION" not in template
    assert 'id="graph-workbench"' in template
    assert "cytoscape-3.34.0.min.js" in template
    assert "dagre-0.8.5.min.js" not in template
    assert "cytoscape-dagre.js" not in template
    assert "cytoscape-graph-engine.js" in template
    assert "cytoscape-graph-renderer.js" in template
    assert "graph-workbench.js" in template
    assert "data-parser-worker.js" in template
    assert 'partial "site-head.html"' in template
    assert "https://unpkg.com" not in template
    assert "cdn.tailwindcss.com" not in template


def test_article_template_exposes_lazy_lineage_without_root_path_assumptions() -> None:
    template = (LAYOUT_ROOT / "_default/single.html").read_text(encoding="utf-8")

    assert '.Params.lineage_canonical_url' in template
    assert 'content="noindex, follow"' in template
    assert 'data-lineage-card' in template
    assert 'data-observation-id="{{ .Params.observation_id }}"' in template
    assert '"data/lineage/index.json" | relURL' in template
    assert '("css/lineage.css" | relURL)' in template
    assert '("js/lineage.js" | relURL)' in template
    assert 'href="/"' not in template
    assert 'href="/posts/"' not in template


@pytest.mark.skipif(shutil.which("hugo") is None, reason="Hugo is not installed")
def test_lineage_duplicate_renders_canonical_noindex_and_subpath_assets(tmp_path: Path) -> None:
    site = tmp_path / "site"
    (site / "content/posts").mkdir(parents=True)
    themes_dir = ROOT / "blog/themes"
    (site / "hugo.toml").write_text(
        textwrap.dedent(
            f"""\
            baseURL = "https://fixture.example/archive/"
            languageCode = "zh-CN"
            title = "Lineage Fixture"
            theme = "terminal-theme"
            themesDir = "{themes_dir.as_posix()}"
            disableKinds = ["home", "taxonomy", "term", "RSS", "sitemap", "robotsTXT", "404"]

            [params]
            description = "fixture"
            profile_image = "/img/profile-holo.png"
            """
        ),
        encoding="utf-8",
    )
    observation_id = "obs_" + "a" * 64
    (site / "content/posts/reprint.md").write_text(
        textwrap.dedent(
            f"""\
            ---
            title: Reprint
            date: 2026-07-20T00:00:00+00:00
            observation_id: {observation_id}
            lineage_noindex: true
            lineage_canonical_url: /posts/original/
            ---

            Source-backed body.
            """
        ),
        encoding="utf-8",
    )
    result = subprocess.run(
        ["hugo", "--source", str(site), "--destination", str(site / "public"), "--quiet"],
        check=False,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stderr
    soup = BeautifulSoup(
        (site / "public/posts/reprint/index.html").read_text(encoding="utf-8"),
        "html.parser",
    )
    assert soup.select_one('link[rel="canonical"]')["href"] == "https://fixture.example/archive/posts/original/"
    assert soup.select_one('meta[name="robots"]')["content"] == "noindex, follow"
    assert soup.body["data-pagefind-ignore"] == "all"
    card = soup.select_one("[data-lineage-card]")
    assert card["data-observation-id"] == observation_id
    assert card["data-index-url"] == "/archive/data/lineage/index.json"
    lineage_href = soup.select_one('link[href^="/archive/css/lineage.css?v="]')
    assert lineage_href is not None
    assert re.fullmatch(r"/archive/css/lineage\.css\?v=[0-9a-f]{32}", lineage_href["href"])
    assert soup.select_one('script[src="/archive/js/lineage.js"]') is not None


def test_search_actions_keep_mobile_touch_targets_at_least_44px() -> None:
    template = (LAYOUT_ROOT / "search/list.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(template, "html.parser")

    actions = soup.select("#search-form button")
    assert [action["type"] for action in actions] == ["button", "submit", "reset"]
    assert actions[0]["aria-controls"] == "search-additional"
    for action in actions:
        assert "min-h-[44px]" in action.get("class", [])


@pytest.mark.skipif(shutil.which("hugo") is None, reason="Hugo is not installed")
def test_single_page_resolves_related_entries_by_stable_id_in_constant_lookup(
    tmp_path: Path,
) -> None:
    site = tmp_path / "site"
    (site / "content/posts").mkdir(parents=True)
    (site / "data/related").mkdir(parents=True)
    themes_dir = ROOT / "blog/themes"
    (site / "hugo.toml").write_text(
        textwrap.dedent(
            f"""\
            baseURL = "https://fixture.example/"
            languageCode = "zh-CN"
            title = "Template Fixture"
            theme = "terminal-theme"
            themesDir = "{themes_dir.as_posix()}"
            disableKinds = ["home", "taxonomy", "term", "RSS", "sitemap", "robotsTXT", "404"]

            [params]
            description = "fixture"
            profile_image = "/img/profile-holo.png"
            """
        ),
        encoding="utf-8",
    )
    (site / "content/posts/alpha.md").write_text(
        textwrap.dedent(
            """\
            ---
            title: Alpha
            date: 2026-07-13T00:00:00+00:00
            event_id: event-alpha
            tags: [agent]
            ---

            Alpha body.
            """
        ),
        encoding="utf-8",
    )
    (site / "content/posts/beta.md").write_text(
        textwrap.dedent(
            """\
            ---
            title: Beta
            date: 2026-07-12T00:00:00+00:00
            tags: [agent]
            ---

            Beta body.
            """
        ),
        encoding="utf-8",
    )
    (site / "data/related/index.json").write_text(
        """{
          "schema_version": "related_index_v1",
          "by_id": {"event-alpha": "/canonical/alpha/"},
          "by_route": {
            "/canonical/alpha/": [{
              "id": "event-beta",
              "route": "/posts/beta/",
              "title": "Beta",
              "published_at": "2026-07-12T00:00:00Z",
              "shared_tags": ["agent"],
              "shared_tag_count": 1
            }]
          }
        }\n""",
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            "hugo",
            "--source",
            str(site),
            "--destination",
            str(site / "public"),
            "--quiet",
        ],
        check=False,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stderr

    html = (site / "public/posts/alpha/index.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    related = soup.select_one('[data-related-source="offline-index"]')
    assert related is not None
    link = related.select_one('a[href="/posts/beta/"]')
    assert link is not None
    assert "Beta" in link.get_text(" ", strip=True)
    assert len(soup.select("main h1")) == 1
    assert soup.select_one('meta[http-equiv="Content-Security-Policy"]') is not None
    tailwind_href = soup.select_one('link[href^="/css/tailwind.css?v="]')
    assert tailwind_href is not None
    assert re.fullmatch(r"/css/tailwind\.css\?v=[0-9a-f]{32}", tailwind_href["href"])


@pytest.mark.skipif(shutil.which("hugo") is None, reason="Hugo is not installed")
def test_article_links_resolve_taxonomy_routes_and_deepwiki_origin_relatives(
    tmp_path: Path,
) -> None:
    site = tmp_path / "site"
    (site / "content/posts").mkdir(parents=True)
    themes_dir = ROOT / "blog/themes"
    (site / "hugo.toml").write_text(
        textwrap.dedent(
            f"""\
            baseURL = "https://fixture.example/"
            languageCode = "zh-CN"
            title = "Link Fixture"
            theme = "terminal-theme"
            themesDir = "{themes_dir.as_posix()}"
            disableKinds = ["home", "RSS", "sitemap", "robotsTXT", "404"]

            [params]
            description = "fixture"
            profile_image = "/img/profile-holo.png"

            [taxonomies]
            tag = "tags"
            scenario = "scenarios"
            """
        ),
        encoding="utf-8",
    )
    (site / "content/posts/alpha.md").write_text(
        textwrap.dedent(
            """\
            ---
            title: Alpha
            date: 2026-07-13T00:00:00+00:00
            source: github_trending
            external_url: https://github.com/Owner/Repo
            tags: [blogs_podcasts, CI/CD, "AIE World's Fair"]
            scenarios: [AI/ML项目]
            ---

            [blogs_podcasts](/tags/blogs-podcasts/)
            [AIE World's Fair](/tags/aie-world-s-fair/)
            [AI/ML项目](/scenarios/ai-ml%E9%A1%B9%E7%9B%AE/)
            [DeepWiki chapter](/Owner/Repo/2-system-architecture)
            [Escaped DeepWiki](/Owner/Repo/3-system-\\(safe\\))
            [GitHub repository path](/Owner/Repo/blob/main/README.md)
            [Real local route](/about/)
            [Unknown taxonomy label](/tags/blogs-podcasts/)
            [Owner mismatch](/Other/Repo/2-system-architecture)
            [Encoded traversal](/Owner/Repo/%2e%2e/private)
            """
        ),
        encoding="utf-8",
    )
    (site / "content/posts/beta.md").write_text(
        textwrap.dedent(
            """\
            ---
            title: Beta
            date: 2026-07-12T00:00:00+00:00
            source: github_trending
            external_url: https://github.com/Owner/Repo?unexpected=query
            content_mode: source_brief
            ---

            DeepWiki

            [Invalid source URL](/Owner/Repo/3-deployment)

            > result = TOOL_HANDLERS[tool_name](event)

            [documentation](guide)
            """
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            "hugo",
            "--source",
            str(site),
            "--destination",
            str(site / "public"),
            "--quiet",
        ],
        check=False,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stderr

    html = (site / "public/posts/alpha/index.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    hrefs: dict[str, set[str | None]] = {}
    for link in soup.select("a[href]"):
        hrefs.setdefault(link.get_text(" ", strip=True), set()).add(link.get("href"))

    assert hrefs["blogs_podcasts"] == {"/tags/blogs_podcasts/"}
    assert hrefs["AIE World’s Fair"] == {"/tags/aie-worlds-fair/"}
    assert hrefs["AI/ML项目"] == {"/scenarios/ai/ml%E9%A1%B9%E7%9B%AE/"}
    assert hrefs["DeepWiki chapter"] == ({"https://deepwiki.com/Owner/Repo/2-system-architecture"})
    assert hrefs["Escaped DeepWiki"] == ({"https://deepwiki.com/Owner/Repo/3-system-%28safe%29"})
    assert hrefs["GitHub repository path"] == {"/Owner/Repo/blob/main/README.md"}
    assert hrefs["Real local route"] == {"/about/"}
    assert hrefs["CI/CD"] == {"/tags/ci/cd/"}
    assert hrefs["Unknown taxonomy label"] == {"/tags/blogs-podcasts/"}
    assert hrefs["Owner mismatch"] == {"/Other/Repo/2-system-architecture"}
    assert hrefs["Encoded traversal"] == {"/Owner/Repo/%2e%2e/private"}

    beta = BeautifulSoup(
        (site / "public/posts/beta/index.html").read_text(encoding="utf-8"),
        "html.parser",
    )
    invalid_source_link = beta.find("a", string="Invalid source URL")
    assert invalid_source_link is not None
    assert invalid_source_link.get("href") == "/Owner/Repo/3-deployment"
    assert "TOOL_HANDLERS[tool_name](event)" in beta.get_text()
    assert not beta.select('a[href="event"]')
    assert beta.select_one('a[href="guide"]')


@pytest.mark.skipif(shutil.which("hugo") is None, reason="Hugo is not installed")
def test_rendered_core_pages_have_basic_keyboard_accessibility(tmp_path: Path) -> None:
    public = tmp_path / "public"
    result = subprocess.run(
        [
            "hugo",
            "--source",
            str(ROOT / "blog"),
            "--destination",
            str(public),
            "--quiet",
        ],
        check=False,
        capture_output=True,
        text=True,
        timeout=600,
    )
    assert result.returncode == 0, result.stderr

    for relative in (
        "index.html",
        "404.html",
        "posts/index.html",
        "about/index.html",
        "scenarios/index.html",
    ):
        document = public / relative
        assert document.is_file(), document
        soup = BeautifulSoup(document.read_text(encoding="utf-8"), "html.parser")
        assert soup.select_one("main") is not None, relative
        assert soup.select_one("h1") is not None, relative
        assert not soup.select('[tabindex]:not([tabindex="0"]):not([tabindex="-1"])'), relative
        for control in soup.select("a[href], button, input"):
            accessible_name = control.get("aria-label") or control.get_text(" ", strip=True)
            if control.name == "input":
                accessible_name = accessible_name or control.get("placeholder")
            assert accessible_name, f"{relative}: unnamed {control}"
