"""Pinned CPU-only Qwen student shared by the CI workshop and full refresh."""
from __future__ import annotations

import hashlib
import os
import tempfile
import time
from pathlib import Path

from processor.writing import BASE, REVISION

ASSETS = {
    "config.json": (659, "18e18afcaccafade98daf13a54092927904649e1dd4eba8299ab717d5d94ff45"),
    "tokenizer.json": (7_031_645, "c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539"),
    "tokenizer_config.json": (7305, "5b5d4f65d0acd3b2d56a35b56d374a36cbc1c8fa5cf3b3febbbfabf22f359583"),
    "model.safetensors": (988_097_824, "fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe"),
}
TOKENS = {"guide": 300, "feature": 490, "diagram": 224}


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def valid(path: Path, size: int, digest: str) -> bool:
    return path.is_file() and not path.is_symlink() and path.stat().st_size == size and sha256(path) == digest


def prepare(directory: Path) -> None:
    import requests

    directory.mkdir(parents=True, exist_ok=True)
    for name, (size, digest) in ASSETS.items():
        path = directory / name
        if valid(path, size, digest):
            continue
        url = f"https://huggingface.co/{BASE}/resolve/{REVISION}/{name}"
        for attempt in range(3):
            with tempfile.NamedTemporaryFile(dir=directory, delete=False) as output:
                tmp = Path(output.name)
                try:
                    with requests.get(url, stream=True, timeout=(10, 75)) as r:
                        r.raise_for_status()
                        for chunk in r.iter_content(1024 * 1024):
                            if output.tell() + len(chunk) > size:
                                raise ValueError(f"oversized Qwen file: {name}")
                            output.write(chunk)
                    output.flush()
                    if not valid(tmp, size, digest):
                        raise ValueError(f"Qwen file integrity check failed: {name}")
                    os.replace(tmp, path)
                    break
                except requests.RequestException as exc:
                    if attempt == 2:
                        raise RuntimeError(f"Qwen download failed: {name} ({type(exc).__name__})") from None
                    time.sleep(2**attempt)
                finally:
                    tmp.unlink(missing_ok=True)


def load_base(directory: Path):
    """No pickle, remote code, dynamic import from model files, or Hub fallback."""
    if not all(valid(directory / name, *pair) for name, pair in ASSETS.items()):
        raise ValueError("missing or invalid CPU writer assets")
    import torch
    from transformers import Qwen2ForCausalLM, Qwen2TokenizerFast

    # Only the four pinned files enter the model loader, even on a cache hit.
    torch.set_num_threads(min(4, os.cpu_count() or 1))
    with tempfile.TemporaryDirectory(dir=directory.parent) as tmp:
        for name in ASSETS:
            os.link(directory / name, Path(tmp) / name)
        tok = Qwen2TokenizerFast.from_pretrained(tmp, local_files_only=True)
        model = Qwen2ForCausalLM.from_pretrained(
            tmp, dtype=torch.float32, local_files_only=True, use_safetensors=True, attn_implementation="sdpa",
        )
    return tok, model.eval()


def encode(tok, prompt: list[dict]) -> list[int]:
    ids = tok.apply_chat_template(prompt, tokenize=True, add_generation_prompt=True)
    if len(ids) > 2048:
        raise ValueError("excessive writer prompt")
    return ids


class Writer:
    def __init__(self, tok, model):
        self.tok = tok
        self.model = model.eval()

    def __call__(self, prompt: list[dict], task: str, attempt: int) -> str:
        import torch

        ids = torch.tensor([encode(self.tok, prompt)], dtype=torch.long)
        with torch.inference_mode():
            output = self.model.generate(
                input_ids=ids, attention_mask=torch.ones_like(ids), max_new_tokens=TOKENS[task],
                do_sample=False, use_cache=True, repetition_penalty=1.06 if not attempt else 1.12,
                pad_token_id=self.tok.pad_token_id, eos_token_id=self.tok.eos_token_id,
            )
        return self.tok.decode(output[0, ids.size(1):], skip_special_tokens=True).strip()
