"""CI integration probe. Two languages, one ephemeral Qwen process, no Posts."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from collections import Counter
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from crawler.model_events.review import prompt, supports  # noqa: E402
from processor.reading_article import paragraphs  # noqa: E402
from processor.reading_guide import reading_hint  # noqa: E402
from processor.reading_model import EvidenceRanker  # noqa: E402
from processor.writer_batch import BatchWriter, prepare_reading  # noqa: E402
from processor.writer_review import validate_generated  # noqa: E402
from processor.writer_service import (  # noqa: E402
    RELEASE,
    WriterServer,
    handle_termination,
    load_release,
)
from processor.writing import Material  # noqa: E402

# Fixed synthetic inputs. They contain neither target sentences nor private material.
PROBES = [
    (
        "模型裁判会偏爱先出现的答案吗？",
        "评分会受到候选顺序的影响，怎样才能识别这种偏差？"
        "我们给同一问题的两份答卷交换顺序，记录评分模型的选择是否跟着改变。"
        "对照实验保留两份答卷的原文，并且在两轮中使用相同的评分标准。",
    ),
    (
        "Measuring semantic cache errors",
        "A support chatbot sometimes reuses an answer that belongs to a different question. "
        "We compare each incoming question with prior questions, "
        "then review pairs with similar meanings. "
        "We audit false matches by varying the similarity threshold on the same set of queries. "
        "The test is limited to a single product manual and does not measure speed.",
    ),
]


# A separate synthetic control has two valid layouts. Neither the selection
# nor the presence of the opinion earns points for the writer.
LAYOUT_TITLE = "怎样评估编程工具"
LAYOUT_STORY = (
    "团队要评估编程助手能不能处理真实需求，面临的第一个问题在于测试任务太短，没有带上当时的业务背景。"
    "每个任务的输入是保留原始注释的代码、评审记录和产品需求说明，还要附上当时没有通过的测试。"
    "我们把去年修复的问题和新增的功能一起放进测试集，同时保留同一份编码规范供两组开发人员检查。"
    "对照实验只交换各个任务的呈现顺序，两轮运行时都保持测试环境不变，并且记录被退回的原因。"
    "结果显示，两轮运行都完成了大部分功能，但是重复使用同一段代码时仍然会遗漏项目已有的边界检查。"
    "这次检查仅限于本地的示例工程，尚未验证能否推广到别的编程语言，也没有测试线上负载。"
)

# These anchors never go into the model input. They measure coverage of
# specific details in the explanation and advice, not truth or style.
ANCHORS = {
    "zh": {
        "order": r"(?:换|调|反转|颠倒|互置|改变).{0,9}(?:位置|次序|顺序|先后)|"
        r"(?:位置|次序|顺序|先后).{0,5}(?:换|调|反转|颠倒|改变)",
        "choice": r"选择|改选|选中|选了|选的|选哪",
        "same_question": r"(?:同一|相同|固定|保留).{0,5}(?:问题|题目|道题)|"
        r"(?:问题|题目).{0,5}(?:不变|相同|一致|没变)",
        "same_rubric": r"(?:同一|同样|相同|固定|保留).{0,5}评[分判](?:标准|规则)|"
        r"评[分判](?:标准|规则).{0,8}(?:不变|相同|一致|没变)",
    },
    "en": {
        "threshold": r"阈值|门槛|相似度界限",
        "false_match": r"误匹配|错配|错误的?匹配|匹配错误|误命中|误配",
        "same_queries": r"(?:同一|固定|相同|保留).{0,6}(?:查询|问题|题目|批题|组题)|"
        r"(?:查询|问题|题目).{0,6}(?:不变|相同|一致|没变)",
        "scope": r"(?:单[一份个本]|一[份个本套]|一种|同一).{0,8}手册|"
        r"(?:没[有测]|未|不).{0,6}(?:速度|耗时|时延)",
    },
}


def coverage(language: str, record: dict) -> list[str]:
    body = record["why"] + "\n" + record["trade"]
    return [key for key, pattern in ANCHORS[language].items() if re.search(pattern, body)]


def report(result: dict) -> None:
    print(json.dumps(result, ensure_ascii=False))
    if path := os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(path).open("a", encoding="utf-8") as stream:
            stream.write(
                "\n### Qwen3.5-0.8B · 双语导读\n\n"
                "| 来源语言 | 首稿通过 | 最终通过 | 解读和建议覆盖的要点 |\n"
                "| --- | --- | --- | --- |\n"
            )
            for lang, row in result["probes"].items():
                first = "是" if row["first"] else "否"
                final = "是" if row["accepted"] else "否"
                hits = len(row["covered"])
                stream.write(f"| {lang} | {first} | {final} | {hits}/{len(ANCHORS[lang])} |\n")
            stream.write(
                f"\n共覆盖 {result['hits']}/{result['possible']} 个预设要点。"
                "退回稿件计零，命中词组不代表事实正确。\n\n"
                f"同批分段检查保留 {result['layout']['sentences']} 个完整原句，"
                f"分为 {result['layout']['paragraphs']} 段，不计入导读分数。\n\n"
                f"服务启动 {result['starts']} 次，收到 {result['requests']} 个请求，"
                f"共用 {result['elapsed_s']} 秒。进程已退出，临时模型目录已删除。\n"
            )


def check(model_dir: Path, release: Path, local: Path | None, *, threads: int = 4) -> dict:
    if threads < 1 or (
        threads != 4 and (local is None or os.getenv("CI") or os.getenv("GITHUB_ACTIONS"))
    ):
        raise ValueError("custom thread counts require local files outside CI")
    ranker = EvidenceRanker(model_dir, strict=True)
    adapter, digest = load_release(release)
    checks = Counter()
    probes = {}
    started = time.monotonic()

    # Only the paths and budget differ from an hourly refresh. Exercise
    # the real dispatch, retry, review, sealing and teardown code.
    server = WriterServer(adapter, budget=200, local=local, threads=threads)
    with handle_termination(), closing(BatchWriter(start=lambda: (server, digest))) as writer:
        for lang, (title, text) in zip(ANCHORS, PROBES, strict=True):
            hint = reading_hint(title, "source_brief", "## 来源摘要/节选\n\n> " + text, ranker)
            source = Material(title, text, hint["spans"], hint.get("outline", {}))
            before = writer.counts.copy()
            sent = server.requests
            stored = writer.write(source, ranker)
            delta = writer.counts - before
            requests = server.requests - sent
            malformed = sum(
                delta["guide." + k] for k in ("field_count", "field_name", "invalid_text")
            )
            if (
                writer.stopped
                or requests not in (1, 2)
                or requests != delta.total()
                or malformed == requests
                or any(not key.startswith("guide.") for key in delta)
            ):
                raise ValueError("probe did not return a structured guide")
            if stored:
                validate_generated(source, json.loads(json.dumps(stored)))
            checks["accepted" if stored else "rejected"] += 1
            probes[lang] = {
                "first": bool(stored) and requests == 1,
                "accepted": bool(stored),
                "requests": requests,
                "covered": coverage(lang, stored["guide"]) if stored else [],
            }
        hint = reading_hint(
            LAYOUT_TITLE, "source_brief", "## 来源摘要/节选\n\n> " + LAYOUT_STORY, ranker
        )
        material = Material(LAYOUT_TITLE, LAYOUT_STORY, hint["spans"], hint.get("outline", {}))
        sent = server.requests
        article = prepare_reading(material, ranker, writer).get("article", {})
        if (
            server.requests != sent + 1
            or writer.stopped
            or article.get("adapter") != digest
            or not article.get("perspective")
        ):
            raise ValueError("probe did not choose a verified paragraph layout")
        blocks = paragraphs(material, json.loads(json.dumps(article)))
        if "".join(blocks) != LAYOUT_STORY:
            raise ValueError("probe altered source content")
        notice = (
            "Introducing Grok 5. We’re launching Grok 5 in beta, our new frontier model for "
            "coding, engineering, and knowledge work."
        )
        if (
            not supports("Grok 5 Beta", notice, "preview")
            or writer.review_event(prompt("Grok 5 Beta", notice)) != "beta"
        ):
            raise ValueError("official preview classification failed")
    if (
        server.starts != 1
        or server.requests != 2 + sum(row["requests"] for row in probes.values())
        or server.process.poll() is None
        or server.sock.parent.exists()
    ):
        raise ValueError("writer service lifetime incorrect")
    result = {
        "starts": server.starts,
        "threads": server.threads,
        "requests": server.requests,
        "tokens": server.output_tokens,
        "startup_s": server.startup_s,
        "stopped": True,
        "temporary_files": 0,
        "checks": checks,
        "attempts": writer.counts,
        "announcement": {"requests": 1, "preview": True},
        "probes": probes,
        "layout": {"requests": 1, "sentences": len(article["spans"]), "paragraphs": len(blocks)},
        "hits": sum(len(row["covered"]) for row in probes.values()),
        "possible": sum(map(len, ANCHORS.values())),
        "elapsed_s": round(time.monotonic() - started, 2),
    }
    report(result)
    if not checks["accepted"] or max(len(row["covered"]) for row in probes.values()) < 2:
        raise ValueError("no reviewed probe covered at least two expected details")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("--release", type=Path, default=RELEASE)
    parser.add_argument(
        "--local", type=Path, help="Use hash-verified local assets for offline diagnostics"
    )
    parser.add_argument(
        "--threads", type=int, default=4, help="CPU threads for local diagnostics outside CI"
    )
    args = parser.parse_args()
    check(args.model_dir, args.release, args.local, threads=args.threads)
