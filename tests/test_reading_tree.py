"""Provenance and model-independent invariants of article structure and history."""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import pytest
import yaml

from processor.reading_guide import passage_id, reading_hint, sentences
from processor.reading_structure import comparison, outline, reported_rate, valid_outline
from processor.reading_tree import Article, History, anchors, load_history, reasons, valid_links
from scripts.build_reading_guides import (
    validate_explainers,
    validate_stories,
    validate_story_evidence,
    validate_structures,
)

EN = (
    "How do automated evaluators react to answer order? "
    "We audit a judge by reversing the order of two options. "
    "In our financial examples, the average accuracy drops from 79% to 53%. "
    "However, the study remains restricted to one benchmark."
)
ZH = (
    "智能体调用工具时，如何知道自己是不是选错了函数？"
    "我们提出一套逐项核对工具名称和输入格式的流程。实测准确率从42%上升至58%。"
)
TITLE = "Calibration of LLM-as-a-Judge scores"


def test_concept_examples_do_not_pass_off_unsourced_measurements_as_evidence():
    fixture = dict(
        kind="process",
        name="比较两份答案",
        caption="观察位置对选择的影响。",
        items=[["隐去身份", "给答案编号"], ["互换", "交换上下位置"], ["复核", "查看最终选择"]],
    )
    lenses = [{"subjects": ["模型裁判"]}]
    validate_explainers({"模型裁判": fixture}, lenses)
    with pytest.raises(ValueError):
        validate_explainers({"发布平台": fixture}, lenses)
    for patch in (
        {"name": "<a>生造链接</a>"},
        {"caption": "成本降低了 80%"},
        {"kind": "change", "items": [["之前", "50"], ["以后", "90"]]},
        {"items": [["数据", "不足"]]},
    ):
        with pytest.raises(ValueError):
            validate_explainers({"模型裁判": {**fixture, **patch}}, lenses)


def test_story_requires_matching_note_and_supported_comparison():
    key = passage_id(TITLE, EN)
    note = {"sha": {"passage": key}}
    story = dict(
        title="给模型换个位置",
        opening="让机器选答案。",
        concept="专家的意见",
        body="选项不变。",
        section="改判了吗？",
        insight="交换位置再试一次。",
        figure=dict(
            kind="change",
            name="判题准确率",
            items=[["原先", "79"], ["变化后", "53"]],
            caption="相差 26 个百分点。",
        ),
    )
    validate_stories({key: story}, {key: {"title": "模型裁判", "focus": "位置偏差"}}, note)
    validate_story_evidence(story, EN)
    with pytest.raises(ValueError):
        validate_stories({key: story}, {}, {})
    for title in ["<html>", "错误\n标题", "链接 http://example.org", ""]:
        with pytest.raises(ValueError):
            validate_stories({}, {key: {"title": title}}, {})
    for patch in [
        {"items": [["原先", "101"], ["变化后", "53"]]},
        {"kind": "scale"},
        {"name": "<script>"},
    ]:
        with pytest.raises(ValueError):
            validate_stories({key: {**story, "figure": {**story["figure"], **patch}}}, {}, note)
    for change in ["accuracy drops from 53% to 79%", "accuracy was 79%. The recall was 53%"]:
        with pytest.raises(ValueError, match="comparison"):
            validate_story_evidence(story, EN.replace("accuracy drops from 79% to 53%", change))
    for claim in ["相差 27 个百分点。", "只要 20 美元。", "强烈推荐"]:
        with pytest.raises(ValueError):
            validate_story_evidence({**story, "insight": claim}, EN)
    counts = {
        **story,
        "figure": dict(
            kind="scale",
            name="规模",
            caption="来源数据。",
            items=[["场景", "13,890"], ["引擎", "5"], ["形态", "10"], ["环境", "7"]],
        ),
    }
    validate_story_evidence(
        counts, "13,890 scenarios, seven simulators, five engines, ten embodiments."
    )
    with pytest.raises(ValueError, match="count"):
        validate_story_evidence(
            counts, "13,890 scenarios, seven simulators, 15 engines, ten embodiments."
        )


def article(stem, title=TITLE, passage=EN, date="2026-03-18T10:00:00Z"):
    return Article.from_passage(
        stem, title, "https://example.org/" + stem, date, passage, [[0, 48]]
    )


def test_path_keeps_only_complete_supported_sentences_with_the_original_measurement():
    for text, pair in [(EN, ["准确率", "79", "53"]), (ZH, ["准确率", "42", "58"])]:
        path = outline(sentences(text), [])
        assert valid_outline(text, path)
        assert path["compare"] == pair
        assert set(path) >= {"problem", "method", "result"}
        offsets = [tuple(p) for role, p in path.items() if role != "compare"]
        assert len(set(offsets)) == len(offsets)
        assert not valid_outline(text, {**path, "compare": [pair[0], pair[2], pair[1]]})
        assert not valid_outline(text, {**path, "method": path["problem"]})
        assert not valid_outline(text, {**path, "result": [1, 42]})
        assert not valid_outline(text, {"compare": pair})
    assert "limit" in outline(sentences(EN), [])
    assert outline(sentences("There is no description of what was actually measured."), []) == {}


@pytest.mark.parametrize(
    "claim,expected",
    [
        (
            "Our system achieves an 80.9% success rate on all four suites of Trial-X.",
            ["成功率", "80.9", "Trial-X"],
        ),
        ("We report a precision of 89.3% on SensorBench.", ["精确率", "89.3", "SensorBench"]),
        (r"The model attained 61\% recall on TestA.", ["召回率", "61", "TestA"]),
        ("该方法在 EvalSet 测试集上的准确率达到 88.2%。", ["准确率", "88.2", "EvalSet"]),
    ],
)
def test_single_percentage_requires_a_metric_and_scope_from_the_same_result(claim, expected):
    assert reported_rate(claim) == expected
    path = outline(sentences(claim), [])
    assert path["rate"] == expected and valid_outline(claim, path)
    assert not valid_outline(claim, {"rate": expected})
    assert not valid_outline(claim, {**path, "compare": expected})
    for index in range(3):
        changed = expected.copy()
        changed[index] += "1"
        assert not valid_outline(claim, {**path, "rate": changed})


@pytest.mark.parametrize(
    "text",
    [
        "Our model achieves a 72% success rate.",
        "It achieves a 101% success rate on EvalSet.",
        "It achieves a 92% success rate on EvalSet and TaskBench.",
        "It achieves a 92% success rate on EvalSet, Trial-X and Trial-Y.",
        "It achieves a 92% success rate on EvalSet validation split.",
        "We report 86% accuracy on Trial-X v2.0 tests.",
        "We report 86% accuracy on TEST and control groups.",
        "It may achieve a 92% success rate on EvalSet.",
        "The previous work reported 86% accuracy on EvalSet.",
        "The model has not achieved 86% accuracy on EvalSet.",
        "We report 86% accuracy on EvalSet, up from 61% last year.",
        "We report a 42% reduction on EvalSet.",
        "We report 42% accuracy on Sample images.",
        "新方法在 EvalSet 上的准确率未达到 82%。",
        "文章预计新系统在 EvalSet 测试集上的召回率为 66%。",
    ],
)
def test_rates_exclude_ambiguous_amounts_and_qualifiers(text):
    assert reported_rate(text) == []


@pytest.mark.parametrize(
    "text",
    [
        "Revenue drops from 38% to 24% but accuracy stayed the same.",
        "We aim to increase accuracy from 12% to 18%.",
        "Recall does not decrease from 35% to 28%.",
        "Recall drops from 44% to 133%.",
        "The measured accuracy ranges from 79% to 87%.",
        "The success rate improved from 45% to 78% for one model and 55% for another.",
        "Accuracy and recall improved from 23% to 43%.",
        "模型准确率有望从79%提高到86%。",
        "成功率从 30 提升到 70%。",
        "The tests took 8 seconds and our accuracy rose by 2%.",
    ],
)
def test_unrelated_unbounded_or_unobserved_numbers_do_not_become_a_chart(text):
    assert not comparison(text)


def test_untrusted_inline_paths_cannot_bypass_schema_or_quote_contract():
    key = passage_id(TITLE, EN)
    path = outline(sentences(EN), [])
    validate_structures({key: path}, {key: [["article-测试", "a" * 64, "模型裁判"]]})
    for bad in ({"intro": "free prose"}, {"result": [-1, 13]}, {"compare": ["准确率", "98", "99"]}):
        with pytest.raises(ValueError):
            validate_structures({key: bad}, {})
    for link in (
        ["../posts/site", key, "模型裁判"],
        ["a", "b", "模型裁判"],
        ["http://example.org", key, "模型裁判"],
        ["a", key, "OpenAI"],
        ["a", key, "Hacker News"],
    ):
        with pytest.raises(ValueError):
            validate_structures({}, {key: [link]})


def test_tech_relationships_are_time_ordered_deduplicated_and_not_brands():
    root = article("current")
    older = article("old", "模型裁判的评分偏差", ZH, "2026-02-20T09:59:59+08:00")
    other = replace(
        older,
        stem="middle",
        title="评分一致性",
        url="different",
        digest="d" * 64,
        at=older.at + timedelta(days=1),
    )
    later = replace(older, stem="future", at=root.at + timedelta(hours=1))
    for bad in [
        later,
        replace(older, title=root.title),
        replace(older, url=root.url),
        replace(older, at=root.at),
        replace(older, focus=""),
        replace(older, digest=root.digest),
    ]:
        assert not reasons(root, bad)
    assert not anchors("OpenAI and Anthropic on Hacker News", "掘金 GitHub HN AI Agent 大模型")[1]
    assert not anchors("New work on LLMs", "Only a brand like Claude or ChatGPT goes here.")[1]
    links = History([root, older, other, later, replace(older, stem="copy")]).branches(root)
    assert links == [["middle", other.digest, "模型裁判"], ["old", older.digest, "模型裁判"]]
    assert valid_links(links) and not valid_links(links + links)


def test_weak_incidental_mentions_do_not_make_a_branch():
    first = article(
        "a", "A better way to schedule work", "Fine-tuning improves our results in one condition."
    )
    past = article("b", "Computer graphics", "We use fine-tuning in the control.", "2025-01-01")
    assert "模型微调" in first.labels & past.labels
    assert not reasons(first, past)


@pytest.mark.parametrize(
    "text",
    [
        "An LLM agent is invoked to recover from failures. "
        "Without task memory or fine-tuning, it works.",
        "The AI agent does not require a separate agent memory service.",
        "An AI agent runs on the device. Memory usage is a practical concern.",
        "A coding agent fits in less GPU memory.",
        "智能体无需额外的长期记忆，也能完成任务。",
        "Agent 执行任务。记忆测试是另一项工作。",
    ],
)
def test_tree_does_not_infer_memory_across_sentences_or_from_negation(text):
    assert "智能体记忆" not in anchors("", text)[1]
    assert "智能体记忆" in anchors("", text + " We also test agent memory retrieval.")[1]


def test_different_purposes_for_the_same_generic_method_do_not_create_links():
    first = article(
        "a", "Recursive self-improvement", "We study out-of-distribution generalization."
    )
    past = article(
        "b", "Sim-to-real robotics", "Robot manipulation works in simulation.", "2025-01-01"
    )
    assert "领域迁移" in first.labels & past.labels
    assert not reasons(first, past)


def test_without_vectors_links_still_exist_but_a_strict_run_fails_on_inference_errors():
    class NoModel:
        strict = True

        def scores(self, *_):
            raise ValueError("broken inference")

        embed_articles = scores

    model = NoModel()
    current = article("root")
    earlier = article("past", "模型裁判的评分偏差", ZH, "2025-12-30")
    with pytest.raises(ValueError, match="inference"):
        History([earlier], model).branches(current)
    with pytest.raises(ValueError, match="inference"):
        reading_hint(TITLE, "source_brief", "## 来源摘要/节选\n\n> " + EN, model)
    model.strict = False
    assert History([earlier], model).branches(current) == History([earlier]).branches(current)


def test_history_only_uses_indexed_visible_older_public_evidence(tmp_path):
    posts = tmp_path / "content/posts"
    posts.mkdir(parents=True)
    data = tmp_path / "data"
    data.mkdir()
    pages = {}
    for name in (
        "published",
        "archived",
        "quarantined",
        "draft",
        "unindexed",
        "spoof",
        "duplicate",
    ):
        meta = {
            "title": f"模型裁判 {name}",
            "date": "2026-01-10",
            "source": "arxiv",
            "draft": name == "draft",
            "lineage_noindex": name == "duplicate",
            "content_mode": "source_brief",
            "source_capture_mode": "metadata_only" if name == "spoof" else "abstract",
        }
        doc = "## 来源摘要/节选\n\n> " + ZH
        meta["reading_hint"] = reading_hint(meta["title"], meta["content_mode"], doc, None)
        (posts / f"{name}.md").write_text("---\n" + yaml.safe_dump(meta) + "---\n" + doc)
        if name != "unindexed":
            pages[f"posts/{name}.md"] = {
                "status": name if name in {"archived", "quarantined"} else "source_brief"
            }
    (data / "content_quality.json").write_text(json.dumps({"pages": pages}))
    history = load_history(posts, None)
    assert [link[0] for link in history.branches(article("root"))] == ["published"]


def test_evaluation_fixture_and_model_record_agree_with_the_ci_pin():
    from processor.reading_model import ASSETS, REPOSITORY, REVISION

    root = Path(__file__).resolve().parents[1]
    samples = yaml.safe_load((root / "tests/fixtures/reading-evaluation.yaml").read_text())
    assert len(samples) == 24
    assert all(len(set(column)) == 24 for column in zip(*samples, strict=True))
    records = json.loads((root / "docs/benchmarks/reading-20261228.json").read_text())
    selected = next(row for row in records if row["model"] == REPOSITORY)
    assert selected["revision"] == REVISION
    for filename, pair in ASSETS.items():
        assert selected[filename] == list(pair)
