"""Article-to-article reading paths, never a claim about citations or descent."""

from __future__ import annotations

import html
import json
import logging
import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from ai_stack.content_quality import analyze_post, markdown_frontmatter
from ai_stack.topic_groups import evidence_subjects
from processor.reading_guide import passage_id, public_passage, valid_spans, without_promotions
from processor.reading_model import EvidenceRanker

logger = logging.getLogger(__name__)
RULES = Path(__file__).resolve().parents[1] / "config" / "reading-connections.yaml"
EXCLUDE = {"archived", "quarantined", "needs_source_recovery"}
MAX_BRANCHES = 8
CANDIDATES = 40

# Missing task memory and hardware capacity both use the word "memory".
# Drop just that phrase, so a positive mention elsewhere can still count.
_NON_MEMORY = re.compile(
    r"\b(?:(?:without|no|(?:does|do) not (?:use|need|require)) "
    r"(?:(?:using|any|access to|external|persistent|"
    r"long[- ]term|agent|task|explicit|a|separate) ){0,5}"
    r"|(?:GPU|CPU|device|video|shared|physical|host|weight|working set) )memor(?:y|ies)\b"
    r"|(?:无需|不用|不依赖|不使用|没有|不需要)(?:任何|额外|外部|长期|任务|智能体|的){0,5}记忆",
    re.IGNORECASE | re.ASCII,
)


@lru_cache(maxsize=1)
def rules():
    data = yaml.safe_load(RULES.read_text(encoding="utf-8"))
    extra = {k: re.compile(v, re.ASCII | re.IGNORECASE) for k, v in data["connections"].items()}
    return frozenset(data["topics"]), frozenset(data["broad"]), extra


def anchors(title: str, passage: str) -> tuple[frozenset[str], frozenset[str]]:
    """Only concrete, attested topics vote. Neither author nor raw tags can join posts."""
    topics, _, extra = rules()
    title = _NON_MEMORY.sub(".", title)
    body = _NON_MEMORY.sub(".", html.unescape(without_promotions(passage[:1500])))
    headline = set(evidence_subjects([], title, "")) & topics
    found = set(evidence_subjects([], title, body)) & topics
    for label, pattern in extra.items():
        if pattern.search(title):
            headline.add(label)
        elif pattern.search(body):
            found.add(label)
    # Do not count two near-synonyms as two pieces of evidence.
    if "编程助手" in headline or "编程助手" in found:
        headline.discard("AI 编程")
        found.discard("AI 编程")
    return frozenset(headline), frozenset(found | headline)


@dataclass(frozen=True)
class Article:
    stem: str
    title: str
    url: str
    at: datetime
    digest: str
    headline: frozenset[str]
    labels: frozenset[str]
    focus: str

    @classmethod
    def from_passage(
        cls, stem: str, title: str, url: str, date: Any, passage: str, spans: list
    ) -> Article:
        published = datetime.fromisoformat(str(date))
        if published.tzinfo is None:
            published = published.replace(tzinfo=UTC)
        direct, matched = anchors(title, passage)
        start, length = spans[0] if spans else (0, 0)
        focus = html.unescape(passage[start : start + length])
        return cls(stem, title, url, published, passage_id(title, passage), direct, matched, focus)

    @property
    def sample(self) -> str:
        return self.title[:300] + "\n" + self.focus


def reasons(current: Article, past: Article) -> frozenset[str]:
    if (
        past.at >= current.at
        or current.digest == past.digest
        or current.stem == past.stem
        or current.title.casefold().strip() == past.title.casefold().strip()
        or (current.url and past.url == current.url)
        or not past.focus
    ):
        return frozenset()
    shared = current.labels & past.labels
    broad = rules()[1]
    # A user simulator and a physical robotics simulator can both run RL.
    # A shared algorithm alone does not turn them into the same task.
    robotics = {"机器人操作", "机器人仿真", "机械臂"}
    if bool(robotics & current.labels) != bool(robotics & past.labels):
        shared = shared - {"仿真训练"}
    if shared and shared <= broad:
        if not shared & current.headline & past.headline or current.headline - broad:
            return frozenset()
    # A benchmark mentioned only in passing in two abstracts is a weak reason.
    if len(shared) == 1 and not shared & (current.headline | past.headline):
        return frozenset()
    return shared


class History:
    """Shortlist by inverted index, rerank bounded candidates and keep vectors in memory only."""

    def __init__(self, articles: list[Article], model: EvidenceRanker | None = None):
        self.model = model
        self.index: dict[str, list[Article]] = defaultdict(list)
        self.vectors: dict[str, Any] = {}
        for article in articles:
            if article.focus:
                for label in article.labels:
                    self.index[label].append(article)

    def _embed(self, rows: list[Article]) -> None:
        if not self.model:
            return
        missing = [a for a in rows if a.digest not in self.vectors]
        if not missing:
            return
        try:
            vectors = self.model.embed_articles([a.sample for a in missing])
            self.vectors.update((a.digest, v) for a, v in zip(missing, vectors, strict=True))
        except Exception as exc:
            if getattr(self.model, "strict", False):
                raise
            logger.warning("Related articles use topic matching (%s)", type(exc).__name__)
            self.model = None

    def branches(self, current: Article) -> list[list[str]]:
        pool = {a.stem: a for k in current.labels for a in self.index[k]}
        broad = rules()[1]
        ranked = []
        for past in pool.values():
            shared = reasons(current, past)
            if not shared:
                continue

            def priority(label: str, candidate: Article = past) -> float:
                return (
                    2.2 * (label in current.headline)
                    + 1.35 * (label in candidate.headline)
                    - 0.9 * (label in broad)
                    + 6 / (len(self.index[label]) + 6)
                )

            reason = max(sorted(shared), key=priority)
            weight = priority(reason) + min(3, len(shared) - 1) * 1.1
            ranked.append((weight, past.at, past.stem, reason, past))
        candidates = sorted(ranked, reverse=True)[:CANDIDATES]
        if not candidates:
            return []
        self._embed([current, *(item[-1] for item in candidates)])
        choices = []
        for weight, at, stem, label, past in candidates:
            if self.model:
                similarity = float(self.vectors[current.digest] @ self.vectors[past.digest])
                # Scores are specific to GTE's normalized CLS representation.
                # A label found only in a passage needs more semantic support
                # than two articles explicitly about the same technique.
                direct = int(label in current.headline) + int(label in past.headline)
                if similarity < (0.61, 0.58, 0.53)[direct]:
                    continue
                weight += 12 * similarity
            choices.append((weight, at, stem, label, past))
        seen_titles, seen_urls = set(), set()
        selected = []
        for _, at, stem, label, past in sorted(choices, reverse=True):
            if past.title.casefold() in seen_titles or past.url and past.url in seen_urls:
                continue
            seen_titles.add(past.title.casefold())
            seen_urls.add(past.url)
            selected.append((at, [stem, past.digest, label]))
            if len(selected) >= MAX_BRANCHES:
                break
        # A descending time spine is easier to follow than a vector score.
        return [link for _, link in sorted(selected, reverse=True)]


def valid_links(links: Any) -> bool:
    """Keep stale records inert and reject paths, URLs, arbitrary labels and excessive fanout."""
    topics, _, extra = rules()
    if not isinstance(links, list) or len(links) > MAX_BRANCHES:
        return False
    seen = set()
    for row in links:
        if not isinstance(row, list) or len(row) != 3 or not all(isinstance(s, str) for s in row):
            return False
        stem, digest, label = row
        if (
            not re.fullmatch(r"[\w-]{1,180}", stem)
            or not re.fullmatch("[a-f0-9]{64}", digest)
            or stem in seen
            or label not in topics
            and label not in extra
        ):
            return False
        seen.add(stem)
    return True


def load_history(posts: Path, model: EvidenceRanker | None) -> History:
    """Read the previous published inventory once per refresh, before publishing any links."""
    data = posts.parent.parent / "data"
    quality = data / "content_quality.json"
    cache = data / "reading_guides.json"
    if not quality.exists():
        return History([], model)
    pages = json.loads(quality.read_text(encoding="utf-8"))["pages"]
    selections = (
        json.loads(cache.read_text(encoding="utf-8"))["selections"] if cache.exists() else {}
    )
    articles = []
    for path in sorted(posts.glob("*.md")):
        page = pages.get(f"posts/{path.name}")
        if page and page.get("status") in EXCLUDE:
            continue
        doc = path.read_text(encoding="utf-8")
        meta = markdown_frontmatter(doc)
        if (
            not meta
            or meta.get("archived")
            or meta.get("lineage_noindex")
            or meta.get("draft")
            or meta.get("source_capture_mode") == "metadata_only"
            or not meta.get("date")
        ):
            continue
        # The compact quality manifest omits every complete, warning-free
        # rewrite. Reapply its quality gate rather than excluding that source
        # from future trees, or trusting any file missing from the manifest.
        if not page:
            if meta.get("content_mode") != "evidence_backed_rewrite":
                continue
            assessment = analyze_post(doc)
            if assessment.status != "complete" or assessment.warning_reasons:
                continue
        passage = public_passage(meta.get("content_mode", ""), doc)
        title = str(meta.get("title") or "")
        key = passage_id(title, passage)
        hint = meta.get("reading_hint") or {}
        if not isinstance(hint, dict) or (hint and hint.get("digest") != key):
            continue
        spans = hint.get("spans") if hint else selections.get(key)
        if passage and spans and valid_spans(passage, spans):
            articles.append(
                Article.from_passage(
                    path.stem,
                    title,
                    str(meta.get("external_url") or ""),
                    meta["date"],
                    passage,
                    spans,
                )
            )
    return History(articles, model)
