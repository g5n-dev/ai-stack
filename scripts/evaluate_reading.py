#!/usr/bin/env python3
"""Exercise real CPU inference on bilingual probes and the publication path.

No downloads. The default runs the production ranker with strict errors.
Benchmark alternatives are explicit, offline and checked against recorded pins.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from processor.reading_guide import reading_hint, valid_spans  # noqa: E402
from processor.reading_model import REPOSITORY, REVISION, EvidenceRanker  # noqa: E402
from processor.reading_structure import valid_outline  # noqa: E402
from processor.reading_tree import Article, History  # noqa: E402


def evaluate(model: EvidenceRanker) -> dict[str, list[int]]:
    """Each query has one designated match per language, with 23 distractors."""
    rows = yaml.safe_load(
        (ROOT / "tests/fixtures/reading-evaluation.yaml").read_text(encoding="utf-8")
    )
    size = len(rows)
    if size != 24 or any(len(row) != 4 for row in rows):
        raise ValueError("unexpected bilingual sample")
    questions = [r[0] for r in rows] + [r[1] for r in rows]
    evidence = [r[2] for r in rows] + [r[3] for r in rows]
    scores = np.array(model.scores(questions, evidence))

    def hits(matrix) -> list[int]:
        if matrix.shape != (size, size) or not np.all(np.isfinite(matrix)):
            raise ValueError("invalid score matrix")
        order = np.argsort(-matrix, axis=1)
        return [sum(i in line[:k] for i, line in enumerate(order)) for k in (1, 3)]

    results = {}
    for key, a, b in (("zh", 0, 0), ("en", size, size), ("en-zh", size, 0), ("zh-en", 0, size)):
        results[key] = hits(scores[a : a + size, b : b + size])
    vectors = model.embed_articles(evidence)
    results["match-zh"] = hits(vectors[size:] @ vectors[:size].T)
    results["match-en"] = hits(vectors[:size] @ vectors[size:].T)
    return results


def verify_pipeline(model: EvidenceRanker) -> None:
    """Use the same ranker, extractor and link builder as a scheduled refresh."""
    samples = [
        (
            "older",
            "如何给模型裁判做对照？",
            "评分会受到候选顺序的影响，怎样才能识别这种偏差？"
            "我们设计了一组顺序互换的答卷，逐一记录裁判的选择。",
        ),
        (
            "brand",
            "OpenAI and Anthropic",
            "This product announcement describes an interface for managing projects.",
        ),
        (
            "newer",
            "How does an LLM judge grade two options?",
            "Can changing the position of an answer alter a score? "
            "We audit the decision by switching answer order. "
            "The measured accuracy drops from 79% to 53% in the controlled evaluation.",
        ),
    ]
    articles = []
    for i, (stem, title, body) in enumerate(samples):
        hint = reading_hint(title, "source_brief", "## 来源摘要/节选\n\n> " + body, model)
        if not valid_spans(body, hint.get("spans")) or not valid_outline(
            body, hint.get("outline", {})
        ):
            raise ValueError(f"invalid evidence ranker output for {stem}")
        articles.append(
            Article.from_passage(stem, title, stem, f"2026-01-0{i + 1}", body, hint["spans"])
        )
    if hint.get("outline", {}).get("compare") != ["准确率", "79", "53"]:
        raise ValueError("wrong metric, direction or units")
    history = History(articles, model)
    links = history.branches(articles[-1])
    if links != [["older", articles[0].digest, "模型裁判"]] or len(history.vectors) != 2:
        raise ValueError("incorrect multilingual article match")


class BenchmarkModel(EvidenceRanker):
    """Only for rerunning the published comparison, never used in generation."""

    def __init__(self, key: str, directory: Path):
        import onnxruntime as ort
        from tokenizers import Tokenizer

        records = json.loads((ROOT / "docs/benchmarks/reading-20261228.json").read_text())
        record = next(item for item in records if item["key"] == key)
        self.key = key
        for name in ("onnx/model_quantized.onnx", "tokenizer.json"):
            path = directory / Path(name).name
            size, digest = record[name]
            with path.open("rb") as fp:
                if (
                    path.stat().st_size != size
                    or hashlib.file_digest(fp, "sha256").hexdigest() != digest
                ):
                    raise ValueError(f"incorrect asset for {key} {name}")
        self.tokenizer = Tokenizer.from_file(str(directory / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=128)
        self.tokenizer.enable_padding(pad_id={"q3": 151643, "bge": 0}.get(key, 1))
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(
            str(directory / "model_quantized.onnx"), options, providers=["CPUExecutionProvider"]
        )

    def _embed(self, texts):
        chunks = []
        for offset in range(0, len(texts), 16):
            batch = self.tokenizer.encode_batch(texts[offset : offset + 16])
            mask = np.asarray([t.attention_mask for t in batch], dtype=np.int64)
            inputs = {
                "attention_mask": mask,
                "input_ids": np.asarray([t.ids for t in batch], dtype=np.int64),
                "token_type_ids": np.asarray([t.type_ids for t in batch], dtype=np.int64),
            }
            fields = [item.name for item in self.session.get_inputs()]
            if self.key == "q3":
                inputs["position_ids"] = mask.cumsum(1) - 1
                for field in fields:
                    if field.startswith("past_key"):
                        inputs[field] = np.empty((len(batch), 8, 0, 128), dtype=np.float32)
            output = self.session.get_outputs()[0].name
            tokens = self.session.run([output], {k: inputs[k] for k in fields})[0]
            if self.key == "q3":
                vectors = tokens[np.arange(len(batch)), mask.sum(1) - 1, :]
            elif self.key in {"bge", "snow"}:
                vectors = tokens[:, 0, :]
            else:
                vectors = (tokens * mask[:, :, None]).sum(axis=1)
            chunks.append(vectors / np.linalg.norm(vectors, axis=1, keepdims=True))
        return np.vstack(chunks)

    def scores(self, queries, sentences):
        prefix = {
            "bge": "为这个句子生成表示以用于检索相关文章：",
            "q3": (
                "Instruct: Given a question on technical news, retrieve "
                "relevant passages that answer the question.\nQuery:"
            ),
            "e5": "query: ",
            "snow": "query: ",
        }.get(self.key, "")
        passage = "passage: " if self.key == "e5" else ""
        return super().scores([prefix + q for q in queries], [passage + s for s in sentences])

    def embed_articles(self, texts):
        return self._embed(["passage: " + t for t in texts] if self.key == "e5" else texts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--ci", action="store_true", help="Require actual inference and verify article generation"
    )
    mode.add_argument("--candidate", choices=["e5", "mini", "bge", "jina", "snow", "q3"])
    args = parser.parse_args()
    start = time.perf_counter()
    model = (
        BenchmarkModel(args.candidate, args.directory)
        if args.candidate
        else EvidenceRanker(args.directory, strict=True)
    )
    cold_ms = round((time.perf_counter() - start) * 1000)
    results = evaluate(model)
    timings = []
    for _ in range(1 if args.ci else 3):
        start = time.perf_counter()
        if evaluate(model) != results:
            raise ValueError("repeated reading evaluation differs")
        timings.append(round((time.perf_counter() - start) * 1000))
    peak = None
    if sys.platform.startswith("linux"):
        import resource

        peak = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
    print(
        json.dumps(
            {
                "model": args.candidate or REPOSITORY,
                "cold_ms": cold_ms,
                "peak_mib": peak,
                "ms": timings,
                "results": results,
            },
            ensure_ascii=False,
        )
    )
    if not args.ci:
        return
    verify_pipeline(model)
    queries = sum(v[0] for k, v in results.items() if not k.startswith("match-"))
    pairs = sum(v[0] for k, v in results.items() if k.startswith("match-"))
    if queries < 70 or pairs < 40 or min(v[0] for v in results.values()) < 14:
        raise ValueError("multilingual ranking regression")
    summary = (
        f"Verified {REPOSITORY} ({REVISION}) on CPU. Bilingual first matches {queries}/96. "
        f"Cross-language article matches {pairs}/48. Extraction, metric and link checks passed. "
        f"Warm run {timings[0]} ms. Peak RSS {peak} MiB."
    )
    print(summary)
    if path := os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(path).open("a", encoding="utf-8") as stream:
            stream.write(summary + "\n")


if __name__ == "__main__":
    main()
