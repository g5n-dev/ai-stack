"""Export only AI Stack's trained, fixed-shape LoRA for llama.cpp, locally.

The reviewed manifest and adapter can travel together in git. All original
weights, optimizer state and reference prose stay out of the release.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from processor.writer_service import ADAPTER, RUNTIME, WEIGHTS, load_release  # noqa: E402
from processor.writing import BASE, REVISION, VERSION  # noqa: E402
from processor.writing_model import sha256  # noqa: E402
from scripts.writer_corpus import collect, manifest, split  # noqa: E402


def tensor_map() -> dict[str, tuple[str, tuple[int, int]]]:
    """This recipe never trains linear attention, norms, biases or embeddings."""
    result = {}
    for layer in range(12, 24):
        projections = [
            ("mlp.gate", "ffn_gate", 1024, 3584),
            ("mlp.up", "ffn_up", 1024, 3584),
            ("mlp.down", "ffn_down", 3584, 1024),
        ]
        if layer in {15, 19, 23}:
            projections.extend(
                [
                    ("self_attn.q", "attn_q", 1024, 4096),
                    ("self_attn.k", "attn_k", 1024, 512),
                    ("self_attn.v", "attn_v", 1024, 512),
                    ("self_attn.o", "attn_output", 2048, 1024),
                ]
            )
        for source, target, width, height in projections:
            for side, shape in (("A", (8, width)), ("B", (height, 8))):
                key = f"base_model.model.model.layers.{layer}.{source}_proj.lora_{side}.weight"
                result[key] = (f"blk.{layer}.{target}.weight.lora_{side.lower()}", shape)
    return result


def convert(path: Path, destination: Path) -> None:
    import gguf
    import numpy as np
    from safetensors.numpy import load_file

    tensors = load_file(path)
    mapping = tensor_map()
    if tensors.keys() != mapping.keys():
        raise ValueError("unexpected adapter tensors")
    out = gguf.GGUFWriter(destination, "qwen35")
    try:
        out.add_type(gguf.GGUFType.ADAPTER)
        out.add_string(gguf.Keys.Adapter.TYPE, "lora")
        out.add_float32(gguf.Keys.Adapter.LORA_ALPHA, 16.0)
        out.add_name("AI Stack · " + VERSION)
        out.add_license("apache-2.0")
        out.add_base_model_count(1)
        out.add_base_model_name(0, BASE)
        out.add_base_model_version(0, REVISION)
        for key, (name, shape) in mapping.items():
            # Both formats use [rank, input] and [output, rank] for these
            # projections. GGUFWriter handles GGML's reversed shape metadata.
            values = tensors[key].astype(np.float16)
            if values.shape != shape or not np.isfinite(values).all() or not np.any(values):
                raise ValueError(f"invalid adapter tensor: {name}")
            out.add_tensor(name, values)
        out.write_header_to_file()
        out.write_kv_data_to_file()
        out.write_tensors_to_file()
    finally:
        out.close()
    # Read back every FP16 coefficient before allowing a release.
    read = gguf.GGUFReader(destination)
    restored = {t.name: t.data for t in read.tensors}
    for key, (name, _) in mapping.items():
        if not np.array_equal(tensors[key].astype(np.float16), restored[name]):
            raise ValueError("export round trip failed")


def checked_run(training: Path) -> dict:
    """The same data and integrity checks precede further teaching and export."""
    report = json.loads((training / "training.json").read_text())
    adapter = training / "adapter"
    for name in ("adapter_config.json", "adapter_model.safetensors"):
        if (adapter / name).is_symlink() or sha256(adapter / name) != report["files"][name]:
            raise ValueError("training checkpoint integrity check failed")
    recipe = json.loads((adapter / "adapter_config.json").read_text())
    if (
        recipe["base_model_name_or_path"],
        recipe["revision"],
        recipe["r"],
        recipe["lora_alpha"],
        recipe["peft_type"],
    ) != (BASE, REVISION, 8, 16, "LORA"):
        raise ValueError("wrong LoRA configuration")
    if (report["model"], report["revision"], report["recipe"], report["trainable"]) != (
        BASE,
        REVISION,
        VERSION,
        1_597_440,
    ):
        raise ValueError("wrong training run")
    if json.loads((training / "split.json").read_text()) != manifest(split(collect())):
        raise ValueError("reference set changed after training")
    if "practice" in report:
        from scripts.writer_practice import exercise_hash

        if report["practice"]["exercises_sha256"] != exercise_hash():
            raise ValueError("practice material changed after training")
    epoch = report["best_epoch"]
    if (
        epoch < 1
        or report["history"][epoch]["dev"]["guide"] >= report["history"][0]["dev"]["guide"]
    ):
        raise ValueError("no improvement on the development split")
    return report


def export(training: Path, output: Path) -> None:
    if os.getenv("CI") or os.getenv("GITHUB_ACTIONS"):
        raise SystemExit("Export adapters locally. CI is inference only.")
    if output.resolve().is_relative_to((ROOT / "blog").resolve()):
        raise ValueError("keep model files outside the site")
    report = checked_run(training)
    adapter = training / "adapter"
    epoch = report["best_epoch"]
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        stage = Path(tmp)
        filename = stage / ADAPTER
        convert(adapter / "adapter_model.safetensors", filename)
        metadata = {
            "base": BASE,
            "revision": REVISION,
            "recipe": VERSION,
            "parameters": report["trainable"],
            "adapter": {
                "file": ADAPTER,
                "bytes": filename.stat().st_size,
                "sha256": sha256(filename),
            },
            "weights_sha256": WEIGHTS.sha256,
            "runtime_sha256": RUNTIME.sha256,
            "split_sha256": sha256(training / "split.json"),
            "training": report,
        }
        (stage / "manifest.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        load_release(stage)
        for name in (ADAPTER, "manifest.json"):
            os.replace(stage / name, output / name)
    print(f"Exported epoch {epoch}: {metadata['adapter']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("training", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    export(args.training, args.output)
