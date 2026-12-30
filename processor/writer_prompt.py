"""Prompts for *new* articles. Keep the local teacher's input sequence fixed.

The only variable evidence is this article's title and complete public
sentences. The instructions follow the material so a short model sees the
editorial question next to the output it is about to generate.
"""

from __future__ import annotations

import re

from processor.reading_guide import without_promotions
from processor.reading_structure import reported_rate
from processor.writing import FIELDS, SYSTEM, Material

BRIEF = {
    "guide": (
        "写三行中文科普导读。问题从读者遇到的具体困难切入，简短自然。"
        "解读用一句白话回答，讲清楚作者对什么做了什么，有什么用。"
        "取舍指出谁值得读、可以对照原文核对哪个条件、为什么。"
    ),
    "feature": (
        "给好奇的读者写一篇通俗的中文科技短文。标题要具体。开场用一句读者会问的话点出难题。"
        "拟一个短小标题。原理直接回答，按原文解释做法，保留先后顺序和限制条件。"
        "追问一个影响选择的问题。建议点出适合的读者和理由，告诉他回原文核对什么。"
        "每段提供新信息，场景和做法都要有材料支持。"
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
    r"outperform|[\d.]+x\b|[美￥$]\d+\s|state[- ]of[- ]the[- ]art",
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
        # An answer meant for "a different question" may still occur
        # during a comparison on "the same set of queries". Distinguish
        # a distractor inside a set from a change of the test set itself.
        conflict = rf"\b(?:different|varying) (?:sets? of )?{en}\b|不同的?{cn}"
        if name == "题目" and re.search(
            rf"\bsame set of {en}\b|(?:同一|相同)[批组套]的?{cn}", evidence, re.I
        ):
            conflict = (
                rf"\b(?:different|varying) (?:sets? of {en}|questions|queries|"
                rf"(?:question|query) sets?)\b|不同的?(?:一?[批组套]{cn}|{cn}集)"
            )
        ambiguous = (
            rf"{conflict}|"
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
_ASSESSOR = re.compile(
    r"\b(?:assessed|measured|annotated|evaluated|classified|scored|graded|judged)"
    r"\s+(?:using|with|via)\s+|(?:评分|标注|测量|分类|评估)(?:时)?(?:采用|使用)\s*",
    re.I,
)
_TOOL = re.compile(
    r"(?:(?:zero[- ]shot|fine[- ]tuned|pre[- ]?trained)\s+)?"
    r"((?=[a-zA-Z0-9_.-]*[A-Z])[a-zA-Z][a-zA-Z0-9_-]{2,}(?:\.[a-zA-Z0-9]+)*)"
)
_NEXT_TOOL = re.compile(r"\s*(?:[，,、]\s*(?:and\s+)?|and\s+|[和与及])\s*")
_CHOICE = re.compile(
    r"(?:记录|观察|统计|检查)[^。？！\n，]{0,16}(?:选择|改选|选了哪)|"
    r"\b(?:record|track|observe)(?:s|ed|ing)?\s+(?:the )?(?:\w+[’']?s? ){0,3}choices?\b",
    re.I,
)
_POINTS = re.compile(
    r"得分|分数|分值|打分|评分高低|\b(?:scores?|points?|ratings?)\b", re.I
)
_CORRECTNESS = re.compile(
    r"正确|准确率|标准答案|参考答案|对错|答对|答错|选对(?!象|照)|选错|"
    r"\b(?:correct(?:ness)?|incorrect|ground[- ]truth|right answer|"
    r"reference answers?|accurac(?:y|ies))\b", re.I
)
_NEGATED = re.compile(
    r"没有|不(?:指|用|是|看|做|记录|判断|评|检查|考察|代表|涉及|衡量|计算|存在|提供)|"
    r"并非|无(?:需|法|分数|得分|标准|参考)|未(?:测|评|记录|核对|提供|给出|设|计算)|"
    r"\b(?:no|not|never|without|neither|nor|unavailable)\b|n['’]t\b", re.I
)


def _affirmed(pattern: re.Pattern, evidence: str) -> bool:
    # "No score or answer key was available" supplies neither measurement.
    return any(
        pattern.search(part) and not _NEGATED.search(part)
        for part in re.split(r"[，,。；;!！?？\n]|\.\s", evidence)
    )


def records_choice_only(evidence: str) -> bool:
    """Choosing a response is a different measurement from assigning a score."""
    return bool(_CHOICE.search(evidence) and not _affirmed(_POINTS, evidence))


def checks_correctness(evidence: str) -> bool:
    """An observed preference need not have a right answer."""
    return _affirmed(_CORRECTNESS, evidence)


_TESTED_ACTOR = re.compile(
    r"\b(?:evaluated|tested|benchmarked) (?:AI |software |coding |editing )?"
    r"(?:agents?|assistants?)\b|"
    r"\b(?:benchmark(?:s|ing)?|evaluate[ds]?|test(?:s|ed)?) "
    r"(?:(?:the|several|\d+|one|two|three|four|five|six|seven|eight|nine|ten|"
    r"AI|software|coding|editing) ){0,3}(?:agents?|assistants?)\b|"
    r"被(?:测|评测|评估)的?(?:智能体|助手)|评测对象是(?:智能体|助手)",
    re.I,
)
_PROMPT_INPUT = re.compile(
    r"\b(?:generated|synthesized|produced|created) (?:from|using|with) "
    r"(?:[\w-]+ ){0,4}prompts?\b|"
    r"\b(?:use[ds]?|using|give[ns]?) (?:[\w-]+ ){0,4}prompts? to (?:generate|create|synthesize)|"
    r"(?:根据|通过|使用|输入|给定)[^。！？\n]{0,14}提示词[^。！？\n]{0,8}(?:生成|合成)",
    re.I,
)
_PROMPT_RECOVERY = re.compile(
    r"\bprompt (?:recovery|inversion|extraction)|"
    r"\b(?:extract|infer|recover|reconstruct)(?:s|ed|ing)? (?:\w+ ){0,4}prompts?\b|"
    r"(?:反推|提取|还原|恢复|推断|重建)(?:出|原始|输入){0,2}提示词",
    re.I,
)


def evaluates_agents(evidence: str) -> bool:
    return any(
        not re.search(
            r"(?:\bnot|\bnever|\bno|n['’]t)\s+(?:(?:yet|directly|actually)\s+)?$|"
            r"(?:未|并未|不曾|从未|没有)$",
            evidence[:match.start()], re.I
        )
        for match in _TESTED_ACTOR.finditer(evidence)
    )


def uses_input_prompts(evidence: str) -> bool:
    return bool(_PROMPT_INPUT.search(evidence) and not _PROMPT_RECOVERY.search(evidence))


def _named_tools(pattern: re.Pattern[str], evidence: str) -> set[str]:
    """Collect only proper names immediately following a stated role."""
    names = set()
    for match in pattern.finditer(evidence):
        start = match.end()
        while tool := _TOOL.match(evidence, start):
            names.add(tool[1].lower())
            more = _NEXT_TOOL.match(evidence, tool.end())
            if not more:
                break
            start = more.end()
    return names


def assessment_tools(evidence: str) -> set[str]:
    return _named_tools(_ASSESSOR, evidence)


_GENERATOR = re.compile(
    r"\b(?:generated|synthesized|produced|created)\s+(?:by|using|with|via)\s+|"
    r"(?:生成|合成)(?:时)?(?:使用|采用)\s*",
    re.I,
)


def generation_tools(evidence: str) -> set[str]:
    """Allow a dual role only when the passage itself names a generator."""
    names = _named_tools(_GENERATOR, evidence)
    for tool in re.finditer(
        r"(?<![a-zA-Z0-9_-])([a-zA-Z][a-zA-Z0-9_.-]{2,})\s*"
        r"(?:\b(?:generates?|produces?|creates?|synthesizes?)\b|(?:负责|来)?(?:生成|合成))",
        evidence,
    ):
        names.add(tool[1].lower())
    return names


def focus(title: str, evidence: str) -> str:
    if _EVALUATION.search(title):
        question = "选一项具体任务，讲清谁接受评测、按什么标准检查。"
    elif _COMPARISON.search(title):
        question = "点出两种做法的差别和选择条件。"
    else:
        question = ""
    if constants := fixed_conditions(evidence):
        question += "说清对照中固定的条件（" + "、".join(constants) + "），说明只改变了什么。"
    elif _CONTROL.search(evidence):
        question += "说清实验中固定的条件、改变的变量和记录的结果。"
    if records_choice_only(evidence):
        question += "观察的是选择。对照前后选中了哪一项，检查有没有改选。"
    if assessment_tools(evidence):
        question += "评分工具负责检查，接受评测的是另一方。"
    if evaluates_agents(evidence):
        question += "受测的是智能体。分清它接到的任务和交付的作品。"
    if uses_input_prompts(evidence):
        question += "提示词是生成前的输入。先说输入，再说产物。"
    if any(reported_rate(s) for s in evidence.splitlines() if s.startswith("【结果】")):
        question += "提到百分比时，把指标和测试集写在同一句。"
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


def without_roles(text: str) -> str:
    """Remove the editor's outline labels, including those on English sentences."""
    return re.sub(r"(?m)^【(?:问题|方法|重点|结果|边界)】", "", text)


def context(material: Material, task: str) -> str:
    """Keep how-it-works sentences and their neighbours, in source order."""
    lines = usable_lines(material)
    methods = [i for i, s in enumerate(lines) if _METHOD.search(s)]
    limits = [i for i, s in enumerate(lines) if _LIMIT.search(s)]
    results = [
        i for i, s in enumerate(lines)
        if s.startswith("【结果】") and (not _RESULTS.search(s) or reported_rate(s))
    ]
    selected = [i for i, s in enumerate(lines) if s.startswith(("【方法】", "【重点】"))]
    # Mixed ranges and rankings often get assigned to the wrong metric.
    # The verified comparison graphic remains independent of the writer.
    available = {i for i, s in enumerate(lines) if not _RESULTS.search(s)} | set(limits)
    available.update(results)
    if len(available) < 3:
        available = set(range(len(lines)))
    order = [
        *methods[:1],
        *limits[:1],
        *results[:1],
        *methods,
        *selected,
        *limits,
        *(i + 1 for i in methods),
        *range(len(lines)),
    ]
    limit = 7 if task == "feature" else 5
    included = list(dict.fromkeys(i for i in order if i in available))[:limit]
    return "\n".join(lines[i] for i in sorted(included))


def source_lines(material: Material, task: str) -> list[str]:
    """Count only distinct source sentences that can actually fit this prompt."""
    excerpt = without_roles(context(material.for_writing(), task))
    return list(dict.fromkeys(" ".join(s.split()) for s in excerpt.splitlines() if s.strip()))


def supports_feature(material: Material) -> bool:
    """A long story needs three sentences and about 240 Chinese or 600 English characters."""
    lines = source_lines(material, "feature")
    if len(lines) < 3:
        return False
    text = "".join(lines)
    # Mixed-language abstracts are common. A lone Chinese word should not
    # promote a short English description to a longer writing task.
    cjk = len(re.findall(r"[一-鿿，。！？、；：（）“”]", text))
    return len(text) + 1.5 * cjk >= 600


def instructions(title: str, evidence: str, task: str) -> str:
    labels = "、".join(FIELDS[task].values())
    return (
        f"{BRIEF[task]}{focus(title, evidence)}"
        f"\n字段依次为{labels}。每行以字段名和中文冒号开头。"
    )


# Keep a few ambiguous technical expressions next to their source terms.
# In particular, reflective fine-tuning here does not refer to optics.
_TERMS = {
    r"reflective fine[- ]tuning": "反思式微调",
    r"reflection[- ]guided": "由反思引导",
    r"calibrated to human judg[e]?ment": "参照人的判断进行校准",
    r"false matches": "误匹配",
    r"semantic cache": "语义缓存",
    r"feed[- ]forward": "前馈式",
    r"variable number of": "数量可变的",
    r"end[- ]to[- ]end": "端到端",
    r"recovery trajectories": "纠错过程",
    r"occupational prompts": "职业提示词",
    r"occupation[- ]specific": "特定职业的",
    r"zero[- ]shot": "零样本",
    r"agentic tools": "智能体工具",
    r"confidence threshold": "置信度阈值",
    r"call graph": "调用图",
    r"timestamp": "时间戳",
}


def gloss(text: str) -> str:
    """Annotate the prompt only. Keep the public passage and its spans exact."""
    for phrase, meaning in _TERMS.items():
        text = re.sub(
            rf"\b{phrase}\b(?!\s*[（(])",
            rf"\g<0>（{meaning}）",
            text,
            flags=re.I | re.ASCII,
        )
    return text


def build(material: Material, task: str) -> list[dict[str, str]]:
    evidence = context(material, task)
    if not evidence:
        raise ValueError("no eligible, attributable source")
    excerpt = evidence
    if task == "guide":
        # The outline helps select sentences. Its role names can be mistaken
        # for output fields when echoed immediately before a three-line guide.
        excerpt = without_roles(evidence)
    content = gloss(f"原题\n{material.title}\n材料\n{excerpt}")
    content += "\n\n" + instructions(material.title, evidence, task)
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": content}]
