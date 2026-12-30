"""Atomic, local-only CPU training checkpoints. No dataset or pickled code."""

from __future__ import annotations

import hashlib
import json
import math
import os
import tempfile
from pathlib import Path

import torch
from safetensors import safe_open
from safetensors.torch import save_file


def fingerprint(report, training, dev):
    """Reject resuming when a prompt, label, model setting or row order changed."""
    data = hashlib.sha256(json.dumps(report, sort_keys=True).encode())
    for group in (training, dev):
        data.update(str(len(group)).encode())
        for ids, start, task in group:
            data.update(f"{task}:{start}:{ids.numel()}:".encode())
            data.update(ids.numpy().tobytes())
    return data.hexdigest()


def checkpoint(path: Path, signature, report, step, loss_sum, params, optimizer):
    """Commit AdamW moments, trainable weights, CPU dropout state and position together."""
    tensors = {"rng": torch.random.get_rng_state()}
    for i, p in enumerate(params):
        tensors[f"{i}.weight"] = p.detach()
        for key in ("step", "exp_avg", "exp_avg_sq"):
            tensors[f"{i}.{key}"] = optimizer.state[p][key]
    metadata = json.dumps(
        {"signature": signature, "report": report, "step": step, "loss_sum": loss_sum},
        sort_keys=True,
        allow_nan=False,
    )
    with tempfile.TemporaryDirectory(dir=path.parent) as directory:
        tmp = Path(directory) / path.name
        save_file(tensors, tmp, metadata={"progress": metadata})
        os.replace(tmp, path)


@torch.no_grad()
def restore(path: Path, signature, params, optimizer):
    with safe_open(path, framework="pt", device="cpu") as handle:
        data = json.loads(handle.metadata()["progress"])
        step = data["step"]
        if (
            data["signature"] != signature
            or type(step) is not int
            or step <= 0
            or not math.isfinite(data["loss_sum"])
            or len(handle.keys()) != 4 * len(params) + 1
        ):
            raise ValueError("different or damaged training checkpoint")
        for i, p in enumerate(params):
            for key in ("weight", "step", "exp_avg", "exp_avg_sq"):
                value = handle.get_tensor(f"{i}.{key}")
                if key == "step":
                    if value.numel() != 1 or value.item() != step:
                        raise ValueError("inconsistent optimizer step")
                elif (
                    value.shape != p.shape
                    or value.dtype != p.dtype
                    or not torch.isfinite(value).all()
                ):
                    raise ValueError("invalid checkpoint tensor")
                if key == "weight":
                    p.copy_(value)
                else:
                    optimizer.state[p][key] = value.clone()
        torch.random.set_rng_state(handle.get_tensor("rng"))
        return data
