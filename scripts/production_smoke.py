#!/usr/bin/env python3
"""对 GitHub Pages 生产站执行缓存收敛后的全链路烟测。"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import deque
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from html.parser import HTMLParser
from threading import Lock


class ProductionSmokeError(RuntimeError):
    """线上发布未满足完整性契约。"""


RETRY_DELAYS_SECONDS = (5, 10, 20, 30, 45, 60)
_FULL_SHA = re.compile(r"[0-9a-f]{40}\Z")
_DIGEST = re.compile(r"[0-9a-f]{64}\Z")
_RELEASE_ID = re.compile(r"r-[0-9a-f]{24}\Z")
_CANONICAL_UTC = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z\Z")
_MARKER_FIELDS = frozenset(
    {
        "schema_version",
        "release_id",
        "exact_sha",
        "quality_hash",
        "lineage_hash",
        "graph_hash",
        "trends_hash",
        "generated_at",
        "lineage_mode",
    }
)
_MAX_RESPONSE_BYTES = 20 * 1024 * 1024
_DEGRADED_MARKERS = (
    "data-degraded",
    "degraded-placeholder",
    "暂无数据",
    "数据加载失败",
    "加载失败",
    "GRAPH_UI_PENDING",
)


def _canonical_bytes(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


class _TrendHeader(HTMLParser):
    """Verify the dashboard seen without JavaScript against the live chart data."""

    def __init__(self) -> None:
        super().__init__()
        self.values: dict[str, str | None] = {}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        fields = dict(attrs)
        identifier = fields.get("id")
        if tag == "main" and identifier == "trend-workbench":
            self.values["snapshot"] = fields.get("data-snapshot-sha256")
        if tag == "time" and identifier in {"trend-refresh-as-of", "trend-data-as-of"}:
            self.values[str(identifier)] = fields.get("datetime")


class _Links(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.stylesheets: set[str] = set()
        self.scripts: set[str] = set()
        self.articles: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        candidate = values.get("src") if tag == "script" else values.get("href")
        if not candidate:
            return
        path = urllib.parse.urlsplit(candidate).path.casefold()
        if tag == "link" and path.endswith(".css"):
            self.stylesheets.add(candidate)
        if tag == "script" and path.endswith(".js"):
            self.scripts.add(candidate)
        if path.startswith("/posts/") or "/posts/" in path:
            self.articles.add(candidate)


def _default_fetch(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json,text/html,*/*;q=0.5",
            "Cache-Control": "no-cache",
            "Pragma": "no-cache",
            "User-Agent": "ai-stack-production-smoke/1",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            if response.status != 200:
                raise ProductionSmokeError("production response status is not 200")
            body = response.read(_MAX_RESPONSE_BYTES + 1)
    except (OSError, urllib.error.URLError) as exc:
        raise ProductionSmokeError("production endpoint is unavailable") from exc
    if len(body) > _MAX_RESPONSE_BYTES:
        raise ProductionSmokeError("production response exceeds size limit")
    return body


def _cache_url(base_url: str, path: str, token: str) -> str:
    absolute = urllib.parse.urljoin(base_url, path)
    parts = urllib.parse.urlsplit(absolute)
    base_parts = urllib.parse.urlsplit(base_url)
    if parts.scheme != "https" or parts.netloc != base_parts.netloc:
        raise ProductionSmokeError("cross-origin production reference is forbidden")
    # urllib.request requires an ASCII request target. Hugo keeps Unicode slugs
    # readable in lineage JSON, so encode only non-ASCII/path-unsafe bytes while
    # preserving existing percent escapes instead of turning ``%E4`` into
    # ``%25E4``.
    path = re.sub(r"%(?![0-9A-Fa-f]{2})", "%25", parts.path or "/")
    encoded_path = urllib.parse.quote(
        path,
        safe="/%:@!$&'()*+,;=-._~",
    )
    query = urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
    query.append(("__ai_stack_release", token))
    return urllib.parse.urlunsplit(
        (parts.scheme, parts.netloc, encoded_path, urllib.parse.urlencode(query), "")
    )


def _fetch_path(
    base_url: str,
    path: str,
    token: str,
    fetch: Callable[[str], bytes],
) -> bytes:
    return fetch(_cache_url(base_url, path, token))


def delivery_digests(path: str) -> dict[str, str]:
    """Use the manifest from this run's build, never a list supplied by the CDN."""
    if __package__:
        from .release_guard import ReleaseValidationError, _load_public_tree_manifest
    else:
        from release_guard import ReleaseValidationError, _load_public_tree_manifest
    try:
        manifest = _load_public_tree_manifest(path)
    except ReleaseValidationError as exc:
        raise ProductionSmokeError("invalid release proof") from exc
    return {entry["path"]: entry["sha256"] for entry in manifest["files"]}


def _artifact_path(url: str) -> str:
    path = urllib.parse.unquote(urllib.parse.urlsplit(url).path).removeprefix("/")
    return path + "index.html" if not path or path.endswith("/") else path


def _feed_articles(body: bytes, base_url: str, token: str) -> list[str]:
    """The build's RSS is ordered by date, independently of home page curation."""
    try:
        items = ET.fromstring(body).findall("./channel/item")[:3]
        paths = []
        for item in items:
            link = _cache_url(base_url, (item.findtext("link") or "").strip(), token)
            path = urllib.parse.urlsplit(link).path
            if not re.fullmatch(r"/posts/[^/]+/", urllib.parse.unquote(path)):
                raise ProductionSmokeError("invalid production feed article")
            paths.append(path)
    except (ET.ParseError, ValueError) as exc:
        raise ProductionSmokeError("invalid production feed") from exc
    if not paths or len(set(paths)) != len(paths):
        raise ProductionSmokeError("empty or duplicate production feed entries")
    return paths


def _json_object(body: bytes) -> dict[str, object]:
    try:
        value = json.loads(body)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ProductionSmokeError("production JSON is invalid") from exc
    if not isinstance(value, dict):
        raise ProductionSmokeError("production JSON object required")
    return value


def _canonical_clock(value: object, *, field: str) -> str:
    if not isinstance(value, str) or not _CANONICAL_UTC.fullmatch(value):
        raise ProductionSmokeError(f"production {field} clock is invalid")
    try:
        datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError as exc:
        raise ProductionSmokeError(f"production {field} clock is invalid") from exc
    return value


def _release_clocks(
    marker: Mapping[str, object],
    indexes: Mapping[str, Mapping[str, object]],
) -> dict[str, str]:
    trends = indexes.get("stack-trends")
    if trends is None:
        raise ProductionSmokeError("production event clock is unavailable")
    generated_at = _canonical_clock(
        trends.get("generated_at"),
        field="trend generated_at",
    )
    data_as_of = _canonical_clock(
        trends.get("data_as_of"),
        field="trend data_as_of",
    )
    marker_data_as_of = _canonical_clock(
        marker.get("generated_at"),
        field="marker generated_at",
    )
    if generated_at != data_as_of or data_as_of != marker_data_as_of:
        raise ProductionSmokeError("production event clock mismatch")

    if marker.get("lineage_hash") == "unavailable":
        refresh_as_of = data_as_of
        refresh_clock_source = "legacy_trend"
    else:
        lineage = indexes.get("lineage")
        if lineage is None:
            raise ProductionSmokeError("production refresh clock is unavailable")
        refresh_as_of = _canonical_clock(
            lineage.get("generated_at"),
            field="lineage generated_at",
        )
        refresh_clock_source = "lineage"
    if "refresh_as_of" in trends and (
        refresh_clock_source != "lineage"
        or trends.get("refresh_as_of") != refresh_as_of
        or data_as_of > refresh_as_of
    ):
        raise ProductionSmokeError("production trend refresh clock mismatch")
    return {
        "refresh_as_of": refresh_as_of,
        "refresh_clock_source": refresh_clock_source,
        "data_as_of": data_as_of,
    }


def _declared_index_tree_hash(
    index_body: bytes,
    index: Mapping[str, object],
    *,
    product: str,
) -> str:
    records: dict[str, str] = {}
    for relative, expected in _references(index):
        if (
            relative == "index.json"
            or not isinstance(expected, str)
            or not _DIGEST.fullmatch(expected)
        ):
            raise ProductionSmokeError(
                f"production {product} index tree is not directly hash-bound"
            )
        previous = records.get(relative)
        if previous is not None and previous != expected:
            raise ProductionSmokeError(
                f"production {product} index has conflicting hashes"
            )
        records[relative] = expected
    if not records:
        raise ProductionSmokeError(f"production {product} index has no hash-bound shard")
    records["index.json"] = hashlib.sha256(index_body).hexdigest()
    return hashlib.sha256(_canonical_bytes(sorted(records.items()))).hexdigest()


def validate_release_marker_payload(
    marker: Mapping[str, object],
    *,
    expected_sha: str | None = None,
    expected_release_id: str | None = None,
) -> dict[str, object]:
    """严格验证远端 marker 的字段、摘要格式与确定性 release_id。"""

    if frozenset(marker) != _MARKER_FIELDS:
        raise ProductionSmokeError("production release marker fields do not match schema")
    exact_sha = marker.get("exact_sha")
    release_id = marker.get("release_id")
    if marker.get("schema_version") != "ai_stack_release_v1":
        raise ProductionSmokeError("production release marker schema is invalid")
    if not isinstance(exact_sha, str) or not _FULL_SHA.fullmatch(exact_sha):
        raise ProductionSmokeError("production release marker SHA is invalid")
    if expected_sha is not None and exact_sha != expected_sha:
        raise ProductionSmokeError("production release marker SHA mismatch")
    for field in ("quality_hash", "graph_hash", "trends_hash"):
        value = marker.get(field)
        if not isinstance(value, str) or not _DIGEST.fullmatch(value):
            raise ProductionSmokeError("production release marker hash is invalid")
    lineage_hash = marker.get("lineage_hash")
    lineage_mode = marker.get("lineage_mode")
    if not isinstance(lineage_mode, str) or not lineage_mode:
        raise ProductionSmokeError("production release marker lineage mode is invalid")
    if lineage_hash == "unavailable":
        if lineage_mode != "unavailable":
            raise ProductionSmokeError("production release marker lineage state is invalid")
    elif not isinstance(lineage_hash, str) or not _DIGEST.fullmatch(lineage_hash):
        raise ProductionSmokeError("production release marker hash is invalid")
    try:
        _canonical_clock(
            marker.get("generated_at"),
            field="release marker timestamp",
        )
    except ProductionSmokeError as exc:
        raise ProductionSmokeError("production release marker timestamp is invalid") from exc
    identity = {
        key: marker[key]
        for key in sorted(_MARKER_FIELDS - {"release_id", "generated_at"})
    }
    computed = "r-" + hashlib.sha256(_canonical_bytes(identity)).hexdigest()[:24]
    if (
        not isinstance(release_id, str)
        or not _RELEASE_ID.fullmatch(release_id)
        or not hmac.compare_digest(release_id, computed)
        or (expected_release_id is not None and release_id != expected_release_id)
    ):
        raise ProductionSmokeError("production release marker identity is invalid")
    return dict(marker)


def _safe_reference(value: str) -> str:
    path = urllib.parse.urlsplit(value).path
    if (
        not path
        or path.startswith("/")
        or "\\" in path
        or any(part in {"", ".", ".."} for part in path.split("/"))
        or not path.casefold().endswith(".json")
    ):
        raise ProductionSmokeError("unsafe production asset reference")
    return path


def _references(value: object) -> list[tuple[str, str | None]]:
    found: list[tuple[str, str | None]] = []
    if isinstance(value, Mapping):
        raw_path = value.get("path")
        raw_digest = value.get("sha256")
        if isinstance(raw_path, str) and raw_path.casefold().endswith(".json"):
            digest = raw_digest.removeprefix("sha256:") if isinstance(raw_digest, str) else None
            found.append((_safe_reference(raw_path), digest))
        for key, child in value.items():
            if key not in {"path", "sha256"}:
                found.extend(_references(child))
    elif isinstance(value, list):
        for child in value:
            found.extend(_references(child))
    elif isinstance(value, str) and value.casefold().endswith(".json"):
        found.append((_safe_reference(value), None))
    return found


def _remote_product_tree(
    base_url: str,
    product: str,
    token: str,
    fetch: Callable[[str], bytes],
) -> tuple[str, dict[str, dict[str, object]]]:
    pending: deque[tuple[str, str | None]] = deque([("index.json", None)])
    records: dict[str, str] = {}
    payloads: dict[str, dict[str, object]] = {}

    def read(relative: str) -> bytes:
        return _fetch_path(base_url, f"/data/{product}/{relative}", token, fetch)

    # Four independent reads bound both CDN load and buffered response
    # memory. Keep discovery, digest checks and traversal on one thread.
    with ThreadPoolExecutor(max_workers=4) as pool:
        while pending:
            batch = [pending.popleft() for _ in range(min(4, len(pending)))]
            paths = dict.fromkeys(path for path, _ in batch if path not in records)
            if len(records) + len(paths) > 10_000:
                raise ProductionSmokeError("production shard count limit exceeded")
            downloads = {path: pool.submit(read, path) for path in paths}
            for relative, expected in batch:
                if relative in records:
                    if expected and records[relative] != expected:
                        raise ProductionSmokeError("conflicting production shard hash")
                    continue
                body = downloads[relative].result()
                digest = hashlib.sha256(body).hexdigest()
                if expected is not None and (
                    not _DIGEST.fullmatch(expected) or digest != expected
                ):
                    raise ProductionSmokeError("production shard hash mismatch")
                payload = _json_object(body)
                records[relative] = digest
                payloads[relative] = payload
                pending.extend(_references(payload))
    return hashlib.sha256(_canonical_bytes(sorted(records.items()))).hexdigest(), payloads


def _remote_product_hash(
    base_url: str,
    product: str,
    token: str,
    fetch: Callable[[str], bytes],
) -> str:
    return _remote_product_tree(base_url, product, token, fetch)[0]


def _validate_quality_payload(body: bytes) -> dict[str, object]:
    quality = _json_object(body)
    for field in ("active_count", "verified_provenance_count"):
        value = quality.get(field)
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ProductionSmokeError(
                "production quality active/verified counts must be non-empty"
            )
    return quality


def _first_internal_article(value: object) -> str | None:
    if isinstance(value, Mapping):
        for key in ("article_url", "representative_article_url"):
            candidate = value.get(key)
            if isinstance(candidate, str):
                path = urllib.parse.urlsplit(candidate).path
                if path.startswith("/posts/") and path != "/posts/":
                    return candidate
        for child in value.values():
            found = _first_internal_article(child)
            if found is not None:
                return found
    elif isinstance(value, list):
        for child in value:
            found = _first_internal_article(child)
            if found is not None:
                return found
    return None


def _verify_trend_board(
    page: _TrendHeader, payloads: Mapping[str, Mapping[str, object]]
) -> None:
    index = payloads["index.json"]
    if "refresh_as_of" not in index:
        return  # Historical releases had only the event clock.
    windows = index.get("windows")
    if not isinstance(windows, dict) or set(windows) != {"24h", "7d", "30d"}:
        raise ProductionSmokeError("production trend windows are incomplete")
    for name, ref in windows.items():
        if not isinstance(ref, dict) or not isinstance(ref.get("path"), str):
            raise ProductionSmokeError("production trend window reference is invalid")
        window = payloads.get(ref["path"], {})
        basis = window.get("basis")
        if (
            window.get("window") != name
            or window.get("data_as_of") != index.get("data_as_of")
            or not isinstance(basis, dict)
            or basis.get("as_of") != index["refresh_as_of"]
        ):
            raise ProductionSmokeError("production trend window clock mismatch")
    for path, data in payloads.items():
        if data.get("schema_version") == "stack_keyword_history_v1":
            if data.get("as_of") != index["refresh_as_of"]:
                raise ProductionSmokeError(f"production trend history clock mismatch: {path}")
    if page.values != {
        "snapshot": windows["30d"].get("sha256"),
        "trend-refresh-as-of": index["refresh_as_of"],
        "trend-data-as-of": index.get("data_as_of"),
    }:
        raise ProductionSmokeError("production trend dashboard does not match the windows")


def _validate_product_tree(
    product: str,
    payloads: Mapping[str, Mapping[str, object]],
) -> str | None:
    shards = {path: value for path, value in payloads.items() if path != "index.json"}
    if not shards or not any(bool(value) for value in shards.values()):
        raise ProductionSmokeError(f"production {product} requires a real shard")
    if product != "lineage":
        return None
    routes = [
        value
        for path, value in shards.items()
        if path.startswith("routes/") and isinstance(value.get("routes"), list)
        and bool(value["routes"])
    ]
    if not routes:
        raise ProductionSmokeError("production lineage requires a non-empty route shard")
    clusters = [
        value
        for path, value in shards.items()
        if path.startswith("clusters/") and isinstance(value.get("clusters"), list)
        and bool(value["clusters"])
    ]
    if not clusters:
        raise ProductionSmokeError("production lineage requires a non-empty cluster shard")
    article = _first_internal_article(clusters)
    if article is None:
        raise ProductionSmokeError("production lineage requires an internal article")
    return article


def verify_production_sample(
    base_url: str,
    marker: Mapping[str, object],
    *,
    fetch: Callable[[str], bytes] = _default_fetch,
    token: str | None = None,
) -> dict[str, object]:
    """供小时监控复用的轻量远端抽查：quality、各 index 与一个分片。"""

    checked = validate_release_marker_payload(marker)
    cache_token = token or str(checked["release_id"])
    quality = _fetch_path(base_url, "/data/content-quality.json", cache_token, fetch)
    if hashlib.sha256(quality).hexdigest() != checked["quality_hash"]:
        raise ProductionSmokeError("production quality hash mismatch")
    _validate_quality_payload(quality)
    sampled = 0
    indexes: dict[str, dict[str, object]] = {}
    for field, product in (
        ("lineage_hash", "lineage"),
        ("graph_hash", "tag-graph"),
        ("trends_hash", "stack-trends"),
    ):
        if field == "lineage_hash" and checked[field] == "unavailable":
            continue
        index_body = _fetch_path(
            base_url,
            f"/data/{product}/index.json",
            cache_token,
            fetch,
        )
        index = _json_object(index_body)
        if product in {"lineage", "stack-trends"}:
            declared_hash = _declared_index_tree_hash(
                index_body,
                index,
                product=product,
            )
            expected_hash = checked[field]
            assert isinstance(expected_hash, str)
            if not hmac.compare_digest(declared_hash, expected_hash):
                raise ProductionSmokeError(
                    f"production {product} index tree hash mismatch"
                )
        indexes[product] = index
        references = _references(index)
        if not references:
            raise ProductionSmokeError(f"production {product} index has no shard")
        relative, expected = references[0]
        shard = _fetch_path(
            base_url,
            f"/data/{product}/{relative}",
            cache_token,
            fetch,
        )
        if not shard:
            raise ProductionSmokeError(f"production {product} shard is empty")
        digest = hashlib.sha256(shard).hexdigest()
        if expected is not None and (
            not _DIGEST.fullmatch(expected) or not hmac.compare_digest(digest, expected)
        ):
            raise ProductionSmokeError(f"production {product} sample hash mismatch")
        _json_object(shard)
        sampled += 1
    return {
        "sampled_products": sampled,
        "quality": "verified",
        **_release_clocks(checked, indexes),
    }


def _verify_once(
    base_url: str,
    *,
    expected_sha: str,
    expected_release_id: str,
    token: str,
    fetch: Callable[[str], bytes],
    expected_files: Mapping[str, str] | None = None,
) -> dict[str, object]:
    verified = set()
    if expected_files is not None:
        download = fetch
        lock = Lock()

        def checked_fetch(url: str) -> bytes:
            body = download(url)
            path = _artifact_path(url)
            if hashlib.sha256(body).hexdigest() != expected_files.get(path):
                raise ProductionSmokeError(f"production bytes differ from build for {path!r}")
            with lock:
                verified.add(path)
            return body

        fetch = checked_fetch
    marker = _json_object(
        _fetch_path(base_url, "/ai_stack_release_v1.json", token, fetch)
    )
    marker = validate_release_marker_payload(
        marker,
        expected_sha=expected_sha,
        expected_release_id=expected_release_id,
    )

    links = _Links()
    trend_page = _TrendHeader()
    route_count = 0
    for route in ("/", "/posts/", "/trends/?window=30d", "/scenarios/"):
        body = _fetch_path(base_url, route, token, fetch)
        text = body.decode("utf-8", errors="replace")
        if any(item in text for item in _DEGRADED_MARKERS):
            raise ProductionSmokeError("degraded production placeholder detected")
        if "data-site-header" not in text:
            raise ProductionSmokeError("production page is missing shared header")
        links.feed(text)
        if route.startswith("/trends/"):
            trend_page.feed(text)
        route_count += 1
    if not links.stylesheets:
        raise ProductionSmokeError("production route set has no stylesheet")
    if not links.scripts:
        raise ProductionSmokeError("production route set has no JavaScript asset")
    if not links.articles:
        raise ProductionSmokeError("production route set has no internal article")
    assets = links.stylesheets | links.scripts
    for target in sorted(assets):
        body = _fetch_path(base_url, target, token, fetch)
        if not body:
            raise ProductionSmokeError("empty production asset")
    try:
        pagefind = _fetch_path(base_url, "/pagefind/pagefind.js", token, fetch)
    except (KeyError, OSError, ProductionSmokeError) as exc:
        raise ProductionSmokeError("production Pagefind asset is missing") from exc
    if not pagefind:
        raise ProductionSmokeError("production Pagefind asset is empty")
    recent = []
    if expected_files is not None:
        # A fresh marker can coexist with an old RSS feed, catalog or article
        # during cache convergence. Verify all three before notifying indexes.
        feed = _fetch_path(base_url, "/index.xml", token, fetch)
        recent = _feed_articles(feed, base_url, token)
        _fetch_path(base_url, "/pagefind/catalog.json", token, fetch)
        linked = {_artifact_path(link) for link in links.articles}
        links.articles.update(link for link in recent if _artifact_path(link) not in linked)
    for target in sorted(links.articles):
        body = _fetch_path(base_url, target, token, fetch)
        text = body.decode("utf-8", errors="replace")
        if not body or "data-site-header" not in text:
            raise ProductionSmokeError("production article is missing shared header")
        if any(item in text for item in _DEGRADED_MARKERS):
            raise ProductionSmokeError("degraded production placeholder detected")

    quality = _fetch_path(base_url, "/data/content-quality.json", token, fetch)
    if hashlib.sha256(quality).hexdigest() != marker.get("quality_hash"):
        raise ProductionSmokeError("production quality hash mismatch")
    _validate_quality_payload(quality)
    products = {
        "lineage_hash": "lineage",
        "graph_hash": "tag-graph",
        "trends_hash": "stack-trends",
    }
    shard_products = 0
    lineage_article: str | None = None
    indexes: dict[str, dict[str, object]] = {}
    for field, product in products.items():
        expected = marker.get(field)
        if expected == "unavailable" and field == "lineage_hash":
            continue
        if not isinstance(expected, str) or not _DIGEST.fullmatch(expected):
            raise ProductionSmokeError("production marker product hash is invalid")
        product_hash, payloads = _remote_product_tree(base_url, product, token, fetch)
        if product_hash != expected:
            raise ProductionSmokeError("production product tree hash mismatch")
        indexes[product] = payloads["index.json"]
        article = _validate_product_tree(product, payloads)
        if product == "stack-trends":
            _verify_trend_board(trend_page, payloads)
        if article is not None:
            lineage_article = article
        shard_products += 1
    if lineage_article is not None:
        body = _fetch_path(base_url, lineage_article, token, fetch)
        text = body.decode("utf-8", errors="replace")
        if not body or "data-site-header" not in text:
            raise ProductionSmokeError("production lineage article is unavailable")
        if any(item in text for item in _DEGRADED_MARKERS):
            raise ProductionSmokeError("degraded production placeholder detected")
    clocks = _release_clocks(marker, indexes)
    return {
        "status": "healthy",
        "release_id": expected_release_id,
        "exact_sha": expected_sha,
        "critical_routes": route_count,
        "assets": len(assets) + 1,
        "internal_articles": len(links.articles),
        "verified_products": shard_products,
        "verified_files": len(verified),
        "recent_articles": recent,
        **clocks,
    }


def run_smoke(
    base_url: str,
    *,
    expected_sha: str,
    expected_release_id: str,
    fetch: Callable[[str], bytes] = _default_fetch,
    sleep: Callable[[int], object] = time.sleep,
    expected_files: Mapping[str, str] | None = None,
) -> dict[str, object]:
    if not _FULL_SHA.fullmatch(expected_sha):
        raise ProductionSmokeError("expected release SHA is invalid")
    parsed = urllib.parse.urlsplit(base_url)
    if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
        raise ProductionSmokeError("production base URL must be public HTTPS")
    last_error: ProductionSmokeError | None = None
    for attempt, delay in enumerate(RETRY_DELAYS_SECONDS, start=1):
        sleep(delay)
        try:
            return _verify_once(
                base_url,
                expected_sha=expected_sha,
                expected_release_id=expected_release_id,
                token=f"{expected_release_id}-{attempt}-{delay}",
                fetch=fetch,
                expected_files=expected_files,
            )
        except (KeyError, OSError, ProductionSmokeError) as exc:
            last_error = exc if isinstance(exc, ProductionSmokeError) else ProductionSmokeError(
                "production resource is missing"
            )
    assert last_error is not None
    raise last_error


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--expected-sha", required=True)
    parser.add_argument("--expected-release-id", required=True)
    parser.add_argument("--tree-manifest", help="Verify served bytes against this build's proof")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        report = run_smoke(
            args.base_url,
            expected_sha=args.expected_sha,
            expected_release_id=args.expected_release_id,
            expected_files=delivery_digests(args.tree_manifest) if args.tree_manifest else None,
        )
    except ProductionSmokeError as exc:
        print(f"production-smoke: {exc}", file=__import__("sys").stderr)
        return 2
    print(_canonical_bytes(report).decode())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
