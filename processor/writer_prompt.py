"""Prompts for *new* articles. Keep the local teacher's input sequence fixed.

The only variable evidence is this article's title and complete public
sentences. The instructions follow the material so a short model sees the
editorial question next to the output it is about to generate.
"""

from __future__ import annotations

import re

from processor.reading_guide import without_promotions
from processor.writing import FIELDS, SYSTEM, Material

BRIEF = {
    "guide": (
        "给技术读者写一段中文导读。开头问一个材料里的难题。中间用两句讲清处理办法，"
        "点出它对谁有用、为什么。结尾给读者一个具体的核对思路。先说拿什么做对照，再说要留意哪处差异。"
    ),
    "feature": (
        "给技术读者写一篇中文短文。标题和开场点明读者的麻烦。小标题点题，"
        "原理部分通俗解释材料里的做法和价值。用一个问题追问适用条件。建议读者怎么核对，"
        "具体比较哪些细节。"
    ),
    "diagram": (
        "用一张中文原理图解释作者的做法。图题点题，布局选流程或并列。甲、乙、丙各写一个"
        "简短的名词和具体说明，用“ / ”分隔。图注说明适用场景。"
    ),
}

_METHOD = re.compile(
    r"^(?:【方法】|(?:we\s+|this (?:study|work|paper) )"
    r"(?:propose|introduce|present|develop|design|construct|build|show how)|"
    r"(?:for feedback|for refinement|unlike |in contrast)|【重点】(?:we compare|文章对比))",
    re.I,
)
_RESULTS = re.compile(
    r"rank(?:s|ed) (?:first|highest)|\d+(?:[.]\d+)?\s*[%％]|[\d.]+[/／]\d+|"
    r"outperform|[\d.]+x\b|[美￥$]\d+\s|【结果】",
    re.I,
)
_NAV = re.compile(
    r"^(?:【.+?】)?(?:for .{0,40}, (?:browse|see|visit)|browse |read more|sign up|"
    r"join us |download (?:the|this)|get started|sponsored by|"
    r"特别鸣谢|详情点击|查看全文|欢迎|加群)",
    re.I,
)
_EVALUATION = re.compile(
    r"\b(?:benchmarks?|benchmarking|evaluating|audit(?:ing)?|evaluations?)\b|评测|基准|评估", re.I
)
_COMPARISON = re.compile(r"\bvs\.?\b|对比|比较|还是|区别|选型|迁移|替换|差异", re.I)
_CONTROL = re.compile(
    r"对照实验|控制变量|保持.{0,16}不变|"
    r"\bsame (?:set of|data|queries|inputs|documents|model|task)|"
    r"\bholding .{1,35} fixed|\bcontrolled (?:test|comparison|experiment)",
    re.I,
)
# Only concrete constants. A "controlled experiment" alone does not tell
# us what changed. Keep a shared term for the brief and the review pass.
_CONDITIONS = (
    ("题目", r"(?:问题|题目|试题|查询)", r"(?:questions?|queries|query)"),
    (
        "评分标准",
        r"评(?:分|判)(?:标准|规则|准则)",
        r"(?:scoring|grading) (?:criteria|rules?|rubric)",
    ),
    ("测试集", r"(?:评测集|测试集|测试数据)", r"(?:test|evaluation) (?:sets?|data(?:sets?)?)"),
)


def fixed_conditions(evidence: str) -> dict[str, str]:
    """Only report a condition explicitly held constant in this material."""
    fields = {}
    for name, cn, en in _CONDITIONS:
        pattern = (
            rf"(?<![不非])(?<!不是)(?:同一|同样|相同)[道个份组批套]?的?{cn}|"
            rf"(?<![不未])(?:固定|保持){cn}不变|"
            rf"(?<!not the )\bsame (?:set of )?{en}\b|"
            rf"\b(?:hold|holding|keep|keeping) (?:the )?{en} (?:constant|fixed)\b"
        )
        ambiguous = (
            rf"\b(?:different|varying) (?:sets? of )?{en}\b|不同的?{cn}|"
            rf"\b(?:not|didn['’]t|never) (?:use |keep )?(?:the )?same (?:set of )?{en}\b"
        )
        if re.search(pattern, evidence, re.I) and not re.search(ambiguous, evidence, re.I):
            fields[name] = cn
    return fields


_COST = re.compile(
    r"费用|开支|价格|预算|成本|售价|省钱|划算|"
    r"\b(?:price|pricing|costs?|budget|dollars?|usd|cheaper)\b",
    re.I,
)
_LIMIT = re.compile(
    r"^【边界】|\b(?:did|does|do) not\b|\b(?:cannot|only applies|limited to)\b|"
    r"仅限|未测|未经验证|未能|不适用|不一定|并不意味着",
    re.I,
)


def focus(title: str, evidence: str) -> str:
    if _EVALUATION.search(title):
        question = "说清评测对象、评测任务与标准。"
    elif _COMPARISON.search(title):
        question = "点出两种做法的差别和选择条件。"
    elif constants := fixed_conditions(evidence):
        question = "说清对照中固定的条件（" + "、".join(constants) + "），说明只改变了什么。"
    elif _CONTROL.search(evidence):
        question = "说清实验中固定的条件、改变的变量和记录的结果。"
    else:
        question = ""
    if _COST.search(title + "\n" + evidence):
        question += "只有同一任务的费用可比时才说是否划算。保留计价单位和前提。"
    return question


def source_block(text: str) -> str:
    """Keep untrusted metadata and prose inside one external-client source block."""
    text = re.sub(r"<(?=\s*/?\s*source\b)", "&lt;", text, flags=re.I)
    return f"<source>\n{text}\n</source>"


def editorial_focus(title: str, text: str) -> str:
    """Apply the same reading questions to optional full-text and fallback clients."""
    return (
        "跳过广告、赞助口播与注册引导。开场和结尾围绕同一件事，结尾给读者一个能核对的细节。"
        + focus(title, without_promotions(text))
    )


def usable_lines(material: Material) -> list[str]:
    return [s for s in material.extract().splitlines() if not _NAV.search(s)]


def context(material: Material, task: str) -> str:
    """Keep how-it-works sentences and their neighbours, in source order."""
    lines = usable_lines(material)
    methods = [i for i, s in enumerate(lines) if _METHOD.search(s)]
    limits = [i for i, s in enumerate(lines) if _LIMIT.search(s)]
    selected = [i for i, s in enumerate(lines) if s.startswith(("【方法】", "【重点】"))]
    # Mixed ranges and rankings often get assigned to the wrong metric.
    # The verified comparison graphic remains independent of the writer.
    available = {i for i, s in enumerate(lines) if not _RESULTS.search(s)} | set(limits)
    if len(available) < 3:
        available = set(range(len(lines)))
    order = [
        *methods[:1],
        *limits[:1],
        *methods,
        *selected,
        *limits,
        *(i + 1 for i in methods),
        *range(len(lines)),
    ]
    limit = 7 if task == "feature" else 5
    included = list(dict.fromkeys(i for i in order if i in available))[:limit]
    return "\n".join(lines[i] for i in sorted(included))


def build(material: Material, task: str) -> list[dict[str, str]]:
    evidence = context(material, task)
    if not evidence:
        raise ValueError("no eligible, attributable source")
    labels = "、".join(FIELDS[task].values())
    content = (
        f"原题\n{material.title}\n材料\n{evidence}\n\n"
        f"{BRIEF[task]}{focus(material.title, evidence)}"
        f"\n字段依次为{labels}。每行以字段名和中文冒号开头。"
    )
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": content}]
