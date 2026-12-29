"""Pinned CPU-only Qwen student shared by local training and CI inference."""

from __future__ import annotations

import hashlib
import os
import tempfile
import time
from pathlib import Path

from processor.writing import BASE, REVISION

ASSETS = {
    "config.json": (2907, "b90b86f35c8e6925ef74ee04d0e758f0a845c83a42089ad82bbaa948de9b4204"),
    "tokenizer.json": (
        12_807_982,
        "5f9e4d4901a92b997e463c1f46055088b6cca5ca61a6522d1b9f64c4bb81cb42",
    ),
    "tokenizer_config.json": (
        16_709,
        "49e2b6e395f959f077f1e992b338919c0d4a9732fc6e613995e06557f843500c",
    ),
    "chat_template.jinja": (
        7755,
        "273d8e0e683b885071fb17e08d71e5f2a5ddfb5309756181681de4f5a1822d80",
    ),
    "model.safetensors.index.json": (
        50_900,
        "d8a08838a613b025eb7952ed9db11696213e57e76a375661ef5c12f9dd5dcf4e",
    ),
    "model.safetensors-00001-of-00001.safetensors": (
        1_746_942_600,
        "04b1c301231dd422b8860db31311ab2721511346a32cb1e079c4c4e5f1fe4696",
    ),
}
TOKENS = {"guide": 300, "feature": 490, "diagram": 224}


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def valid(path: Path, size: int, digest: str) -> bool:
    return (
        path.is_file()
        and not path.is_symlink()
        and path.stat().st_size == size
        and sha256(path) == digest
    )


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
                        raise RuntimeError(
                            f"Qwen download failed: {name} ({type(exc).__name__})"
                        ) from None
                    time.sleep(2**attempt)
                finally:
                    tmp.unlink(missing_ok=True)


def load_base(directory: Path):
    """No pickle, remote code, dynamic import from model files, or Hub fallback."""
    if not all(valid(directory / name, *pair) for name, pair in ASSETS.items()):
        raise ValueError("missing or invalid CPU writer assets")
    import torch
    from transformers import Qwen2Tokenizer, Qwen3_5ForCausalLM, Qwen3_5TextConfig

    # Only the pinned files enter the model loader, even on a cache hit.
    torch.set_num_threads(min(4, os.cpu_count() or 1))
    with tempfile.TemporaryDirectory(dir=directory.parent) as tmp:
        for name in ASSETS:
            os.link(directory / name, Path(tmp) / name)
        tok = Qwen2Tokenizer.from_pretrained(tmp, local_files_only=True)
        config = Qwen3_5TextConfig.from_pretrained(tmp, local_files_only=True)
        model, report = Qwen3_5ForCausalLM.from_pretrained(
            tmp,
            config=config,
            dtype=torch.float32,
            local_files_only=True,
            use_safetensors=True,
            attn_implementation="sdpa",
            output_loading_info=True,
        )
        if any(report.get(k) for k in ("missing_keys", "mismatched_keys", "error_msgs")):
            raise ValueError("incomplete Qwen text decoder")
    return tok, model.eval()


def encode(tok, prompt: list[dict]) -> list[int]:
    ids = tok.apply_chat_template(
        prompt,
        tokenize=True,
        return_dict=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )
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
                input_ids=ids,
                attention_mask=torch.ones_like(ids),
                max_new_tokens=TOKENS[task],
                do_sample=False,
                use_cache=True,
                repetition_penalty=1.06 if not attempt else 1.12,
                pad_token_id=self.tok.pad_token_id,
                eos_token_id=self.tok.eos_token_id,
            )
        return self.tok.decode(output[0, ids.size(1) :], skip_special_tokens=True).strip()
