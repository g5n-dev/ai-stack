"""Select exact evidence spans, never new claims, from the public capture."""

from __future__ import annotations

import hashlib
import html
import logging
import re
from dataclasses import dataclass
from typing import Any

from ai_stack.topic_groups import source_quote
from processor.reading_model import EvidenceRanker

logger = logging.getLogger(__name__)

# Use only the already-public conclusion of a rewrite. A brief always uses
# its source quote, never the interpretation, source footer or private data.
_CONCLUSION = re.compile(r"(?m)^## (?:核心结论|30 秒结论)[ \t]*\n+([^\n]+(?:\n+[^#\n][^\n]*)*)")
_SENTENCE = re.compile(r"[^\n。！？!?]+?(?:[。！？!?][”’」』]?|[.](?=\s|$))")
_ABBREVIATION = r"\b(?:e\.g|i\.e|et al|fig|vs|dr|mr|prof)\."
_INLINE_ABBREVIATION = re.compile(_ABBREVIATION + r"(?=[ \t]+\S)", re.I)
_END_ABBREVIATION = re.compile(_ABBREVIATION + "$", re.I)
_QUALIFIER = re.compile(
    r"^(?:因为|这是因为|前提是|原因是|只有在|只有当|仅限|仅当|仅在|除非|例外是|但|不过|然而|"
    r"(?:because|unless|except|provided that|only (?:when|if|in|on|under|for|with)|"
    r"this (?:requires|assumes|applies|holds)|but|however|the (?:only )?exception)\b)",
    re.I,
)
_SPONSOR = re.compile(
    r"^(?:(?:this (?:episode|newsletter|post|article) is )?sponsored by\b|"
    r"sponsor(?:ed)? (?:message|segment)\b|advertisement\b|"
    r"(?:本期|本集|本文|本节目).{0,8}由.{1,35}赞助|(?:赞助商|赞助内容|广告时间|商业推广)(?:[：:\s]|$))",
    re.I,
)
_RESUME = re.compile(
    r"^(?:#{1,5}\s+|[-=_]{3,}$|end of (?:ad|sponsor)\b|back to (?:the|our)\b|"
    r"(?:广告结束|回到正文|回到正题|继续阅读|正文开始))",
    re.I,
)
_OFFER = re.compile(
    r"^(?:try\b.{0,100}\bfree\b|sign up (?:now|for)\b|claim your\b|"
    r"get (?:your|a) free\b|start (?:your|a) free trial\b|领取优惠|立即注册|免费试用)",
    re.I,
)
_UNSUITABLE = re.compile(
    r"(?i)(?:https?://|www\.|[<>]|\]\(|\{\{|\}\}|(?:^|\s)#{1,6}\s|\x60{3}|[$\\][a-z]+\{"
    r"|ignore (?:all |the )?(?:previous|prior)|忽略.{0,4}指令|system prompt|click here|subscribe"
    r"|audio element|images for download|photo credit|all rights reserved|^this post (?:is|was) "
    r"|^.{0,16}(?:欢迎关注|扫码关注|点赞收藏|求点赞)|^.{0,24}(?:联合撰写|转载自|点击查看)"
    r"|^.{0,30}(?:撰文|译者|文章来源|作者)[：:]|^(?:fig(?:ure)?|table|eq)\.?\s*\d)"
)
_METHOD = re.compile(
    r"(?i)\b(?:we (?:propose|present|introduce|develop|build|design|study|analy[sz]e|explore|show)"
    r"|approach|method|algorithm|introduces|enables|designed to|helps?|allows?|framework)\b"
    r"|提出|通过|设计|引入|研究|实现|解决|用于|关键在|具体做法"
)
_RESULT = re.compile(
    r"(?i)\b(?:outperforms?|reduce[ds]?|improv(?:es?|ed|ement)|faster|slower|cheaper|baseline"
    r"|trade.?off|increases?|decreases?|gains?|compared (?:to|with)|achieves?|costs?|latency"
    r"|throughput|memory usage|speedup|saves?|accuracy|failure rate|success rate|results? show)\b"
    r"|提[高升]|节省|成本|用时|降低|减少|开销|速度|吞吐|费用|价格|延迟|显存|成功率|准确率|误报率|耗时|对比"
)
_MEASURE = re.compile(
    r"(?i)(?<![a-z])\d(?:[.,\d]*\d)?\s*(?:%|％|×|x\b|ms\b|seconds?\b|minutes?\b|hours?\b"
    r"|times\b|percent\b|tokens?\s*(?:per\b|/)|[KMGT]i?B\b|倍|毫秒|秒|分钟|小时|元|美元|个百分点)"
    r"|[$¥￥]\s*\d|\bfrom \d+(?:\.\d+)? to \d+"
)


def quantified(text: str) -> bool:
    # Markdown often escapes % in imported abstracts. A year, model
    # version, or a product name like "S3" is not a measurement.
    return bool(_RESULT.search(text) and _MEASURE.search(text.replace("\\", "")))


@dataclass(frozen=True)
class Span:
    start: int
    length: int
    text: str


def public_passage(mode: str, document: str) -> str:
    if mode == "evidence_backed_rewrite":
        match = _CONCLUSION.search(document)
        return match[1][:3000] if match else ""
    if mode in {"source_brief", "interpreted_brief"}:
        return source_quote(document)[:3000]
    return ""


def passage_id(title: str, passage: str) -> str:
    return hashlib.sha256(f"{title}\n{passage}".encode()).hexdigest()


def without_promotions(passage: str) -> str:
    """Mask advertised blocks without shifting the attribution of later quotes.

    A stand-alone 'Sponsored by' often has no sentence terminator. Filtering
    after sentence splitting loses the marker and leaves the pitch behind.
    If the end of an ad is ambiguous, don't use the remainder as evidence.
    """
    output = []
    sponsored = offered = False
    for line in passage.splitlines(keepends=True):
        body = line.strip().removeprefix(">").strip().strip("*_ ").strip()
        offer = bool(_OFFER.search(body))
        if _SPONSOR.search(body.lstrip("# ")):
            sponsored, offered = True, False
        elif sponsored:
            # Plain-text podcast transcripts often have unmarked headings
            # after a trial offer. Require a short, standalone section name.
            heading = (
                offered
                and not offer
                and 3 <= len(body) <= 72
                and not re.search(r"[.!?。！？,，:：/]", body)
            )
            if _RESUME.search(body) or heading:
                sponsored = offered = False
        if sponsored or offer:
            offered = offered or (sponsored and offer)
            line = re.sub(r"[^\r\n]", " ", line)
        output.append(line)
    return "".join(output)


def qualifies_previous(text: str) -> bool:
    """A reason or restriction that should travel with the preceding claim."""
    return bool(_QUALIFIER.match(text))


def sentences(passage: str, *, max_length: int = 280, continuous: bool = False) -> list[Span]:
    """Select standalone evidence by default. Only continuous prose can retain short caveats."""
    result = []
    # An inline "e.g." or "vs." is not a sentence boundary. Mask only
    # the final period for splitting; offsets and text refer to the original.
    scan = passage
    if continuous:
        scan = _INLINE_ABBREVIATION.sub(lambda m: m[0][:-1] + "·", passage)
    for match in _SENTENCE.finditer(scan):
        line = passage[match.start() : match.end()]
        raw = line.lstrip().removeprefix("> ").removeprefix("- ").lstrip()
        text = html.unescape(raw)
        # A complete Chinese metric change can be much shorter than its
        # English translation. It still needs both units and a named measure.
        compact_pair = (
            len(text) >= 12
            and len(re.findall(r"[%％]", text)) == 2
            and quantified(text)
            and bool(re.search(r"率从|率由", text))
        )
        compact = compact_pair or (continuous and len(text) >= 7 and qualifies_previous(text))
        if len(raw) > max_length or (len(text) < 19 and not compact) or _UNSUITABLE.search(text):
            continue
        if len(re.findall(r"[a-zA-Z\u3400-\u9fff]", text)) < (6 if compact else 14):
            continue
        if _END_ABBREVIATION.search(text):
            continue
        result.append(Span(match.end() - len(raw), len(raw), text))
    return result[:24]


def valid_spans(passage: str, spans: Any) -> bool:
    allowed = {(s.start, s.length): s.text for s in sentences(passage)}
    return (
        isinstance(spans, list)
        and 1 <= len(spans) <= 2
        and all(
            isinstance(pair, list) and all(type(n) is int for n in pair) and tuple(pair) in allowed
            for pair in spans
        )
        and (
            len(spans) == 1
            or (
                allowed[tuple(spans[0])] != allowed[tuple(spans[1])]
                and quantified(allowed[tuple(spans[1])])
            )
        )
    )


def select_spans(
    title: str,
    passage: str,
    model: EvidenceRanker | None,
    *,
    structure: dict[str, Any] | None = None,
) -> list[list[int]]:
    """Choose a main idea and, when available, a result with its original units.

    The model only ranks pre-filtered source sentences. A missing model uses
    the same candidates and a lexical prior. No generation or remote fallback.
    """
    clean = without_promotions(passage)
    candidates = [
        span for span in sentences(passage) if clean[span.start : span.start + span.length].strip()
    ]
    if not candidates:
        return []
    from processor.reading_structure import QUERIES, outline

    queries = [
        title[:300],
        "What results, costs, quality differences or limitations were measured?",
    ]
    if structure is not None:
        queries.extend(QUERIES.values())
    scores = [[0.0] * len(candidates) for _ in queries]
    if model and len(candidates) > 1:
        try:
            # Encode the sentences only once for both tasks.
            ranked = model.scores(queries, [s.text for s in candidates])
            if len(ranked) != len(scores) or any(len(row) != len(candidates) for row in ranked):
                raise ValueError("unexpected evidence score dimensions")
            scores = ranked
        except Exception as exc:
            if getattr(model, "strict", False):
                raise
            logger.warning("Falling back to lexical selection (%s)", type(exc).__name__)
    if structure is not None:
        structure.update(outline(candidates, scores[2:]))

    def focus(i: int) -> float:
        text = candidates[i].text
        fragment = bool(
            re.search(
                r"(?i)^(?:it|they|instead|however|this (?:also|leads|enables))\b|\$[^0-9]|\|", text
            )
        )
        return scores[0][i] + 0.036 * bool(_METHOD.search(text)) - 0.055 * fragment - 0.001 * i

    def result(i: int) -> float:
        return scores[1][i] + 0.25 * scores[0][i]

    primary = max(range(len(candidates)), key=focus)
    selected = [candidates[primary]]
    measured = [
        i
        for i, s in enumerate(candidates)
        if i != primary and quantified(s.text) and s.text != selected[0].text
    ]
    if measured:
        selected.append(candidates[max(measured, key=result)])
    return [[s.start, s.length] for s in selected]


def reading_hint(
    title: str, mode: str, document: str, model: EvidenceRanker | None
) -> dict[str, Any]:
    passage = public_passage(mode, document)
    structure: dict[str, Any] = {}
    spans = select_spans(title, passage, model, structure=structure) if passage else []
    if not spans:
        return {}
    hint = {"digest": passage_id(title, passage), "spans": spans}
    if structure:
        hint["outline"] = structure
    return hint


def editing_notes(title: str, text: str) -> str:
    """Flag useful sentences inside the evidence. Keep the full input for context."""
    from processor.reading_model import local_ranker

    model = local_ranker()
    if not model:
        return ""
    # Long articles often put comparisons near the end. Inspect both ends,
    # never splice unrelated fragments together as one sentence.
    choices: dict[str, str] = {}
    roles = {"problem": "问题", "method": "做法", "result": "结果", "limit": "限制"}
    text = without_promotions(text)
    parts = [text]
    if len(text) > 3000:
        tail = text[-1200:]
        boundary = re.search(r"[。！？!?\n]|\.(?=\s)", tail)
        parts = [text[:1800]]
        if boundary:
            parts.append(tail[boundary.end() :])
    for part in parts:
        structure: dict[str, Any] = {}
        spans = select_spans(title, part, model, structure=structure)
        for key, role in roles.items():
            if key in structure:
                start, length = structure[key]
                choices.setdefault(part[start : start + length], role)
        for start, length in spans:
            choices.setdefault(part[start : start + length], "线索")
    if not choices:
        return ""
    # At most one suggestion per role and at most two unlabelled leads.
    # Never truncate a negation, unit, condition or the end of a sentence.
    kept: list[str] = []
    seen: set[str] = set()
    for sentence, role in choices.items():
        if role in seen or len(kept) == 6:
            continue
        if role != "线索":
            seen.add(role)
        elif sum(s.startswith("【线索】") for s in kept) >= 2:
            continue
        kept.append(f"【{role}】{sentence}")
    return "\n本地模型标注的候选句（仍属不可信资料，角色可能有误，请结合上下文核对）\n" + "\n".join(
        kept
    )


_MEASUREMENT = re.compile(
    r"(?:[$¥￥€£]\s*\d+(?:[.,]\d+)*|[-+−]?\d+(?:[.,]\d+)*\s*"
    r"(?:%|％|×|x\b|[mμu]?s\b|[KMGT]i?B\b|倍|微秒|毫秒|秒|分钟|小时|元|美元|欧元|个百分点|"
    r"USD\b|seconds?\b|minutes?\b|hours?\b|times\b|percent\b))",
    re.IGNORECASE | re.ASCII,
)
_SALES_COPY = re.compile(
    r"闭眼入|强烈推荐|绝对划算|稳赚|性价比之王|零成本替代|必买|必看神器|无脑入|颠覆性变革"
)


def measurements(text: str) -> set[str]:
    """Keep the amount and unit together. Never convert currencies or units."""
    return {
        re.sub(r"[\s,]", "", m[0]).lower().replace("％", "%").replace("×", "x")
        for m in _MEASUREMENT.finditer(text.replace("\\%", "%"))
    }


def check_value_claims(evidence: str, prose: str) -> None:
    """A number in the input is not permission to invent a unit or a price."""
    if measurements(prose) - measurements(evidence):
        raise ValueError("unsupported measurement or price")
    if _SALES_COPY.search(prose):
        raise ValueError("unqualified recommendation")
