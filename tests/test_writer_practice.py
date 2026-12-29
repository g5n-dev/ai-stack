"""Small local teaching fixtures must be isolated from real articles and prompts."""

import copy

import pytest
import yaml

from processor.writer_prompt import gloss
from processor.writing import parse, publication_messages
from scripts.writer_corpus import collect, split, stats
from scripts.writer_practice import EXERCISES, lesson, practice


def test_exercises_match_the_runtime_and_are_independent_of_news():
    archive = split(collect())
    batches = practice(archive)
    assert stats(batches) == {
        "train": {"guide": 96, "feature": 48, "diagram": 32},
        "dev": {"guide": 20, "feature": 4, "diagram": 2},
    }
    for batch in batches.values():
        for example in batch:
            for name, reference in example.references.items():
                prompt = publication_messages(example.material, name)
                assert gloss(example.material.title) in prompt[-1]["content"]
                assert reference not in str(prompt)
                record = parse(name, reference)
                assert not any(value in str(prompt) for value in record.values() if len(value) > 14)


def test_reused_exercise_cannot_become_validation_material(tmp_path):
    sample = yaml.safe_load(EXERCISES.read_text())["train"][0]
    duplicate = copy.deepcopy(sample)
    duplicate["title"] += " (another heading)"
    path = tmp_path / "overlap.yaml"
    path.write_text(yaml.safe_dump({"train": [sample], "dev": [duplicate]}))
    with pytest.raises(ValueError, match="overlap"):
        practice({}, path)
    archive = {"test": [lesson(sample)]}
    with pytest.raises(ValueError, match="overlap"):
        practice(archive)


def test_teaching_rejects_unreported_figures_and_out_of_grammar_answers():
    sample = yaml.safe_load(EXERCISES.read_text())["train"][0]
    sample["guide"]["why"] += "多了一句。"
    with pytest.raises(ValueError, match="punctuation"):
        lesson(sample)
    sample["guide"]["why"] = (
        "研究人员保留了原有的车次，再把时刻表换了个字体，测试报告称用时减少了 76%。"
    )
    with pytest.raises(ValueError, match="value"):
        lesson(sample)
