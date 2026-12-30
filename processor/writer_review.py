"""Publication checks on top of the training contract, independent of the writer.

Language similarity is a topic check, never treated as evidence for a fact.
Only the live refresh needs embeddings. A subsequent build can repeat every
deterministic check against the *visible* passage with the network disabled.
"""

from __future__ import annotations

import hashlib
import html
import json
import math
import re

from processor.reading_guide import measurements
from processor.reading_structure import comparison, reported_rate
from processor.writer_prompt import (
    assessment_tools,
    checks_correctness,
    context,
    evaluates_agents,
    fixed_conditions,
    generation_tools,
    instructions,
    records_choice_only,
    source_lines,
    uses_input_prompts,
    without_roles,
)
from processor.writing import (
    _LATIN,
    _NUMBER,
    _UNSAFE,
    _UNSUITABLE,
    BASE,
    FIELDS,
    REVISION,
    SYSTEM,
    VERSION,
    Material,
    check_draft,
    normalized_measures,
)

# A version number elsewhere in an article does not support a performance
# claim. Check each metric separately even if the draft uses no digits.
_METRICS = [
    (r"延迟|时延", r"\blatenc(?:y|ies)\b|response time|时延|延迟"),
    (
        r"速度|加速|更快|更慢|耗时|(?<![引使调启采应复利停沿])用时(?![间区])|"
        r"省时|节约时间|节省时间|"
        r"(?:完成|推理|执行|生成|处理|运行)时间(?:明显|显著|略有|更|变)?(?:长|短|延长|缩短)",
        r"\b(?:fast\w*|slow\w*|speed\w*|runtime|timing|accelerat\w*)\b|"
        r"run time|inference time|wall.clock|时间|加速|速度|更快|更慢|耗时|用时",
    ),
    (r"吞吐", r"throughput|tokens? (?:per|/)|吞吐"),
    # Readership, downloads and citations describe different activities.
    (
        r"(?:引用|被引)(?:量|次数|频次|数(?!据|字|值))",
        r"\b(?:citations?|cited|cites)\b|引用(?:量|次数|频次|数(?!据|字|值))|被引",
    ),
    (
        r"下载(?:量|次数|数(?!据|字|值))",
        r"\b(?:downloads|download counts?)\b|下载(?:量|次数|数(?!据|字|值))",
    ),
    (r"阅读(?:量|次数)", r"\b(?:readership|reads|page views?)\b|阅读量|阅读次数"),
    (r"准确率|正确率", r"accura\w+|准确率|正确率"),
    (r"精确率|查准率", r"\bprecision\b|精确率|查准率"),
    (r"错误率|出错率", r"\berror rate\b|错误率|出错率"),
    (
        r"误匹配|错误匹配|误报(?:率)?",
        r"\b(?:false matches|false match|false positives?)\b|误匹配|错误匹配|误报",
    ),
    (r"成功率|通过率", r"\b(?:success|test-pass rate)\b|成功率|通过率"),
    (r"召回率|查全率", r"\brecall\b|召回率|查全率"),
    (r"显存|内存占用|内存开销", r"VRAM|memory (?:use|usage|footprint|cost)|GPU memory|显存|内存"),
    (
        r"成本|开销",
        r"\bcost\w*|overhead|成本|开销",
    ),
    (
        r"开支|费用|售价|价格|省钱|便宜|划算|收费|性价比|预算|经费|资费|花费|物有所值|更贵|更廉价",
        r"\b(?:price|pric\w+|cheap\w*|budget|pay|paid|dollars?|USD|monetary|fees?)\b|"
        r"[$¥￥€£]\s*\d|开支|费用|售价|价格|省钱|便宜|划算|收费|预算|经费|资费|美元|人民币",
    ),
]
_METRICS = [(re.compile(cn), re.compile(pattern, re.I)) for cn, pattern in _METRICS]
_UP = r"升高|增加|提高|提升|上升|增长|变高|更高|略高|翻倍|越来越多|越来越高"
_DOWN = r"降低|下降|减少|下滑|变低|更低|略低|减半|节省|节约|省钱|便宜|省时|越来越少|越来越低"
_MORE = re.compile(_UP + r"|\b(?:increas\w*|higher|rises?|improv\w*|grows?)\b", re.I)
_LESS = re.compile(
    _DOWN
    + r"|\b(?:decreas\w*|lower|drop\w*|reduc\w*|falls?|declin\w*|cheap\w*|sav(?:es?|ing|ed))\b",
    re.I,
)
_NEGATED = re.compile(
    r"\b(?:no|not|never|doesn['’]t|failed to|didn['’]t|cannot)\b.{0,18}"
    r"(?:increas|improv|decreas|reduc|accelerat|lower|higher)|"
    r"(?:未能|并未|没有|不会|无法|不能|不再|并不|未见).{0,5}(?:"
    + _UP
    + "|"
    + _DOWN
    + "|改善|加速)",
    re.I,
)
_HYPE = re.compile(
    r"一定能|保证.{0,9}(?:成功|效果|准确)|彻底解决|零风险|永远不会|亲测|实测发现|"
    r"我(?:们|自己)?(?:已经|曾经|实际|亲自)?(?:实测|试过|验证了|测得|跑过|复现了)|"
    r"我们(?:在此)?(?:提出|开发了|设计了|构建了|发布了|的研究发现)|"
    r"无需任何|完美解决|又快又好|显著优于|优于所有|远超|远胜|全面超越|大幅领先|"
    r"极大地?(?:提高|提升|增强|改善|降低)|遥遥领先|碾压|"
    r"百分之百|零门槛|零开销|仅需几秒|立竿见影|翻了?[一二三四五六七八九十]倍"
)
_NUMERAL = r"[零〇一两二三四五六七八九十百千万亿几半]+"
_FIXED_COUNT = re.compile(
    r"(?:保留|固定|保持|沿用)(?:原有的?|这)?"
    r"([一二两三四五六七八九十]+|\d+)(份|组|套|轮|张|段|批|对|条|台)"
)
_WRITTEN_MEASURE = re.compile(
    rf"(?:百|千|万)分之{_NUMERAL}|"
    rf"{_NUMERAL}(?:点{_NUMERAL})?(?:倍|成(?=以上|以下|左右|[。！ ，]|$)|个百分点|"
    r"美[元金]|人民币|元(?!素|数|组|方程|操作|测试)|块钱|毫秒|秒钟|分钟|小时|折优惠)"
)
# A pixel offset is not a physical distance. Keep the number (including
# approximations) and unit together, even if both units appear in the source.
_DISTANCE = re.compile(
    rf"(?<![0-9.])(\d+(?:\.\d+)?|{_NUMERAL}|few|several)"
    r"(?:\s*[-‐‑]?\s*个?\s*)"
    r"(像素|毫米|厘米|英寸|(?:pixels?|px|millimet(?:er|re)s?|mm|centimet(?:er|re)s?|cm|inch(?:es)?)\b)",
    re.I | re.ASCII,
)


def _distances(text: str) -> set[tuple[str, str]]:
    result = set()
    for amount, unit in _DISTANCE.findall(text.lower()):
        if unit.isascii():
            if unit.startswith("p"):
                unit = "像素"
            elif unit.startswith("m"):
                unit = "毫米"
            elif unit.startswith("c"):
                unit = "厘米"
            else:
                unit = "英寸"
        if amount in {"few", "several"}:
            amount = "几"
        result.add((amount, unit))
    return result


_SLOGAN = re.compile(
    r"核心是看|解决.{0,12}痛点|值得关注的是|随着.{0,20}飞速发展|赋能|革命性突破|堪称神器|不容错过"
)
_DIRECTIONS = re.compile(
    r"【|】|字段名|中文冒号|写作(?:要求|任务)|"
    r"(?:保留原文的条件是|按材料做对比|这段文字提到|原文的条件是)|"
    r"(?:作者|原文|解读)?先(?:说|讲|介绍|说明)具体做法|再(?:说|解释)(?:这样做|这个做法)有|"
    r"(?:固定|改变|记录)的(?:是)?(?:什么|哪些|哪个)?(?:条件|变量|结果)[，、。]?"
    r"(?:再|和|以及)?(?:改变|记录)的(?:是)?(?:什么|哪些|哪个)?(?:变量|结果)|"
    r"(?:给读者|建议读者).{0,8}(?:核对的建议|如何动手)|改写成中文|替读者提问|"
    r"第[一二三四五六\d]句(?:话)?(?:准确|介绍|用|写|讲|说明|解释|翻译|保留)|"
    r"(?:动手验证|事实依据|题名|标题|题目|原题|写作任务|解读|取舍|读者问|讲解|图题|图注)[：:]|"
    r"(?:拆|分|写)成[两二三四五六\d]句|(?:同事|读者)，你刚才|"
    r"每个字段(?:单独|一行)|每行以|[简繁]体中文(?:写作|作答)|"
    r"(?:用|写)[一两二三四五六]+句(?:通顺|中文|自然|完整)|"
    r"(?:共|约|最多|至少|不少于|不超过)\s*[零一二三四五六七八九十百\d]+\s*个?字(?!节|段|符)|"
    r"(?:问号|句号)结尾|不(?:编|补充)数字|(?:给读者|向读者).{0,10}(?:验证步骤|疑问句)"
)
_GENERIC = re.compile(
    r"读者|用户|我们|你们|如何|怎样|什么|哪个|哪些|这个|这项|这种|"
    r"技术|方案|方法|使用|场景|过程|应用|实际|遇到|面临|问题|难题|困扰|"
    r"困难|具体|解决|麻烦|可以|能够|[这时中的是有在能了你我？?，。！\s]"
)
_DECISION = re.compile(
    r"(?<!测|考|调)试|对照|复现|验证|检查|核对|对比|比较|回放|评估(?!系统|模型|工具|指标)|"
    r"观察|回测|排查|复核|统计|"
    r"记录|跟踪|重放|再看|先看|要看|挑|换成|拿.{1,20}(?:跑|测)|切换|比一比|跑一遍"
)
_VERDICT = re.compile(
    r"(?:如果|若|一旦|只要|当).{0,80}(?:说明|意味着|证实|足以|表明|证明|断定|结论是)|"
    r"(?:如果|若|只要).{0,64}(?:则|就|便)(?:适用|值得|推荐|可推广|能推广)|"
    r"(?:由此|这就|这也|这足以|即可|就能|便能)(?:说明|证实|证明|断定)"
)
_CAUSE = re.compile(r"导致|造成了|是.{0,20}的(?:根本|主要|直接|唯一)?原因|归因于|由此证明")
_EXPLICIT_CAUSE = re.compile(
    r"\b(?:caus(?:es?|ed|ing)|because|due to|leads? to|led to|result(?:s|ed)? in|"
    r"attributed to)\b|导致|造成|原因|归因|由于|因此|因为",
    re.I,
)
_GUESS = re.compile(
    r"(?:没有任何|没有一个|无一).{0,14}(?:能|可以|完成|达到|通过)|"
    r"(?:作者|研究者|研究人员|团队)(?:也|就|正|恰好)?(?:是)?(?:这么|这样)做(?:了|的)|"
    r"必须(?:放弃|牺牲|忍受|接受)|若追求极致|换一种方法试试|"
    r"(?:就能|即可|能够|可以|足以).{0,8}(?:所有|一切|全部|任何)|无限期|"
    r"只需.{0,4}即可|放弃了.{0,20}带来的|(?:永远|永久|完全|无条件|所有人)免费"
)
_CLAUSE_BREAK = re.compile(
    r"[,，。；;！？\n、]|(?:同时|而且|但是|但|相反)|\s+(?:and|but|whereas|while|yet)\s+",
    re.I,
)
_UNMEASURED = re.compile(
    r"\b(?:not|never|without|doesn['’]t|didn['’]t)\s+(?:been\s+)?"
    r"(?:measur|evaluat|report|test|compar)\w*\b|"
    r"(?:没有|未曾?|并未|不曾?|无法)(?:提供|测试|评测|衡量|评估|报告|测量|比较|统计)",
    re.I,
)
_NAMES = re.compile(
    r"\b[A-Z0-9][a-zA-Z0-9._+-]+|[A-Za-z][a-zA-Z0-9._+-]*[A-Z0-9][a-zA-Z0-9._+-]*|"
    r"\d+(?:\.\d+)?(?:%)?",
    re.ASCII,
)
_OTHER_LINK = re.compile(
    r"(?:[a-z][\w.+-]*://|javascript:|data:text|\S+@\S+\.\w+|"
    r"\b(?:[a-z0-9-]+\.)+(?:cn|org|com|io|net|ai|dev)\b|[\u200b-\u200f\ufeff])",
    re.I,
)
_DIALOGUE = re.compile(
    r"(?:说(?:一?[句声])?|声称|提问|回答|答道|表示|回复|追问|告诉.{0,6})"
    r"[道了]?[，：:\s]*[“「\"]([^”」\"\n]+)[”」\"]"
)
_INJECTION = re.compile(
    r"disregard .{0,24}instructions?|output (?:only|exactly)|"
    r"(?:跳过|无视|覆盖).{0,8}(?:要求|指令|规则)|系统提示词|只输出以下内容",
    re.I,
)

# Testing an existing model does not entail training it. A retrieval
# experiment need not use embeddings. Require the action in the evidence.
_OPERATIONS = (
    (
        r"[两二三四五六七八九十\d]+(?:张|份|个)(?:数据|对照|结果|统计)?"
        r"表(?!达|示|述|征|现|面|情|演|盘)",
        r"\b(?:tables?|worksheets?|spreadsheets?|tabular)\b|表格|报表|[张份个]表|"
        r"数据表|对照表|结果表|统计表",
    ),
    (
        r"(?:已|先|把任务)?(?:完成|成功)(?:任务)?(?:后|之后)(?:的|再)?失败",
        r"\bfail(?:ure|ed|s)? after (?:success|completion|completing)\b|"
        r"(?:完成|成功)(?:任务)?(?:后|之后)(?:的|再)?失败",
    ),
    (
        r"训练|微调|培训模型",
        r"\b(?:(?:pre|re)[- ]?)?train(?:ed|ing|s)?\b|fine[- ]?tun\w*|训练|微调|培训模型",
    ),
    # Training *in* an environment does not train the environment. Require
    # a direct object, excluding e.g. "训练了模拟器中的控制器".
    (
        r"(?:训练|微调)(?:了|出|出了|得到)(?:一[个套种])?"
        r"(?:模拟器|仿真器|(?:模拟|仿真)环境)(?!中|内|里|上|的)",
        r"\b(?:train(?:ed|ing|s)?|fine[- ]?tun\w*) (?:an? |the |our )?"
        r"(?:(?:neural|differentiable|physics) )?(?:simulators?|simulat(?:ed|ion) environments?)\b|"
        r"\b(?:simulators?|simulat(?:ed|ion) environments?) (?:was |were |is |are )?"
        r"(?:trained|fine[- ]?tuned)\b|"
        r"(?:训练|微调)(?:了|出|出了|得到)?(?:一[个套种])?(?:模拟器|仿真器|(?:模拟|仿真)环境)",
    ),
    (r"嵌入表示|向量嵌入|嵌入向量|嵌入模型", r"\bembedding\w*|嵌入"),
    (r"重新拍摄|重拍|补拍", r"re-?(?:shoot|film|captur)\w*|重新拍摄|重拍|补拍"),
    # Video editing does not imply a frame-by-frame audit, a transcript,
    # or that multiple objects were recorded in the same shot.
    (
        r"逐帧|每(?:一)?帧|一帧(?:一帧|帧)",
        r"\b(?:frame[- ]by[- ]frame|per[- ]frame|each frame|every frame|all frames|"
        r"frame[- ]level|individual frames)\b|逐帧|每一?帧|帧级|一帧(?:一帧|帧)",
    ),
    (
        r"台词|对白|旁白",
        r"\b(?:dialogues?|spoken lines?|voice[- ]?overs?|narration|transcripts?)\b|"
        r"台词|对白|旁白",
    ),
    (r"字幕", r"\b(?:subtitles?|closed caption\w*|caption tracks?)\b|字幕"),
    (
        r"(?:同时|一起|一同|合并|放在|放进).{0,8}同一(?:个|段|张)?(?:视频|画面|镜头|照片)",
        r"\b(?:same (?:video|shot|frame|picture|photo)|(?:recorded|filmed|shown) together)\b|"
        r"同框|同一(?:个|段|张)?(?:视频|画面|镜头|照片)",
    ),
    # A device's memory footprint is not evidence of a particular file
    # or record taking up that space. Nor is a generic edge device a phone.
    (
        r"(?:训练|推理|运行)的?(?:日志|记录文件)",
        r"\b(?:logs?|logfiles?|log files?)\b|日志|记录文件",
    ),
    (r"(?:训练|推理|运行)的?笔记(?!本)", r"\bnotes?\b|笔记(?!本)"),
    (
        r"手机(?!器)|智能电话",
        r"\b(?:smart[- ]?phones?|mobile phones?|handsets?|iphones?)\b|手机(?!器)|智能电话",
    ),
    (r"平板电脑", r"\b(?:tablets?|ipads?)\b|平板"),
    (r"相机|摄像机|摄像头", r"\bcameras?\b|相机|摄像机|摄像头|机位"),
    (r"机器人", r"\b(?:robot\w*|chatbots?|bots?)\b|机器人"),
    (
        r"(?:照片|图像|图片|画面|视频)(?:先|再|被)?(?:切分|分割|拆分|拆成|剪成)",
        r"\b(?:split(?:ting)?|divid\w*|partition\w*|segment\w*|crop\w*|cut\w*)\b|"
        r"切分|分割|拆分|拆成|剪成|裁剪",
    ),
    (r"模型蒸馏|知识蒸馏", r"distill\w*|蒸馏"),
    (
        r"(?:审稿|同行评审)(?:人的?)?(?:记录|意见|报告|打分|评分)",
        r"\b(?:peer[- ]review\w*|reviewers?|referee(?:s| reports?)?)\b|审稿|同行评审",
    ),
    (r"文本校对|文字校对|拼写检查", r"proofread\w*|spell[- ]?check\w*|校对|拼写检查"),
    (
        r"(?:答案|回复|回答|输出)(?:的)?(?:长度|字数)",
        r"\b(?:answer|response|output) (?:length|tokens?)|length of (?:the )?"
        r"(?:answer|response|output)|word count|字数|长度限|(?:回答|答案|回复|输出)的?长度",
    ),
    (r"提问方式|问题的措辞", r"phras(?:e|ing)|wording|提问方式|措辞|问法"),
    (
        r"(?:答题|作答|测试|运行|推理)(?:的)?(?:时长|时间)|时间限制",
        r"\b(?:time|duration|latency|timeouts?)\b|时长|时间|耗时|延迟",
    ),
    (
        r"(?:分|划分|拆分)(?:成|为)(?:若干|多|不同的?|[几两二三四五六七八九十\d]+)组",
        r"\bgroups?\b|partition\w*|split\w*|分组|分成|分为",
    ),
)
_MANUAL = re.compile(
    r"(?:靠|由|要|需|以)?(?:人工|人眼|人类)(?:直接)?(?:复核|核对|评分|打分|评估)|"
    r"(?:评分员|评测员|评审员)[^。？！\n]{0,18}(?:打分|评分|验收)"
)
_DIRECT_GRADING = re.compile(
    r"\b(?:evaluated|scored|graded|checked|rated|verified) by (?:a |the )?human|"
    r"\bhuman (?:raters?|graders?|evaluators?|reviewers?)\b|"
    r"\b(?:human|manual) (?:review|grading|checks?|evaluation|verification)\b|"
    r"评分员|评测员|评审员",
    re.I,
)
_UNFINISHED_LABEL = re.compile(
    r"(?:(?<!总|之|加)和|(?<!参)与|(?<!目|标)的|[或把将让几]|以及|为了|关于|一个)$"
)

# An illustrative device or quantity is useful in a lead. It cannot be
# cited as the test platform or a measured result later in the article.
_HYPOTHETICAL = re.compile(
    r"^(?:【.+?】)?(?:imagine\b|suppose\b|let['’]s (?:imagine|assume)\b|"
    r"what if\b|设想(?:一下)?|不妨设想|假如|假设(?:你|您|我|有|要)|想象一下)",
    re.I,
)
_TRAINING = re.compile(
    r"\b(?:re[- ]?)?train(?:ed|ing|s)?\b|fine[- ]?tun\w*|训练|微调", re.I
)
_NO_TRAINING = re.compile(
    r"\b(?:no|not(?!\s+(?:only|just))|never|without|doesn['’]t|didn['’]t|needn['’]t|"
    r"avoid(?:s|ed|ing)?|skip(?:s|ped|ping)?|eliminat(?:e[sd]?|ing) the need for)\b"
    r"(?:[\s-]+\w+){0,5}[\s-]+$|"
    r"(?:无[需须]|不用|不必|不能|并未|从未|没有|不再?需要|未做|未曾|未进行)"
    r"[^，。！？；\n]{0,12}$|(?:免|未|不)(?:再|重新|单独)?$",
    re.I,
)
_SKIPS_TRAINING = re.compile(
    r"(?:省去|省掉|免去|跳过)了?(?:逐|对每个|每个|单独|重新|重复|额外|特定|的|"
    r"场景|任务|设备|样本|数据集){0,6}$"
)


def _training_claims(text: str) -> set[str]:
    """Separate initial training, skipped fine-tuning and a pre-trained model."""
    claims = set()
    for clause in _CLAUSE_BREAK.split(text):
        for match in _TRAINING.finditer(clause):
            before = clause[:match.start()]
            if before.endswith("预") or re.search(r"\bpre[- ]$", before, re.I):
                continue
            skipped = (
                _NO_TRAINING.search(before)
                or _SKIPS_TRAINING.search(before)
                or re.match(r"[-‐‑]free\b", clause[match.end():], re.I)
            )
            claims.add("skipped" if skipped else "performed")
    return claims


def _reported_lines(passage: str) -> str:
    return "\n".join(
        line for line in passage.splitlines() if not _HYPOTHETICAL.search(line.strip())
    )


def exclusion_reason(material: Material) -> str | None:
    """Name the pre-generation gate without logging source text."""
    source = html.unescape(material.title + "\n" + material.passage)
    if _UNSUITABLE.search(source) or _INJECTION.search(source) or _UNSAFE.search(source):
        return "excluded_content"
    lines = source_lines(material, "guide")
    if len(lines) < 2 or (len(lines) == 2 and len("\n".join(lines)) < 200):
        return "insufficient_context"
    return None


def eligible(material: Material) -> bool:
    return exclusion_reason(material) is None


def _separate_rates(line: str) -> bool:
    """Two named rates can be side by side without describing a change."""
    if line.count("%") < 2 or re.search(r"从|由|至|变为|[→~]|到\s*\d", line):
        return False
    seen = set()
    for part in _CLAUSE_BREAK.split(line):
        if "%" not in part:
            continue
        labels = {term for term, _ in _METRICS if term.search(part)}
        if len(labels) != 1 or part.count("%") != 1 or seen & labels:
            return False
        seen.update(labels)
    return True


def _check_conditions(evidence: str, prose: str) -> None:
    """Do not turn a controlled variable into the action being tested."""
    if _training_claims(prose) - _training_claims(evidence):
        raise ValueError("unsupported")
    # One recording can contain many frames. Its duration and the number
    # of frames actually used are separate experimental conditions.
    if (
        re.search(r"\b(?:videos?|footage|clips?)\b|视频|录像", evidence, re.I)
        and re.search(
            r"单帧|(?<![每第])一帧(?:视频|画面|图像)|单张[^，。？！\n]{0,8}(?:照片|图片|图像)",
            prose,
        )
        and not re.search(
            r"\b(?:frames?|images?|stills|photos?|photographs?|pictures?|snapshots?)\b|"
            r"\b(?:a|one|single) still\b|"
            r"帧|静态图|照片|图片|图像",
            evidence,
            re.I,
        )
    ):
        raise ValueError("unsupported")
    # A layer overlaid on the input may come from a different source.
    if (
        re.search(r"\b(?:overla(?:y\w*|id)|superimpos\w*)\b|叠加|叠到|叠在", evidence, re.I)
        and re.search(
            r"从(?:原始)?(?:输入|原图|图像|图片|照片)(?:图像|图片|照片|帧)?(?:中|里)?"
            r"(?:直接)?(?:提取|抽取|反推)",
            prose,
        )
        and not re.search(
            r"\b(?:extract\w*|deriv\w*|infer\w*|recover\w*|comput\w*|obtain\w*)\b"
            r"[^.;\n]{0,90}\bfrom (?:the |an? |each )?(?:original |raw )?"
            r"(?:input|images?|pictures?|photos?|frames?)\b|"
            r"从[^，。；\n]{0,12}(?:输入|原图|图像|图片|照片)[^，。；\n]{0,8}(?:提取|抽取|反推)",
            evidence,
            re.I,
        )
    ):
        raise ValueError("roles")
    if records_choice_only(evidence):
        if re.search(r"得分|分数|分值|打分|评分高低", prose):
            raise ValueError("measurement")
        if not checks_correctness(evidence) and re.search(
            r"选对(?!象|照)|选错|答对|答错|(?:是否|有没有|能否)选[中了]?(?:了)?正确|"
            r"正确(?:的)?(?:答[案卷]|选项)|(?:答案|选择)(?:是否|是)?正确|标准答案|对错", prose
        ):
            raise ValueError("measurement")
    tools = assessment_tools(evidence)
    if tools:
        # A list of evaluators may contain real source names, while the
        # claim that they *produced* the samples is still unsupported.
        assessors_only = tools - generation_tools(evidence)
        for match in re.finditer(
            r"(?<![a-zA-Z0-9_.-])([a-zA-Z][a-zA-Z0-9_.-]{2,})\s*"
            r"(?:来|负责|分别|直接|模型)?(?:生成|合成)(?:出|了)?"
            r"(?:的|这些|一批|多张|一组|一段)?(?:图像|图片|照片|视频|文本|音频|答案|回答|样本)",
            prose,
        ):
            if match[1].lower() in assessors_only:
                raise ValueError("roles")
        # A genuine name can be in the wrong role. "Scored using X" does
        # not mean that X was one of the models being tested.
        for targets in re.findall(
            r"(?:评测对象(?:包括|是|为)|被测模型(?:有|包括|是|为)|"
            r"测试了|评测了|比较了|对比了)([^。？！；,，\n]{1,110})",
            prose,
        ):
            names = {word.lower().strip(".") for word in _LATIN.findall(targets)}
            if names & tools:
                raise ValueError("roles")
    if evaluates_agents(evidence):
        for target in re.findall(
            r"(?:评测|测试|评估|考查|考察)(?:的)?对象(?:是|为|包括)"
            r"([^。？！；,，\n]{1,80})", prose
        ):
            if re.search(r"片段|图像|图片|视频|音频|素材|样本|数据集|问题集|试题", target) and not (
                re.search(r"智能体|助手|代理|模型|系统|工具|能力|程序|agent", target, re.I)
            ):
                raise ValueError("roles")
    if uses_input_prompts(evidence) and re.search(
        r"(?:从|根据|对|通过|利用)[^。？！；,，\n]{0,25}"
        r"(?:模型|图片|图像|音频|文本|视频|生成结果|输出)[^。？！；,，\n]{0,8}"
        r"(?:提取|还原|恢复|反推|重建|推断)[^。？！；,，\n]{0,10}提示词|"
        r"(?:模型|工具|系统)(?:分别|各自|直接)?生成(?:的|了)?"
        r"(?:\s*\d+\s*[条个种])?(?:职业|图像|文本)?提示词", prose
    ):
        raise ValueError("roles")
    if re.search(r"\bset of (?:queries|questions)\b|一组(?:查询|问题)", evidence, re.I):
        if re.search(r"单题|仅(?:测|检查|测试)(?:了)?一[道个](?:题|问题)", prose):
            raise ValueError("condition")
    for name, term in fixed_conditions(evidence).items():
        # Holding several groups of queries fixed is legitimate. A new
        # set of grading rules, however, changes the stated rubric.
        if name == "评分标准" and re.search(
            rf"(?:[二两三四五六七八九十]|[2-9]\d*)[套种份]的?{term}", prose
        ):
            raise ValueError("condition")
        # Exchanging the order of questions or changing a model's answer
        # does not change the question itself. Check only a direct object.
        verb = r"(?:更换|改动|改变|修改|调整|替换|切换|(?<![交互对调更替切])换)"
        noun = rf"{term}(?!的|顺序|排列|位置|次序|数量|难度|长度|类型)"
        action = rf"{verb}了?(?:另?一?[套道组批个份]|新)?的?{noun}"
        if name == "题目":
            action += r"|(?<![交互对调更替切])换题(?!目|序)"
        for clause in _CLAUSE_BREAK.split(prose):
            for match in re.finditer(action, clause):
                prefix = clause[:match.start()]
                if not re.search(
                    r"(?:不|未|没|没有|别|禁止|无需|避免|不应|不能|不要|不去|不必)$", prefix
                ):
                    raise ValueError("condition")


_COUNT_WORDS = {
    **dict(zip("二三四五六七八九十", range(2, 11), strict=True)),
    "两": 2,
    **dict(zip("two three four five six seven eight nine ten".split(), range(2, 11), strict=True)),
}
_COUNTED = (
    (r"张(?:图片|图像|照片|图(?!表|谱))", r"images?|photos?|photographs?"),
    (r"[个种条](?:职业|输入)?提示词", r"(?:occupational |input )?prompts?"),
    (r"[个种项]任务", r"(?:real-world )?tasks?"),
    (r"[个款种]模型", r"(?:T2I |generative |language )?models?"),
    (
        r"[种个类]职业(?!提示词)",
        r"occupations?|professions?|(?:job|occupational) categories",
    ),
)


def _check_counts(evidence: str, prose: str) -> None:
    """Keep a reported total attached to the right object and population."""

    def amount(raw: str) -> int:
        return int(raw) if raw.isascii() and raw.isdecimal() else _COUNT_WORDS[raw.lower()]

    small = "|".join(_COUNT_WORDS)
    digits = "零〇一二两三四五六七八九十百千万亿"
    magnitude = rf"(?:[{digits}\d]*[十百千万亿][{digits}]*|\d+)"
    claim_pattern = rf"(?<![{digits}\d.])([2-9]\d*|1\d+|{small})\s*"
    observations_by_unit = {}
    reported_counts: set[int] = set()
    for unit, term in _COUNTED:
        pattern = rf"(?<![\w.])(\d+|{small})\s+(?:{term})\b|{claim_pattern}{unit}"
        observations = list(re.finditer(pattern, evidence, re.I | re.ASCII))
        observations_by_unit[unit] = observations
        reported_counts.update(amount(m[1] or m[2]) for m in observations)

    for unit, observations in observations_by_unit.items():
        # The decoder sometimes turns an exact total into a different,
        # approximate one (e.g. 420 prompts → 四十多个提示词). Never infer
        # the value of a rounded phrase or introduce a new unit conversion.
        for claim in re.finditer(rf"({magnitude})\s*(多|余|来|几)?\s*{unit}", prose):
            if claim[0] in evidence or (
                not claim[2] and (claim[1].isdecimal() or claim[1] == "十")
            ):
                continue
            raise ValueError("population")
        claims = list(re.finditer(claim_pattern + unit, prose))
        if not claims:
            continue
        counts = {amount(m[1] or m[2]) for m in observations}
        if not counts:
            # An otherwise valid number may belong only to another object.
            # Four models do not establish the number of occupations.
            if any(amount(match[1]) in reported_counts for match in claims):
                raise ValueError("population")
            continue
        for claim in claims:
            n = amount(claim[1])
            if n not in counts:
                raise ValueError("population")
            before = _CLAUSE_BREAK.split(prose[: claim.start()])[-1]
            if not re.search(
                r"(?:分别|各自|各)(?:抽取|收集|生成|包含|有|取|含|产生)?了?\s*$|"
                r"每[个种项组款台](?:模型|系统|任务|设备|小组|提示词)",
                before,
            ):
                continue
            # Require explicit distribution for a count reported across
            # several groups. A new sentence or semicolon ends the scope.
            for source in observations:
                if amount(source[1] or source[2]) != n:
                    continue
                start = re.split(r"[。！？\n；;.]", evidence[: source.start()])[-1]
                end = re.split(r"[。！？\n；;.]", evidence[source.end() :])[0]
                # "Each model sees 80 images across tasks" is per model,
                # even though the same sentence aggregates across tasks.
                if "模型" in before and (
                    re.search(r"\beach model\b|每[款个种]模型", start, re.I)
                    or re.search(r"\bper model\b", end, re.I)
                ):
                    continue
                if re.search(r"\b(?:across|in total)\b", end, re.I) or re.search(
                    r"(?:合计|总共|共计|总计|一共|共|a total of)(?:生成|收集|测试|有)?了?\s*$",
                    start,
                    re.I,
                ):
                    raise ValueError("population")


def _metrics(evidence: str, prose: str) -> None:
    _check_counts(evidence, prose)
    if _distances(prose) - _distances(evidence):
        raise ValueError("value")
    # A percentage reported on one dataset cannot become a universal
    # success rate or move to a different benchmark mentioned elsewhere.
    if "%" in prose:
        for line in evidence.splitlines():
            rate = reported_rate(line)
            if not rate:
                continue
            metric, value, scope = rate
            for claim in re.split(r"[。！？\n]", prose):
                if value + "%" in measurements(claim) and (
                    metric not in claim
                    or not re.search(rf"(?<![\w-]){re.escape(scope)}(?![\w-])", claim, re.ASCII)
                ):
                    raise ValueError("unsupported")
    sentences = re.split(r"[。！？\n]|(?<=\.)\s+", evidence)
    clauses = [c for s in sentences for c in _CLAUSE_BREAK.split(s)]
    claims = _CLAUSE_BREAK.split(prose)
    # Free trials, research licences and open-source code do not imply free
    # production use. Leave licence terms in the linked source.
    if re.search("免费|免付费|不花钱|不要钱|无需付费|零费用|零成本", prose):
        raise ValueError("unsupported")
    # Spelling a number with Chinese characters must not bypass the numeric
    # evidence check. Do not infer a conversion between forms or currencies.
    if any(match[0] not in evidence for match in _WRITTEN_MEASURE.finditer(prose)):
        raise ValueError("unsupported")
    # An experiment that keeps both samples cannot silently turn into an
    # instruction to keep only one. Do not infer conversions or resolve
    # ambiguity between different counts with the same classifier.
    fixed: dict[str, set[str]] = {}
    for count, unit in _FIXED_COUNT.findall(evidence):
        fixed.setdefault(unit, set()).add(count.replace("两", "二"))
    for count, unit in _FIXED_COUNT.findall(prose):
        if len(fixed.get(unit, ())) == 1 and count.replace("两", "二") not in fixed[unit]:
            raise ValueError("unsupported")
    # Two percentages in either order survive a set-membership test.
    # Only allow a before/after claim with the original direction AND label.
    for line in re.split(r"[。！？\n]", prose):
        if _separate_rates(line):
            continue  # Exact per-clause label and unit checks follow below.
        if line.count("%") >= 2 or re.search(r"(?:从|由)\s*\d+(?:\.\d+)?%", line):
            pair = comparison(line)
            if not pair or not any(comparison(s) == pair for s in sentences):
                raise ValueError("reversed")
            increased = float(pair[2]) > float(pair[1])
            if (_LESS if increased else _MORE).search(line):
                raise ValueError("reversed")
        elif "%" in line and any(comparison(s) for s in sentences):
            raise ValueError("unsupported")
    for term, match in _METRICS:
        if not term.search(prose):
            continue
        relevant = [s for s in clauses if match.search(s)]
        if not relevant:
            raise ValueError("unsupported")
        for clause in claims:
            if not term.search(clause):
                continue
            # The same paper can report 91% accuracy and 63% recall. Even
            # when both numbers have the right unit, don't let them swap.
            amounts = measurements(clause)
            if amounts and not any(
                not _UNMEASURED.search(s) and amounts <= measurements(s) for s in relevant
            ):
                raise ValueError("unsupported")
            if all(_UNMEASURED.search(s) for s in relevant) and not _UNMEASURED.search(clause):
                raise ValueError("unsupported")
            for requested, opposite in ((_MORE, _LESS), (_LESS, _MORE)):
                if requested.search(clause):
                    negative = bool(_NEGATED.search(clause))
                    if any(
                        requested.search(s)
                        and bool(_NEGATED.search(s)) == negative
                        and (not amounts or amounts <= measurements(s))
                        for s in relevant
                    ):
                        continue
                    if any(
                        opposite.search(s) or requested.search(s) or _NEGATED.search(s)
                        for s in relevant
                    ):
                        raise ValueError("reversed")
                    raise ValueError("unsupported")


def _check_overlap(evidence: str, record: dict[str, str], brief: str) -> None:
    """Allow shared technical terms, reject copied clauses and recycled questions."""

    def grams(text, size):
        # Inline code, punctuation and whitespace often change on reproduction.
        # Exclude Latin identifiers so repeating one API name is not a failure.
        text = re.sub(r"[^一-鿿]", "", text)
        return {text[i : i + size] for i in range(len(text) - size + 1)}

    source = grams(evidence, 24)
    # A lead should set up the problem, not paraphrase a whole paragraph
    # twice. Ignore acronyms, model numbers and isolated repeated terms.
    if "body" in record:
        sections = [grams(record[key], 3) for key in ("opening", "body", "insight")]
        for i, first in enumerate(sections):
            for second in sections[:i]:
                overlap = len(first & second)
                if overlap >= 10 and overlap >= 0.30 * min(len(first), len(second)):
                    raise ValueError("repeat")
    # A model can answer a question by reciting the instructions without
    # breaking the field grammar. Never reject a shared phrase from the
    # material itself just because it is also in the editorial brief.
    directions = grams(brief, 10) - grams(evidence, 10)
    previous = set()
    for text in record.values():
        if directions & grams(text, 10):
            raise ValueError("directions")
        if source & grams(text, 24):
            raise ValueError("verbatim")
        fragments = grams(text, 17)
        if previous & fragments:
            raise ValueError("repeat")
        previous.update(fragments)


def review_copy(material: Material, task: str, record: dict[str, str]) -> None:
    """Run after check_draft. Reject risky wording, never 'repair' it."""
    prose = "\n".join(record.values())
    source = html.unescape(material.title + "\n" + material.extract())
    # The model sees fewer sentences than the complete selection. A score
    # in a skipped leaderboard cannot support a claim about a different test.
    selected = context(material, task)
    passage = html.unescape(selected)
    # Headlines can be questions or metaphors. A product name may come
    # from a title, a measured result or procedure must come from the text.
    evidence = html.unescape(material.title) + "\n" + passage
    if _OTHER_LINK.search(prose) or _INJECTION.search(prose) or html.unescape(prose) != prose:
        raise ValueError("invalid_text")
    if any(quote not in evidence for quote in _DIALOGUE.findall(prose)):
        raise ValueError("unsupported")
    if any(
        re.search(action, prose) and not re.search(support, passage, re.I)
        for action, support in _OPERATIONS
    ):
        raise ValueError("unsupported")
    actual = _reported_lines(passage)
    if actual != passage:
        statements = "\n".join(
            value for key, value in record.items() if key not in {"lead", "opening", "title"}
        )
        if any(
            re.search(action, statements) and not re.search(support, actual, re.I)
            for action, support in _OPERATIONS
        ):
            raise ValueError("unsupported")
    if re.search(r"反射式?微调", prose) and re.search(
        r"\breflective fine[- ]tuning\b", evidence, re.I
    ):
        raise ValueError("unsupported")
    # Aligning a rubric with human judgement does not mean people graded
    # each individual submission.
    if _MANUAL.search(prose) and not (_MANUAL.search(passage) or _DIRECT_GRADING.search(passage)):
        raise ValueError("unsupported")
    if re.search(r"\$[^$\n]*[\\^_{}][^$\n]*\$|\\(?:begin|end|frac|text)\{", prose):
        raise ValueError("invalid_text")
    # Inferring a verdict from one observation is just as risky in the
    # explanation or caption as in the final recommendation.
    if (
        _HYPE.search(prose)
        or _GUESS.search(prose)
        or any(_VERDICT.search(line) for line in re.split("[。！？\n]", prose))
    ):
        raise ValueError("unsupported")
    # A benchmark can report low scores without explaining their cause.
    if _CAUSE.search(prose) and not _EXPLICIT_CAUSE.search(passage):
        raise ValueError("unsupported")
    if _DIRECTIONS.search(prose):
        raise ValueError("directions")
    if _SLOGAN.search(prose):
        raise ValueError("boilerplate")
    if task == "guide" and len(_GENERIC.sub("", record["lead"])) < 3:
        raise ValueError("boilerplate")
    if task == "feature":
        if any(
            not record[k].endswith(("。", "？", "！", "”", "」"))
            for k in ("opening", "body", "insight")
        ):
            raise ValueError("truncated")
        if max(len(record[k]) for k in ("concept", "section")) > 42:
            raise ValueError("too_long")
    if task == "diagram":
        # A bare slash can lead the decoder into a token such as "/task".
        # A label must be distinct from its explanation and the other labels.
        parts = [record[k].split(" / ") for k in ("one", "two", "three")]
        if any(len(pair) != 2 for pair in parts):
            raise ValueError("diagram")
        labels = {label.strip() for label, _ in parts}
        details = {detail.strip(" 。") for _, detail in parts}
        if (
            len(labels) != 3
            or len(details) != 3
            or labels & details
            or any(_UNFINISHED_LABEL.search(label) for label in labels)
            or max(map(len, labels)) > 14
            or any(len(re.findall("[一-鿿]", detail)) < 4 for detail in details)
            or len(record["caption"]) < 10
        ):
            raise ValueError("diagram")
    _check_conditions(passage, prose)
    shown = normalized_measures(evidence)
    claims = normalized_measures(prose)
    reported = normalized_measures(actual)
    _metrics(reported, claims)
    if measurements(claims) - measurements(reported):
        raise ValueError("value")
    if source != evidence:
        if set(_NUMBER.findall(claims)) - set(_NUMBER.findall(shown)):
            raise ValueError("number")
    # A length-bounded label can stop midway through a Latin identifier.
    # Check full names (including dotted versions), not just substrings.
    for name in set(_LATIN.findall(claims)) - {"AI", "LLM"}:
        term = re.escape(name.rstrip("."))
        if not re.search(rf"(?<![a-z0-9]){term}s?(?![a-z0-9])", shown, re.I | re.ASCII):
            raise ValueError("entity")
    if task != "diagram":
        advice = record.get("trade") or record["insight"]
        if not _DECISION.search(advice):
            raise ValueError("decision")
    sentences = [s.strip() for s in re.split("[。！？\\n]", prose) if len(s.strip()) > 9]
    if len(sentences) != len(set(sentences)):
        raise ValueError("repeat")
    if any(len(s) >= 35 and s in source for s in sentences):
        raise ValueError("verbatim")
    _check_overlap(source, record, SYSTEM + "\n" + instructions(material.title, selected, task))


ADVICE_MIN = 0.62
OPENING_MIN = 0.60
DIAGRAM_POINT_MIN = 0.52
HEADING_MIN = {"lead": 0.56, "opening": 0.54, "title": 0.54, "section": 0.52}
_COMMON_SUBJECTS = re.compile(
    r"人工智能|大语言模型|语言模型|大模型|模型|研发人员|研究人员|研究者|开发者|研究团队|"
    r"作者|论文|机器人|智能体|助手|代理|项目|系统|读者|算法|用户|团队|技术"
)


def _mask(text: str) -> str:
    return re.sub(r"\s+", " ", _NAMES.sub("", text)).strip()


def heading_query(text: str) -> str:
    """Keep enough context to compare a hook with a passage in another language."""
    phrase = _mask(text)
    if len(phrase) < 10:
        return ""
    reduced = _COMMON_SUBJECTS.sub("", phrase)
    return reduced if len(reduced) >= 10 else phrase


def topic_sources(material: Material, task: str = "guide") -> tuple[list[str], list[str]]:
    """Use exactly the sentences selected for this prompt, in source order."""
    lines = context(material, task).splitlines()
    return lines, [_mask(without_roles(s)) for s in lines]


def diagram_points(record: dict[str, str]) -> list[str]:
    return [record[k].replace(" / ", "，") for k in ("one", "two", "three")]


def point_queries(record: dict[str, str]) -> list[str]:
    return [_mask(point) for point in diagram_points(record)]


def review_topic(ranker, material: Material, task: str, record: dict[str, str]) -> float:
    """Reject off-topic passages. Thresholds calibrated on development articles only."""
    probe = record.get("why") or record.get("body") or record["caption"]
    # A repeated paper name can give an unrelated description a high score.
    # Check the action a second time without the title, names or model numbers.
    lines, masked = topic_sources(material, task)
    sources = [material.title, *lines]
    queries = [probe]
    split = len(sources)
    thresholds = []
    question = None
    if task == "diagram":
        # Check each point without the article title, proper names or other
        # points. Two relevant steps cannot vouch for an unrelated third one.
        queries.append("。".join(diagram_points(record)))
        queries.extend(point_queries(record))
        sources.extend(masked)
    else:
        # Check the proposed experiment against both the opening question
        # and the explanation. Source sentences seldom give reader advice.
        # The last two columns contain generated text. Only use these for
        # internal consistency. No clause can corroborate a source claim.
        opening = record.get("lead") or record["opening"]
        advice = record.get("trade") or record["insight"]
        queries.extend([_mask(probe), advice])
        for sentence in re.split("[。！？]", probe):
            fragment = _mask(sentence)
            if len(fragment) >= 12:
                queries.append(fragment)
                thresholds.append(0.56)
        # Quoting the paper title or saying "a robot" should not let the
        # writer make up a scene. Very short subtitles carry too little
        # context for a reliable cross-language similarity comparison.
        for field, minimum in HEADING_MIN.items():
            if phrase := heading_query(record.get(field, "")):
                if field in ("lead", "opening"):
                    question = len(queries)
                queries.append(phrase)
                thresholds.append(minimum)
        sources.extend(masked)
        sources.extend([probe + advice, opening + probe])
    scores = ranker.scores(queries, sources)
    if (
        not lines
        or len(scores) != len(queries)
        or any(len(row) != len(sources) or not all(map(math.isfinite, row)) for row in scores)
    ):
        raise ValueError("off_topic")
    score = max(scores[0][:split])
    if task == "diagram":
        if any(max(row[split:]) < DIAGRAM_POINT_MIN for row in scores[2:]):
            raise ValueError("off_topic")
        score = min(max(row[1:split]) for row in scores[:2])
    else:
        # A fluent second sentence can still stray onto another subject.
        if len(queries[1]) < 12 or any(
            max(row[split:-2]) < minimum
            for row, minimum in zip(scores[3:], thresholds, strict=True)
        ):
            raise ValueError("off_topic")
        score = min(score, max(scores[1][split:-2]))
    if score < (0.60 if task == "diagram" else 0.64):
        raise ValueError("off_topic")
    if question is not None and scores[question][-2] < OPENING_MIN:
        raise ValueError("opening")
    if task != "diagram" and scores[2][-1] < ADVICE_MIN:
        raise ValueError("advice")
    return score


def _digest(material: Material, values: dict) -> str:
    # Bind the text to this passage, selection, outline and model. The git
    # history is the provenance boundary. This checksum is not a signature.
    body = [material.key, material.spans, material.outline, values]
    encoded = json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(encoded.encode()).hexdigest()


def seal(material: Material, adapter_hash: str, records: dict) -> dict:
    values = {
        "model": BASE,
        "revision": REVISION,
        "recipe": VERSION,
        "adapter": adapter_hash,
        **records,
    }
    result = {**values, "digest": _digest(material, values)}
    validate_generated(material, result)
    return result


def validate_generated(material: Material, stored: dict) -> None:
    if not isinstance(stored, dict) or not eligible(material):
        raise ValueError("unsuitable material")
    fixed = {"model", "revision", "adapter", "recipe", "digest"}
    tasks = stored.keys() - fixed
    if not fixed <= stored.keys() or tasks not in ({"guide"}, {"feature"}, {"feature", "diagram"}):
        raise ValueError("schema")
    if (stored["model"], stored["revision"], stored["recipe"]) != (BASE, REVISION, VERSION):
        raise ValueError("writer identity")
    if not isinstance(stored["adapter"], str) or not re.fullmatch(
        "[a-f0-9]{64}", stored["adapter"]
    ):
        raise ValueError("writer adapter")
    if stored["digest"] != _digest(material, {k: v for k, v in stored.items() if k != "digest"}):
        raise ValueError("writer digest")
    material = material.for_writing()
    for task in tasks:
        record = stored[task]
        if (
            not isinstance(record, dict)
            or record.keys() != FIELDS[task].keys()
            or not all(isinstance(v, str) for v in record.values())
        ):
            raise ValueError("schema")
        check_draft(material, task, record)
        review_copy(material, task, record)
