"""A short reading path assembled exclusively from verified public sentences."""

from __future__ import annotations

import re
from typing import Any

from processor.reading_guide import Span, sentences

QUERIES = {
    "problem": "What problem, challenge or shortcoming motivates this work?",
    "method": "What method, design, or implementation does the author propose?",
    "result": "What results did experiments or observations demonstrate?",
    "limit": "What are the limitations, exceptions or remaining risks?",
}
_CUES = {
    "problem": re.compile(
        r"(?i)\b(?:challenges?|shortcomings?|problem|bottleneck|"
        r"remains? (?:unclear|unknown|difficult|open|underexplored)"
        r"|struggles? (?:with|to)|often (?:fail|suffer)|it "
        r"is (?:unclear|difficult)|difficulty|little is known"
        r"|open question|existing (?:methods|models|approaches|systems)|can we|how (?:do|can|to)"
        r"|can make .{1,60} fail|the hard part|remains? (?:poorly|largely)|complicate[sd]?|"
        r"lack of|suffers? from|is difficult|are difficult|faces? (?:a |several )?challenges?)\b"
        r"|^(?:[Ww]hy|[Cc]an|[Dd]o(?:es)?|[Ii]s|[Aa]re|[Ww]hat|[Hh]ow)\b.{14,}\?$"
        r"|挑战|痛点|难点|困境|如何|能否|能不能|怎么办|瓶颈|难以|现有.{0,15}(?:缺乏|不足|往往|无法|面临)|问题在于"
    ),
    "method": re.compile(
        r"(?i)\b(?:we (?:propose|present|introduce|develop|"
        r"build|construct|design|study|analy[sz]e|explore|"
        r"investigate|evaluate|train|test|implement|collect|address|formulate|adapt|apply|use|measure|audit|"
        r"compare|derive|conduct|define|examine|exploit|demonstrate how)"
        r"|(?:rule|approach|algorithm|method|model) "
        r".{0,70}is (?:developed|proposed|designed|evaluated)"
        r"|our (?:approach|method|algorithm|framework|system|architecture)|designed to|introduces|"
        r"this (?:paper|work|study|post) (?:describes|"
        r"proposes|introduces|presents|explores|examines))\b"
        r"|提出|设计了|构建了|引入|实现了|采用|做法是|工作原理|通过.{2,48}(?:实现|生成|完成|构建)|我们(?:用|把|将|在|对|尝试)"
    ),
    "result": re.compile(
        r"(?i)\b(?:we (?:show|find|found|observe|demonstrate|report)"
        r"|(?:experiments?|results?|analysis|evaluation|findings?) "
        r"(?:show|demonstrate|confirm|reveal|suggest|indicate)s?"
        r"|(?:central|main|key) finding|outperforms?|achieves?|surpasses?|yields?|"
        r"(?:reaches?|attains?) \d|improves? (?:sample efficiency|performance|accuracy)"
        r"|(?:improves?|reduces?|increases?|raises?|lowers?|"
        r"improved|reduced|raised|decreased) [^.]{0,60}(?:from|by|to) \d)\b"
        r"|实验(?:表明|显示|结果|发现)|(?:我们|作者)发现|结果(?:表明|显示)|实测|测试中|提升了|降低了|节省了|提高了"
        r"|(?:延迟|耗时|成本|准确率|用时|开销|速度)从.{0,30}\d.{0,10}(?:提升|下降|缩短|提高|降低|减少)[到至]\s*\d"
    ),
    "limit": re.compile(
        r"(?i)\b(?:still (?:fail|struggle|suffer)|remains? (?:limited|a challenge)|"
        r"(?:our|this) (?:method|approach|system|model|study|"
        r"work) (?:fails|assumes|requires|cannot|is limited)"
        r"|at (?:the )?(?:expense|cost) of|is restricted to|does not generalize|is limited to|"
        r"(?:however|yet|but|although),? .{0,72}?(?:fail|"
        r"limited|suffer|unreliable|remains?|cannot|struggle)\w*"
        r"|limitations? (?:of our|include)|trade-?offs?)\b"
        r"|(?:但|不过|然而).{0,50}(?:仍|依然|无法|只有|未能|难以|需要|受限)|仍(?:然|需|有|会)|局限在于|代价是|仅适用于|尚未"
    ),
}
_HYPOTHETICAL = re.compile(
    r"(?i)\b(?:aims? to|could|would|hypothesi[sz]e|will|goal is|expect to|potential to|projected|"
    r"previous work|prior work|existing approaches|instead "
    r"of|whether)\b|预计|有望|预测|可能|希望|目标是|未来|如果|能否|[？?]"
)
_PAIR = re.compile(
    r"(?i)(?:\bfrom |从|由)\s*(\d{1,3}(?:\.\d{1,3})?)\s*[%％]\s*"
    r"(?:to|(?:上升|下降|提升|降低|提高|增长|减少|增|升|降)?[到至])\s*(\d{1,3}(?:\.\d{1,3})?)\s*[%％]"
)
_METRIC = {
    "准确率": r"\baccuracy\b|准确率",
    "成功率": r"\b(?:success(?: rate)?|test-pass rate)\b|成功率|通过率",
    "召回率": r"\brecall\b|召回率",
    "问题解决率": r"\bresolve rate\b|解决率",
    "违规率": r"\bviolation rate\b|违规率",
    "合规率": r"\bcompliance\b|合规率",
}
_DIRECTION = re.compile(
    r"(?i)\b(?:improves?|reduces?|increases?|raises?|lowers?|drops?|falls?|rises?|raised|improved|"
    r"reduced|decreased|increased|boosts?|fell|rose|decreases?|cuts?)\b|上升|下降|提升|降低|提高|增长|减少|增至|升至|降至"
)

# A single percentage is only useful with a metric and the test it belongs
# to. Match them together, without guessing the scope from another sentence.
_RATE = r"(?P<value>\d{1,3}(?:\.\d{1,3})?)\s*[%％]"
_SCOPE = r"(?P<scope>(?-i:[A-Z][A-Za-z0-9_-]{1,42}(?:\.[A-Za-z0-9]+)*))"
_SCORE_NAMES = {
    "accuracy": "准确率",
    "success rate": "成功率",
    "recall": "召回率",
    "precision": "精确率",
}
_RATE_NAME = "(?P<metric>" + "|".join(_SCORE_NAMES) + ")"
_RATE_SUFFIX = (
    r"\s+(?:on|in) (?:the )?(?:(?:all )?(?:\d+|two|three|four|five) suites of )?"
    + _SCOPE
    + r"(?: (?:benchmark|dataset|test set))?(?=\s*(?:[,;.](?:\s|$)|$))"
)
_SCOPED_RESULTS = (
    re.compile(
        r"\b(?:achieves?|achieved|reports?|reported|attains?|attained)"
        r"\s+(?:an? )?" + _RATE + r"\s+" + _RATE_NAME + _RATE_SUFFIX,
        re.I,
    ),
    re.compile(
        r"\b(?:achieves?|achieved|reports?|reported|attains?|attained)"
        r"\s+(?:an? )?" + _RATE_NAME + r"\s+of\s+" + _RATE + _RATE_SUFFIX,
        re.I,
    ),
    re.compile(
        r"在\s*" + _SCOPE + r"\s*(?:数据集|基准|测试集)?(?:上|中)(?:的|，)?\s*"
        r"(?P<metric>准确率|成功率|召回率|精确率)(?:为|达到|达)\s*"
        + _RATE
        + r"(?=[，。、；）\s]|$)"
    ),
)
_UNCERTAIN_RATE = re.compile(
    r"\b(?:not|no|never|may|might|approximately|about|nearly|up to|at least|at most|"
    r"predicts?|estimate[sd]?|baseline|previously|respectively)\b|"
    r"[不未约]|至多|至少|接近|超过|预估|此前|以往|基线|分别",
    re.I,
)


def reported_rate(text: str) -> list[str]:
    """Return a measured level, never a delta, range, target or ranking."""
    text = text.replace("\\%", "%")
    if (
        len(re.findall("[%％]", text)) != 1
        or _HYPOTHETICAL.search(text)
        or _UNCERTAIN_RATE.search(text)
        or _DIRECTION.search(text)
    ):
        return []
    for pattern in _SCOPED_RESULTS:
        match = pattern.search(text)
        if match and float(match["value"]) <= 100:
            scope = match["scope"]
            # End at a clause boundary. Otherwise a subset or the next
            # name in a list can turn into a result for the whole suite.
            if (
                len(scope) > 48
                or not re.search("[A-Z0-9]", scope[1:])
                or re.match(
                    r"\s*[,，、]\s*(?:[A-Z]|and\b|or\b|on\b|仅|在)",
                    text[match.end() :],
                )
            ):
                return []
            metric = match["metric"].lower()
            return [_SCORE_NAMES.get(metric, metric), match["value"], scope]
    return []


def comparison(text: str) -> list[str]:
    """Require one directed change in a named metric, with both units explicit."""
    text = text.replace("\\%", "%")
    pair = _PAIR.search(text)
    if (
        not pair
        or _HYPOTHETICAL.search(text)
        or not _DIRECTION.search(text)
        or len(re.findall("[%％]", text)) != 2
        or re.search(
            r"(?i)\b(?:not|no|range[sd]?|ranging|varies|between|might|may)\b|[负不未]|区间|范围",
            text,
        )
    ):
        return []
    labels = [
        name for name, pattern in _METRIC.items() if re.search(pattern, text[: pair.start()], re.I)
    ]
    if len(labels) != 1 or max(map(float, pair.groups())) > 100:
        return []
    return [labels[0], *pair.groups()]


def eligible(role: str, text: str) -> bool:
    if role == "result":
        if _HYPOTHETICAL.search(text):
            return False
        if comparison(text) or reported_rate(text):
            return True
    return bool(_CUES[role].search(text))


def outline(candidates: list[Span], scores: list[list[float]]) -> dict[str, Any]:
    """Rank eligible lines within a role. Use each sentence at most once."""
    used: set[str] = set()
    sections: dict[str, Any] = {}
    for role in ("result", "method", "limit", "problem"):
        row = scores[list(QUERIES).index(role)] if scores else []
        choices = []
        for i, line in enumerate(candidates):
            if line.text in used or not eligible(role, line.text):
                continue
            priority = -0.003 * i if role in {"problem", "method"} else 0.002 * i
            if role == "result" and comparison(line.text):
                priority = 1.0
            elif role == "result" and reported_rate(line.text):
                priority = 0.8
            choices.append(((row[i] if row else 0) + priority, i))
        if choices:
            line = candidates[max(choices)[1]]
            used.add(line.text)
            sections[role] = [line.start, line.length]
            if role == "result" and (pair := comparison(line.text)):
                sections["compare"] = pair
            elif role == "result" and (rate := reported_rate(line.text)):
                sections["rate"] = rate
    if len(used) < 2 and not ("compare" in sections or "rate" in sections):
        return {}
    return {key: sections[key] for key in [*QUERIES, "compare", "rate"] if key in sections}


def valid_outline(passage: str, sections: Any) -> bool:
    if not isinstance(sections, dict) or sections.keys() - {*QUERIES, "compare", "rate"}:
        return False
    if not sections:
        return True
    choices = {(s.start, s.length): s.text for s in sentences(passage)}
    used = set()
    for role, pair in sections.items():
        if role in {"compare", "rate"}:
            continue
        if not isinstance(pair, list) or len(pair) != 2 or not all(type(x) is int for x in pair):
            return False
        text = choices.get(tuple(pair))
        if not text or text in used or not eligible(role, text):
            return False
        if role == "result" and sections.get("compare", []) != comparison(text):
            return False
        # Older archives have just the span. The optional rate must be
        # re-derivable byte for byte wherever it is present.
        if role == "result" and "rate" in sections and sections["rate"] != reported_rate(text):
            return False
        used.add(text)
    if "compare" in sections:
        return bool(sections["compare"]) and "result" in sections and "rate" not in sections
    if "rate" in sections:
        return bool(sections["rate"]) and "result" in sections
    return len(used) >= 2
