#!/usr/bin/env python3
"""Post-verification search engine notification for Google, Baidu, and IndexNow."""

from __future__ import annotations

import base64
import json
import logging
import os
import re
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from typing import Any
from urllib.parse import quote, urlparse

import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

_INDEXNOW_KEY_RE = re.compile(r"^[A-Za-z0-9-]{8,128}$")
_GOOGLE_INDEXING_URL = "https://indexing.googleapis.com/v3/urlNotifications:publish"
_GOOGLE_GSC_SITEMAPS_BASE = "https://www.googleapis.com/webmasters/v3/sites"
_GOOGLE_DEFAULT_TOKEN_URI = "https://oauth2.googleapis.com/token"
_GOOGLE_SCOPE_WEBMASTERS = "https://www.googleapis.com/auth/webmasters"
_GOOGLE_SCOPE_INDEXING = "https://www.googleapis.com/auth/indexing"
_DEFAULT_INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
_DEFAULT_BAIDU_ENDPOINT = "https://data.zz.baidu.com/urls"
_DEFAULT_EXCLUDE_PREFIXES = (
    "/tags/,/categories/,/page/,/search/,/index.xml,/sitemap.xml,/robots.txt"
)
_USER_AGENT = "ai-stack-search-notifier/2"
_MAX_CHILD_SITEMAPS = 10


def validate_indexnow_key(value: str | None) -> str | None:
    """Validate the public IndexNow domain-ownership key without logging it."""

    if value is None or value == "":
        return None
    if not _INDEXNOW_KEY_RE.fullmatch(value):
        raise ValueError("IndexNow ownership key must use 8–128 letters, digits, or dashes")
    return value


def _parse_iso_datetime(value: str | None) -> datetime | None:
    v = (value or "").strip()
    if not v:
        return None
    if v.endswith("Z"):
        v = v[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(v)
    except Exception:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def _parse_int_env(name: str, default: int, *, minimum: int = 0) -> int:
    raw = os.getenv(name)
    if raw is None or not str(raw).strip():
        return default
    try:
        value = int(str(raw).strip())
    except Exception:
        return default
    if value < minimum:
        return default
    return value


def _parse_bool_env(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None or not str(raw).strip():
        return default
    normalized = str(raw).strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    return default


def _split_prefixes(raw: str) -> list[str]:
    parts = [p.strip() for p in (raw or "").split(",")]
    return [p for p in parts if p]


def _path_matches_prefix(path: str, prefix: str) -> bool:
    if prefix == "/":
        return path == "/"
    return path.startswith(prefix)


def _base64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _parse_google_service_account(raw: str | None) -> dict[str, str] | None:
    """Parse raw JSON or base64-encoded Google Service Account credentials."""

    text = (raw or "").strip()
    if not text:
        return None

    candidates = [text]
    if not text.startswith("{"):
        try:
            decoded = base64.b64decode(text, validate=True).decode("utf-8").strip()
            if decoded.startswith("{"):
                candidates.insert(0, decoded)
        except Exception:
            pass

    for candidate in candidates:
        if not candidate.startswith("{"):
            continue
        try:
            payload = json.loads(candidate)
        except Exception:
            continue
        if not isinstance(payload, dict):
            continue
        client_email = payload.get("client_email")
        private_key = payload.get("private_key")
        token_uri = payload.get("token_uri") or _GOOGLE_DEFAULT_TOKEN_URI
        if (
            isinstance(client_email, str)
            and client_email.strip()
            and isinstance(private_key, str)
            and "PRIVATE KEY" in private_key
            and isinstance(token_uri, str)
            and token_uri.strip() == _GOOGLE_DEFAULT_TOKEN_URI
        ):
            return {
                "client_email": client_email.strip(),
                "private_key": private_key,
                "token_uri": token_uri.strip(),
            }
    return None


def _sign_rs256(signing_input: bytes, private_key_pem: str) -> bytes:
    """Sign JWT bytes with RS256 without logging key material."""

    try:
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import padding

        key = serialization.load_pem_private_key(
            private_key_pem.encode("utf-8"),
            password=None,
        )
        return bytes(key.sign(signing_input, padding.PKCS1v15(), hashes.SHA256()))
    except ImportError:
        pass

    key_path: str | None = None
    try:
        fd, key_path = tempfile.mkstemp(prefix="ai-stack-sa-", suffix=".pem")
        try:
            os.chmod(key_path, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(private_key_pem)
        except Exception:
            try:
                os.close(fd)
            except OSError:
                pass
            raise
        proc = subprocess.run(
            ["openssl", "dgst", "-sha256", "-sign", key_path],
            input=signing_input,
            capture_output=True,
            check=False,
            timeout=15,
        )
        if proc.returncode != 0 or not proc.stdout:
            raise RuntimeError("RS256 signing failed")
        return proc.stdout
    finally:
        if key_path:
            try:
                os.unlink(key_path)
            except OSError:
                pass


def _build_service_account_jwt(
    service_account: dict[str, str],
    scope: str,
    *,
    now: int | None = None,
) -> str:
    issued_at = int(time.time()) if now is None else int(now)
    header = {"alg": "RS256", "typ": "JWT"}
    claims = {
        "iss": service_account["client_email"],
        "scope": scope,
        "aud": service_account["token_uri"],
        "iat": issued_at,
        "exp": issued_at + 3600,
    }
    encoded_header = _base64url_encode(
        json.dumps(header, separators=(",", ":"), sort_keys=True).encode("utf-8")
    )
    encoded_claims = _base64url_encode(
        json.dumps(claims, separators=(",", ":"), sort_keys=True).encode("utf-8")
    )
    signing_input = f"{encoded_header}.{encoded_claims}".encode("ascii")
    signature = _sign_rs256(signing_input, service_account["private_key"])
    return f"{encoded_header}.{encoded_claims}.{_base64url_encode(signature)}"


def _url_priority(path: str) -> int:
    if path.startswith("/posts/"):
        return 0
    if path == "/":
        return 1
    if path == "/trends/" or path.startswith("/trends/"):
        return 2
    if path == "/scenarios/" or path.startswith("/scenarios/"):
        return 3
    if path == "/about/" or path.startswith("/about/"):
        return 4
    return 9


def select_urls(
    entries: Sequence[tuple[str, datetime | None]],
    base_url: str,
    *,
    include_prefixes: Sequence[str],
    exclude_prefixes: Sequence[str],
    window: timedelta | None,
    fallback_when_empty: bool = True,
    max_urls: int | None = None,
    now: datetime | None = None,
) -> list[str]:
    """Filter, prioritize, and cap candidate URLs from sitemap entries."""

    reference_now = now or datetime.now(UTC)
    threshold = reference_now - window if window is not None else None
    epoch_min = datetime.min.replace(tzinfo=UTC)

    def pick(require_recent: bool) -> list[str]:
        selected: list[tuple[datetime, str]] = []
        origin = _normalize_site_origin(base_url)
        for url, lastmod in entries:
            if not url or _normalize_site_origin(url) != origin:
                continue
            path = urlparse(url).path or "/"
            if any(_path_matches_prefix(path, p) for p in exclude_prefixes):
                continue
            if include_prefixes and not any(
                _path_matches_prefix(path, p) for p in include_prefixes
            ):
                continue
            if require_recent and threshold is not None:
                if lastmod is None:
                    if not fallback_when_empty:
                        continue
                elif lastmod < threshold:
                    continue
            selected.append((lastmod or epoch_min, url))

        def sort_key(item: tuple[datetime, str]) -> tuple[int, float, str]:
            lastmod_dt, url = item
            path = urlparse(url).path or "/"
            ts = lastmod_dt.timestamp() if lastmod_dt != epoch_min else 0.0
            return (_url_priority(path), -ts, url)

        selected.sort(key=sort_key)
        ordered = list(dict.fromkeys(u for _, u in selected))
        if max_urls is not None and max_urls > 0:
            ordered = ordered[:max_urls]
        return ordered

    urls = pick(require_recent=threshold is not None)
    if not urls and fallback_when_empty:
        urls = pick(require_recent=False)
    if not urls and fallback_when_empty:
        return [base_url.rstrip("/") + "/"]
    return urls


def _select_indexnow_urls(
    entries: list[tuple[str, datetime | None]],
    base_url: str,
) -> list[str]:
    days = _parse_int_env("BING_INDEXNOW_DAYS", 2, minimum=0)
    include_prefixes = _split_prefixes(
        os.getenv(
            "BING_INDEXNOW_INCLUDE_PREFIXES",
            "/posts/,/trends/,/scenarios/,/about/,/",
        )
    )
    exclude_prefixes = _split_prefixes(
        os.getenv("BING_INDEXNOW_EXCLUDE_PREFIXES", _DEFAULT_EXCLUDE_PREFIXES)
    )
    return select_urls(
        entries,
        base_url,
        include_prefixes=include_prefixes,
        exclude_prefixes=exclude_prefixes,
        window=timedelta(days=days),
        fallback_when_empty=True,
    )


def _select_baidu_urls(
    entries: list[tuple[str, datetime | None]],
    base_url: str,
    *,
    max_urls: int,
) -> list[str]:
    hours = _parse_int_env("BAIDU_PUSH_HOURS", 2, minimum=0)
    fallback = _parse_bool_env("BAIDU_PUSH_FALLBACK", False)
    include_prefixes = _split_prefixes(os.getenv("BAIDU_PUSH_INCLUDE_PREFIXES", "/posts/,/"))
    exclude_prefixes = _split_prefixes(
        os.getenv("BAIDU_PUSH_EXCLUDE_PREFIXES", _DEFAULT_EXCLUDE_PREFIXES)
    )
    return select_urls(
        entries,
        base_url,
        include_prefixes=include_prefixes,
        exclude_prefixes=exclude_prefixes,
        window=timedelta(hours=hours) if hours > 0 else None,
        fallback_when_empty=fallback,
        max_urls=max_urls,
    )


def _select_google_indexing_urls(
    entries: list[tuple[str, datetime | None]],
    base_url: str,
    *,
    max_urls: int,
) -> list[str]:
    hours = _parse_int_env("GOOGLE_INDEXING_HOURS", 2, minimum=0)
    fallback = _parse_bool_env("GOOGLE_INDEXING_FALLBACK", False)
    include_prefixes = _split_prefixes(
        os.getenv("GOOGLE_INDEXING_INCLUDE_PREFIXES", "/posts/,/trends/,/scenarios/,/")
    )
    exclude_prefixes = _split_prefixes(
        os.getenv("GOOGLE_INDEXING_EXCLUDE_PREFIXES", _DEFAULT_EXCLUDE_PREFIXES)
    )
    return select_urls(
        entries,
        base_url,
        include_prefixes=include_prefixes,
        exclude_prefixes=exclude_prefixes,
        window=timedelta(hours=hours) if hours > 0 else None,
        fallback_when_empty=fallback,
        max_urls=max_urls,
    )


def _parse_sitemap_xml(
    xml_text: str,
) -> tuple[list[tuple[str, datetime | None]], list[str]]:
    """Parse sitemap XML, returning (url_entries, child_sitemap_urls)."""

    root = ET.fromstring(xml_text)
    ns = {"ns": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    tag = root.tag.rsplit("}", 1)[-1]

    if tag == "sitemapindex":
        children: list[str] = []
        for el in root.findall(".//ns:sitemap", ns) + root.findall(".//sitemap"):
            loc_el = el.find("ns:loc", ns)
            if loc_el is None:
                loc_el = el.find("loc")
            loc_text = (loc_el.text or "").strip() if loc_el is not None else ""
            if loc_text:
                children.append(loc_text)
        # Preserve order while deduplicating.
        return [], list(dict.fromkeys(children))

    url_elems = root.findall(".//ns:url", ns)
    if not url_elems:
        url_elems = root.findall(".//url")

    best: dict[str, datetime | None] = {}
    for el in url_elems:
        loc_el = el.find("ns:loc", ns)
        if loc_el is None:
            loc_el = el.find("loc")
        loc = (loc_el.text or "").strip() if loc_el is not None else ""
        if not loc:
            continue
        lastmod_el = el.find("ns:lastmod", ns)
        if lastmod_el is None:
            lastmod_el = el.find("lastmod")
        lastmod = _parse_iso_datetime(lastmod_el.text if lastmod_el is not None else None)
        prev = best.get(loc)
        if prev is None or (lastmod is not None and lastmod > prev):
            best[loc] = lastmod
    return list(best.items()), []


def _normalize_site_origin(url: str) -> str:
    if any(ch.isspace() for ch in url):
        return ""
    try:
        parsed = urlparse(url)
    except ValueError:
        return ""
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username is not None:
        return ""
    return f"{parsed.scheme}://{parsed.netloc.lower()}"


def _site_urls(urls: Sequence[str], base_url: str) -> list[str]:
    """Only publish canonical URLs from the configured site, once per batch."""
    origin = _normalize_site_origin(base_url)
    return list(dict.fromkeys(u for u in urls if origin and _normalize_site_origin(u) == origin))


class SearchEngineNotifier:
    def __init__(
        self,
        base_url: str,
        google_api_key: str | None = None,
        google_search_console_url: str | None = None,
        bing_api_key: str | None = None,
        bing_max_urls: int | None = None,
        *,
        google_service_account_json: str | None = None,
        google_search_console_site_url: str | None = None,
        google_indexing_enabled: bool = True,
        google_max_urls: int | None = None,
        baidu_push_token: str | None = None,
        baidu_site_url: str | None = None,
        baidu_push_endpoint: str | None = None,
        baidu_max_urls: int | None = None,
        indexnow_endpoint: str | None = None,
        sitemap_url: str | None = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.sitemap_url = (sitemap_url or f"{self.base_url}/sitemap.xml").strip()
        origin = _normalize_site_origin(self.base_url)
        if not origin or _normalize_site_origin(self.sitemap_url) != origin:
            raise ValueError("Sitemap must belong to the configured site")

        parsed_sa = _parse_google_service_account(google_service_account_json)
        if parsed_sa is None:
            parsed_sa = _parse_google_service_account(google_api_key)
            if parsed_sa is not None:
                google_api_key = None

        if google_service_account_json and not parsed_sa:
            raise ValueError("Invalid Google service account")
        self.google_service_account = parsed_sa
        self.google_api_key = (google_api_key or "").strip() or None
        self.google_search_console_url = (google_search_console_url or "").strip() or None
        self.google_search_console_site_url = (
            google_search_console_site_url or ""
        ).strip() or f"{self.base_url}/"
        self.google_indexing_enabled = google_indexing_enabled
        self.google_max_urls = google_max_urls if google_max_urls and google_max_urls > 0 else 20

        self.bing_api_key = validate_indexnow_key(bing_api_key)
        self.bing_max_urls = bing_max_urls
        self.indexnow_endpoint = (indexnow_endpoint or _DEFAULT_INDEXNOW_ENDPOINT).strip()

        self.baidu_push_token = (baidu_push_token or "").strip() or None
        self.baidu_site_url = (baidu_site_url or "").strip().rstrip("/") or _normalize_site_origin(
            self.base_url
        )
        self.baidu_push_endpoint = (baidu_push_endpoint or _DEFAULT_BAIDU_ENDPOINT).strip()
        self.baidu_max_urls = baidu_max_urls if baidu_max_urls and baidu_max_urls > 0 else 10

        if self.baidu_push_token and _normalize_site_origin(self.baidu_site_url) != origin:
            raise ValueError("Baidu site must match the published origin")
        for endpoint in (
            self.baidu_push_endpoint,
            self.indexnow_endpoint,
            self.google_search_console_url,
        ):
            if endpoint and not _normalize_site_origin(endpoint).startswith("https://"):
                raise ValueError("Search notifications require HTTPS")
        self._google_tokens: dict[str, str] = {}

    def _fetch_remote_sitemap(self, url: str) -> str | None:
        try:
            response = requests.get(
                url,
                timeout=30,
                allow_redirects=False,
                headers={"User-Agent": _USER_AGENT, "Accept": "application/xml,text/xml,*/*"},
            )
        except Exception as exc:
            logger.warning("Remote sitemap fetch failed (error_type=%s)", type(exc).__name__)
            return None
        if response.status_code != 200:
            logger.warning("Remote sitemap fetch rejected (status=%s)", response.status_code)
            return None
        return response.text

    def get_sitemap_entries(
        self,
        sitemap_path: str | None = None,
    ) -> list[tuple[str, datetime | None]]:
        xml_text: str | None = None
        source = "local"

        if sitemap_path and os.path.exists(sitemap_path):
            with open(sitemap_path, encoding="utf-8") as handle:
                xml_text = handle.read()
        else:
            source = "remote"
            xml_text = self._fetch_remote_sitemap(self.sitemap_url)

        if xml_text:
            try:
                entries, children = _parse_sitemap_xml(xml_text)
            except Exception as exc:
                logger.warning(
                    "Sitemap XML parsing failed (source=%s error_type=%s)",
                    source,
                    type(exc).__name__,
                )
                return [(self.base_url + "/", None)]

            if children:
                base_origin = _normalize_site_origin(self.base_url)
                merged: dict[str, datetime | None] = {}
                for child_url in children[:_MAX_CHILD_SITEMAPS]:
                    if _normalize_site_origin(child_url) != base_origin:
                        continue
                    child_xml = self._fetch_remote_sitemap(child_url)
                    if not child_xml:
                        continue
                    try:
                        child_entries, _ = _parse_sitemap_xml(child_xml)
                    except Exception:
                        continue
                    for loc, lastmod in child_entries:
                        prev = merged.get(loc)
                        if prev is None or (lastmod is not None and lastmod > prev):
                            merged[loc] = lastmod
                entries = list(merged.items())

            if entries:
                logger.info("Loaded sitemap entries (source=%s urls=%d)", source, len(entries))
                return entries

        logger.warning("Sitemap unavailable, falling back to site root")
        return [(self.base_url + "/", None)]

    def _get_google_access_token(self, scope: str) -> str | None:
        if not self.google_service_account:
            return None
        cached = self._google_tokens.get(scope)
        if cached:
            return cached

        try:
            assertion = _build_service_account_jwt(self.google_service_account, scope)
            response = requests.post(
                self.google_service_account["token_uri"],
                data={
                    "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
                    "assertion": assertion,
                },
                timeout=30,
                allow_redirects=False,
                headers={"User-Agent": _USER_AGENT},
            )
            if response.status_code != 200:
                logger.warning(
                    "Google OAuth token exchange failed (status=%s)",
                    response.status_code,
                )
                return None
            payload = response.json()
            token = payload.get("access_token") if isinstance(payload, dict) else None
            if not isinstance(token, str) or not token.strip():
                logger.warning("Google OAuth token response missing access_token")
                return None
            self._google_tokens[scope] = token.strip()
            return self._google_tokens[scope]
        except Exception as exc:
            logger.error("Error authenticating with Google (error_type=%s)", type(exc).__name__)
            return None

    def notify_google_sitemap(self) -> bool:
        """Submit sitemap.xml via Google Search Console Webmasters API."""

        if not self.google_service_account:
            logger.info("Google Service Account not configured, skipping GSC sitemap submit")
            return False

        token = self._get_google_access_token(_GOOGLE_SCOPE_WEBMASTERS)
        if not token:
            return False

        encoded_site = quote(self.google_search_console_site_url, safe="")
        encoded_sitemap = quote(self.sitemap_url, safe="")
        endpoint = f"{_GOOGLE_GSC_SITEMAPS_BASE}/{encoded_site}/sitemaps/{encoded_sitemap}"

        try:
            response = requests.put(
                endpoint,
                headers={
                    "Authorization": f"Bearer {token}",
                    "User-Agent": _USER_AGENT,
                },
                timeout=30,
                allow_redirects=False,
            )
            if response.status_code in (200, 204):
                logger.info(
                    "Google Search Console sitemap submitted (status=%s)",
                    response.status_code,
                )
                return True
            logger.warning(
                "Google Search Console sitemap submit failed (status=%s)",
                response.status_code,
            )
            return False
        except Exception as exc:
            logger.error(
                "Error submitting sitemap to Google Search Console (error_type=%s)",
                type(exc).__name__,
            )
            return False

    def notify_google(self, urls: list[str]) -> bool:
        """Notify Google Indexing API via Service Account OAuth or custom proxy endpoint."""

        urls = _site_urls(urls, self.base_url)
        if not urls:
            logger.info("No URLs selected for Google Indexing API")
            return False

        limit = min(self.google_max_urls, 100)
        batch = urls[:limit]

        if self.google_service_account:
            if not self.google_indexing_enabled:
                logger.info("Google Indexing API URL push disabled by configuration")
                return False
            token = self._get_google_access_token(_GOOGLE_SCOPE_INDEXING)
            if not token:
                return False
            endpoint = _GOOGLE_INDEXING_URL
            accepted = 0
            try:
                for request_index, url in enumerate(batch, start=1):
                    response = requests.post(
                        endpoint,
                        json={"url": url, "type": "URL_UPDATED"},
                        headers={
                            "Authorization": f"Bearer {token}",
                            "User-Agent": _USER_AGENT,
                        },
                        timeout=30,
                        allow_redirects=False,
                    )
                    if response.status_code == 200:
                        accepted += 1
                        logger.info(
                            "Google indexing request accepted (request_index=%d)",
                            request_index,
                        )
                    else:
                        logger.warning(
                            "Google indexing failed (request_index=%d status=%s)",
                            request_index,
                            response.status_code,
                        )
                        if response.status_code in (401, 403, 429):
                            break
                return accepted > 0
            except Exception as exc:
                logger.error("Error notifying Google (error_type=%s)", type(exc).__name__)
                return False

        if not self.google_api_key or not self.google_search_console_url:
            logger.warning("Google API credentials not configured, skipping Google indexing")
            return False

        google_url = f"{self.google_search_console_url}?key={quote(self.google_api_key, safe='')}"
        accepted = 0
        try:
            for request_index, url in enumerate(batch, start=1):
                payload = {"url": url, "type": "URL_UPDATED"}
                response = requests.post(
                    google_url, json=payload, timeout=30, allow_redirects=False
                )
                if response.status_code == 200:
                    accepted += 1
                    logger.info(
                        "Google indexing request accepted (request_index=%d)",
                        request_index,
                    )
                else:
                    logger.warning(
                        "Google indexing failed (request_index=%d status=%s)",
                        request_index,
                        response.status_code,
                    )
                    if response.status_code in (401, 403, 429):
                        break
            return accepted > 0
        except Exception as exc:
            logger.error("Error notifying Google (error_type=%s)", type(exc).__name__)
            return False

    def notify_baidu(self, urls: list[str]) -> bool:
        """Push fresh URLs to Baidu Search Resource Platform (普通收录 API)."""

        if not self.baidu_push_token:
            logger.info("Baidu push token not configured, skipping Baidu push")
            return False

        filtered = _site_urls(urls, self.baidu_site_url)[: self.baidu_max_urls]
        if not filtered:
            logger.info("No matching URLs selected for Baidu push")
            return False

        endpoint = (
            f"{self.baidu_push_endpoint}"
            f"?site={quote(self.baidu_site_url, safe=':/')}"
            f"&token={quote(self.baidu_push_token, safe='')}"
        )

        try:
            response = requests.post(
                endpoint,
                data="\n".join(filtered).encode("utf-8"),
                headers={
                    "Content-Type": "text/plain; charset=utf-8",
                    "User-Agent": _USER_AGENT,
                },
                timeout=30,
                allow_redirects=False,
            )
            if response.status_code == 200:
                accepted = 0
                remain: Any = "unknown"
                invalid_count = 0
                not_same_site_count = 0
                try:
                    body = response.json()
                    if isinstance(body, dict):
                        if type(body.get("success")) is int and 0 <= body["success"] <= len(
                            filtered
                        ):
                            accepted = body["success"]
                        if isinstance(body.get("remain"), int):
                            remain = body["remain"]
                        if isinstance(body.get("not_valid"), list):
                            invalid_count = len(body["not_valid"])
                        if isinstance(body.get("not_same_site"), list):
                            not_same_site_count = len(body["not_same_site"])
                except Exception:
                    pass
                if not accepted:
                    logger.warning("Baidu push did not confirm any accepted URLs")
                    return False
                logger.info(
                    "Baidu push accepted (submitted=%d accepted=%d remain=%s "
                    "invalid=%d not_same_site=%d)",
                    len(filtered),
                    accepted,
                    remain,
                    invalid_count,
                    not_same_site_count,
                )
                return accepted > 0

            logger.warning(
                "Baidu push failed (submitted=%d status=%s)",
                len(filtered),
                response.status_code,
            )
            return False
        except Exception as exc:
            logger.error("Error notifying Baidu (error_type=%s)", type(exc).__name__)
            return False

    def notify_bing(self, urls: list[str]) -> bool:
        """Submit URLs via IndexNow (Bing, Yandex, Naver, Seznam)."""

        if not self.bing_api_key:
            logger.warning("Bing API key not configured, skipping Bing indexing")
            return False

        urls = _site_urls(urls, self.base_url)
        if not urls:
            logger.info("No URLs selected for IndexNow")
            return False

        host = (
            urlparse(self.base_url).netloc
            or (self.base_url.replace("https://", "").replace("http://", "").split("/")[0])
        )
        key_location = f"{self.base_url}/{self.bing_api_key}.txt"

        try:
            if self.bing_max_urls is not None and self.bing_max_urls > 0:
                urls = urls[: self.bing_max_urls]
            batch_size = 100
            accepted_batches = 0
            for i in range(0, len(urls), batch_size):
                batch = urls[i : i + batch_size]
                payload = {
                    "host": host,
                    "key": self.bing_api_key,
                    "keyLocation": key_location,
                    "urlList": batch,
                }
                response = requests.post(
                    self.indexnow_endpoint,
                    json=payload,
                    headers={"User-Agent": _USER_AGENT},
                    timeout=30,
                    allow_redirects=False,
                )
                if response.status_code in (200, 202):
                    accepted_batches += 1
                    logger.info(
                        "Bing indexing request accepted (batch=%d urls=%d status=%s)",
                        i // batch_size + 1,
                        len(batch),
                        response.status_code,
                    )
                else:
                    logger.warning(
                        "Bing indexing failed (batch=%d status=%s)",
                        i // batch_size + 1,
                        response.status_code,
                    )
            return accepted_batches > 0
        except Exception as exc:
            logger.error("Error notifying Bing (error_type=%s)", type(exc).__name__)
            return False


def main() -> None:
    base_url = os.getenv("SITE_BASE_URL", "https://ai-stack.site/")
    google_service_account_json = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
    google_search_console_site_url = os.getenv("GOOGLE_SEARCH_CONSOLE_SITE_URL")
    google_api_key = os.getenv("GOOGLE_INDEXING_API_KEY")
    google_search_console_url = os.getenv("GOOGLE_INDEXING_API_URL", _GOOGLE_INDEXING_URL)
    # Ordinary articles use Search Console. Per-URL notifications require
    # an explicit opt-in for eligible content.
    google_indexing_enabled = _parse_bool_env("GOOGLE_INDEXING_ENABLED", False)
    google_max_urls = _parse_int_env("GOOGLE_INDEXING_MAX_URLS", 20, minimum=1)

    baidu_push_token = os.getenv("BAIDU_PUSH_TOKEN")
    baidu_site_url = os.getenv("BAIDU_SITE_URL")
    baidu_push_endpoint = os.getenv("BAIDU_PUSH_ENDPOINT", _DEFAULT_BAIDU_ENDPOINT)
    baidu_max_urls = _parse_int_env("BAIDU_PUSH_MAX_URLS", 10, minimum=1)

    bing_api_key = os.getenv("BING_INDEXNOW_API_KEY")
    bing_max_urls = _parse_int_env("BING_INDEXNOW_MAX_URLS", 80, minimum=0)
    indexnow_endpoint = os.getenv("INDEXNOW_ENDPOINT", _DEFAULT_INDEXNOW_ENDPOINT)

    sitemap_path = os.getenv("SITEMAP_PATH", "blog/public/sitemap.xml")
    sitemap_url = os.getenv("SITEMAP_URL")

    logger.info("Production base URL configured")
    logger.info("Using local sitemap when available")

    try:
        notifier = SearchEngineNotifier(
            base_url=base_url,
            google_api_key=google_api_key,
            google_search_console_url=google_search_console_url,
            bing_api_key=bing_api_key,
            bing_max_urls=bing_max_urls,
            google_service_account_json=google_service_account_json,
            google_search_console_site_url=google_search_console_site_url,
            google_indexing_enabled=google_indexing_enabled,
            google_max_urls=google_max_urls,
            baidu_push_token=baidu_push_token,
            baidu_site_url=baidu_site_url,
            baidu_push_endpoint=baidu_push_endpoint,
            baidu_max_urls=baidu_max_urls,
            indexnow_endpoint=indexnow_endpoint,
            sitemap_url=sitemap_url,
        )
    except ValueError as exc:
        logger.error(
            "Search notification configuration rejected (error_type=%s)", type(exc).__name__
        )
        sys.exit(2)

    entries = notifier.get_sitemap_entries(sitemap_path)
    indexnow_urls = _select_indexnow_urls(entries, base_url)
    logger.info("IndexNow candidate URLs: %d", len(indexnow_urls))

    if not indexnow_urls:
        logger.error("No URLs found to submit")
        sys.exit(1)

    attempted = 0
    succeeded = 0
    skipped_idle = 0

    if notifier.google_service_account:
        attempted += 1
        if notifier.notify_google_sitemap():
            succeeded += 1

    if notifier.google_service_account and notifier.google_indexing_enabled:
        google_urls = _select_google_indexing_urls(
            entries,
            base_url,
            max_urls=google_max_urls,
        )
        logger.info("Google Indexing candidate URLs: %d", len(google_urls))
        if google_urls:
            attempted += 1
            if notifier.notify_google(google_urls):
                succeeded += 1
        else:
            skipped_idle += 1
            logger.info("Google Indexing skipped (no fresh URLs in configured window)")
    elif (
        not notifier.google_service_account
        and notifier.google_api_key
        and notifier.google_search_console_url
    ):
        attempted += 1
        if notifier.notify_google(indexnow_urls):
            succeeded += 1

    if notifier.baidu_push_token:
        baidu_urls = _select_baidu_urls(
            entries,
            base_url,
            max_urls=baidu_max_urls,
        )
        logger.info("Baidu push candidate URLs: %d", len(baidu_urls))
        if baidu_urls:
            attempted += 1
            if notifier.notify_baidu(baidu_urls):
                succeeded += 1
        else:
            skipped_idle += 1
            logger.info("Baidu push skipped (no fresh URLs in configured window)")

    if notifier.bing_api_key:
        attempted += 1
        if notifier.notify_bing(indexnow_urls):
            succeeded += 1

    if succeeded > 0:
        logger.info(
            "Search engine indexing completed (succeeded=%d attempted=%d skipped_idle=%d)",
            succeeded,
            attempted,
            skipped_idle,
        )
        sys.exit(0)

    if attempted == 0 and skipped_idle > 0:
        logger.info(
            "Search engine indexing completed with no fresh URLs to push (skipped_idle=%d)",
            skipped_idle,
        )
        sys.exit(0)

    logger.warning("No search engines were notified (check API credentials)")
    sys.exit(1)


if __name__ == "__main__":
    main()
