"""Pinned multilingual retrieval for CI and the article generator."""

from __future__ import annotations

import hashlib
import logging
import os
from functools import lru_cache
from pathlib import Path
from threading import Lock

REPOSITORY = "onnx-community/gte-multilingual-base"
REVISION = "2edbf5e672aab465f9ed4c154a8b61791c082c69"
ASSETS = {
    "onnx/model_quantized.onnx": (
        340_318_797,
        "ab2bd164ebd8ca9003dc49a981b611e849b5d326f504c8873ba76e07fa6c0082",
    ),
    "tokenizer.json": (
        17_082_734,
        "3a56def25aa40facc030ea8b0b87f3688e4b3c39eb8b45d5702b3a1300fe2a20",
    ),
}
logger = logging.getLogger(__name__)


def check_file(path: Path, name: str) -> bool:
    size, expected = ASSETS[name]
    if not path.is_file() or path.stat().st_size != size:
        return False
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest() == expected


class EvidenceRanker:
    """One CPU session, bounded batches and no runtime downloads or remote code."""

    def __init__(self, directory: Path, *, strict: bool = False) -> None:
        self.strict = strict
        for name in ASSETS:
            if not check_file(directory / Path(name).name, name):
                raise ValueError(f"unexpected or missing reading model asset: {name}")
        import onnxruntime as ort
        from tokenizers import Tokenizer

        self.tokenizer = Tokenizer.from_file(str(directory / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=128)
        self.tokenizer.enable_padding(pad_id=1, pad_token="<pad>")
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(
            str(directory / "model_quantized.onnx"),
            sess_options=options,
            providers=["CPUExecutionProvider"],
        )

    def _embed(self, texts: list[str]):
        import numpy as np

        vectors = []
        for start in range(0, len(texts), 16):
            batch = self.tokenizer.encode_batch(texts[start : start + 16])
            inputs = {
                "input_ids": np.asarray([item.ids for item in batch], dtype=np.int64),
                "attention_mask": np.asarray(
                    [item.attention_mask for item in batch], dtype=np.int64
                ),
            }
            (tokens,) = self.session.run(["token_embeddings"], inputs)
            # GTE multilingual is trained for the first token (CLS).
            # Keep a contiguous copy so a small vector never holds an
            # entire batch of per-token hidden states in the history cache.
            pooled = tokens[:, 0, :]
            lengths = np.linalg.norm(pooled, axis=1, keepdims=True)
            if not np.isfinite(lengths).all() or (lengths <= 0).any():
                raise ValueError("invalid reading embedding")
            vectors.append(pooled / lengths)
        return np.vstack(vectors)

    def scores(self, queries: list[str], sentences: list[str]) -> list[list[float]]:
        embeddings = self._embed(queries + sentences)
        return (embeddings[: len(queries)] @ embeddings[len(queries) :].T).tolist()

    def embed_articles(self, texts: list[str]):
        """Normalised article vectors for local reranking. Never shipped to clients."""
        return self._embed(texts)


_initialization = Lock()


@lru_cache(maxsize=1)
def _load(directory: str) -> EvidenceRanker | None:
    try:
        return EvidenceRanker(Path(directory))
    except Exception as exc:  # Optional runtime; a failed load must not block a refresh.
        logger.warning(
            "Local evidence ranking unavailable (%s), using lexical selection", type(exc).__name__
        )
        return None


def local_ranker() -> EvidenceRanker | None:
    directory = os.environ.get("AI_STACK_READING_MODEL_DIR")
    if not directory:
        return None
    # Several crawler workers can reach the first article together. lru_cache
    # alone permits multiple expensive session constructors on a cold miss.
    with _initialization:
        return _load(directory)
