"""Local Qwen CPU workshop. Teacher references are labels, never model inputs.

Run outside CI. The output directory is a review artifact.
Neither training nor evaluation edits Posts or approves an adapter for use.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# This CLI never needs torch on an Actions runner, even when invoked by mistake.
if os.getenv("CI") or os.getenv("GITHUB_ACTIONS"):
    raise SystemExit("Run training locally. CI only loads reviewed adapters.")

import torch  # noqa: E402
from peft import LoraConfig, PeftModel, get_peft_model  # noqa: E402

from processor.writing import (  # noqa: E402
    BASE,
    REVISION,
    VERSION,
    check_draft,
    exercise,
    messages,
    parse,
    publication_messages,
)
from processor.writing_model import Writer, encode, load_base, prepare, sha256  # noqa: E402
from scripts.writer_checkpoint import checkpoint, fingerprint, restore  # noqa: E402
from scripts.writer_corpus import Lesson, collect, manifest, split, stats  # noqa: E402

SEED = 314159
BATCH = 4
EPOCHS = 3
PEAK_LR = 0.00018
PRACTICE_LR = 0.00012


def save(path: Path, data) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    os.replace(tmp, path)


def samples(rows: list[Lesson], tok, prompt_for=messages):
    result = []
    skipped = Counter()
    for row in rows:
        for task, ref in row.references.items():
            try:
                check_draft(row.material, task, parse(task, ref))
            except ValueError as error:
                skipped[f"{task}.{error}"] += 1
                continue
            prompt = encode(tok, prompt_for(row.material, task))
            answer = tok.encode(ref, add_special_tokens=False) + [tok.eos_token_id]
            if len(prompt) + len(answer) > 1400:
                skipped["length"] += 1
                continue
            result.append((torch.tensor([prompt + answer]), len(prompt), task))
    return result, dict(skipped)


def loss(model, example):
    """Compute loss only for assistant tokens. Never allocate prompt-sized logits."""
    ids, start, _ = example
    base = model.get_base_model()
    hidden = base.model(input_ids=ids, use_cache=False).last_hidden_state
    # A causal prediction at n - 1 is scored against token n, including EOS.
    logits = base.lm_head(hidden[0, start - 1 : -1])
    return torch.nn.functional.cross_entropy(logits.float(), ids[0, start:])


@torch.no_grad()
def dev_loss(model, tasks) -> dict:
    model.eval()
    totals, counts = Counter(), Counter()
    for sample in tasks:
        task = sample[-1]
        totals[task] += float(loss(model, sample))
        counts[task] += 1
    return {task: round(totals[task] / counts[task], 5) for task in totals}


def initial_adapter(base):
    # Freezing the lower blocks also avoids retaining their activations on CPU.
    config = LoraConfig(
        r=8,
        lora_alpha=16,
        lora_dropout=0.03,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=[
            "q_proj",
            "k_proj",
            "v_proj",
            "o_proj",
            "gate_proj",
            "up_proj",
            "down_proj",
        ],
        layers_to_transform=list(range(12, 24)),
    )
    return get_peft_model(base, config)


def train(tok, base, parts, out: Path, practice_from: Path | None = None):
    extra = {}
    if practice_from:
        from scripts.export_writer import checked_run
        from scripts.writer_practice import exercise_hash, practice

        parent = checked_run(practice_from)
        if parent.get("practice") or parent["history"][-1]["epoch"] != parent["epochs"]:
            raise ValueError("use the completed archive run as the starting point")
        # Use the same inputs as the production CLI. The examples are new,
        # fictional and disjoint from every archive partition.
        parts = practice(parts)
        training, skipped = samples(parts["train"], tok, publication_messages)
        dev, dev_skipped = samples(parts["dev"], tok, publication_messages)
        if skipped or dev_skipped or len(training) < 32:
            raise ValueError("incomplete writing exercises")
        extra["practice"] = {
            "parent": parent,
            "exercises_sha256": exercise_hash(),
            "inputs_sha256": fingerprint({}, training, dev),
        }
        peak_lr = PRACTICE_LR
        model = PeftModel.from_pretrained(
            base,
            str(practice_from / "adapter"),
            is_trainable=True,
            local_files_only=True,
            use_safetensors=True,
        )
    else:
        training, skipped = samples(parts["train"], tok)
        dev, dev_skipped = samples(parts["dev"], tok)
        if len(training) < 90:
            raise ValueError("not enough grounded examples")
        model = initial_adapter(base)
        peak_lr = PEAK_LR
    if sum(t[-1] == "guide" for t in dev) < 6:
        raise ValueError("not enough independent development examples")
    model.print_trainable_parameters()
    params = [p for p in model.parameters() if p.requires_grad]
    if any("lora_" not in name for name, p in model.named_parameters() if p.requires_grad):
        raise ValueError("unfrozen base model parameter")
    optimizer = torch.optim.AdamW(params, lr=peak_lr, weight_decay=0.01)
    batches = math.ceil(len(training) / BATCH)
    total_steps = EPOCHS * batches
    warmup = max(1, total_steps // 12)
    step = 0
    report = {
        "model": BASE,
        "revision": REVISION,
        "recipe": VERSION,
        "seed": SEED,
        "peak_lr": peak_lr,
        "batch": BATCH,
        "epochs": EPOCHS,
        "trainable": sum(p.numel() for p in params),
        "lessons": stats(parts),
        "tasks": dict(Counter(t[-1] for t in training)),
        "train_rejections": skipped,
        "dev_rejections": dev_skipped,
        **extra,
    }
    print("setup", report)
    state_path = out / "training-state.safetensors"
    signature = fingerprint(report, training, dev)
    completed = 0
    partial_loss = 0.0
    if state_path.exists():
        saved = restore(state_path, signature, params, optimizer)
        completed, partial_loss = saved["step"], saved["loss_sum"]
        report = saved["report"]
        if completed > total_steps or len(report["history"]) != (completed - 1) // batches + 1:
            raise ValueError("invalid checkpoint position")
        print("resuming after update", completed, "of", total_steps)
    else:
        report["history"] = [{"epoch": 0, "dev": dev_loss(model, dev)}]
        print("initial dev", report["history"][0])
    best = min(row["dev"]["guide"] for row in report["history"])
    rng = random.Random(SEED)
    for epoch in range(1, EPOCHS + 1):
        # Replay the same permutations on resume. The checkpoint at an epoch
        # boundary is written before validation, so replay that validation too.
        rng.shuffle(training)
        if epoch < len(report["history"]):
            step += batches
            continue
        model.train()
        epoch_start = time.monotonic()
        epoch_loss, partial_loss = partial_loss, 0.0
        for offset in range(0, len(training), BATCH):
            step += 1
            if step <= completed:
                continue
            ratio = min(1.0, step / warmup)
            if step > warmup:
                ratio = (
                    0.1
                    + 0.9 * (1 + math.cos(math.pi * (step - warmup) / (total_steps - warmup))) / 2
                )
            for group in optimizer.param_groups:
                group["lr"] = peak_lr * ratio
            batch = training[offset : offset + BATCH]
            optimizer.zero_grad(set_to_none=True)
            for example in batch:
                item_loss = loss(model, example)
                (item_loss / len(batch)).backward()
                epoch_loss += item_loss.detach().item()
            torch.nn.utils.clip_grad_norm_(params, 1.0, error_if_nonfinite=True)
            optimizer.step()
            checkpoint(state_path, signature, report, step, epoch_loss, params, optimizer)
            if step == 1 or step % 4 == 0:
                print(
                    "step",
                    step,
                    "/",
                    total_steps,
                    "epoch",
                    epoch,
                    "seconds",
                    round(time.monotonic() - epoch_start),
                    "mean loss",
                    round(epoch_loss / (offset + len(batch)), 4),
                )
        scores = dev_loss(model, dev)
        result = {"epoch": epoch, "train": round(epoch_loss / len(training), 5), "dev": scores}
        report["history"].append(result)
        print("epoch results", result)
        # Model selection never sees the test partition.
        if scores["guide"] < best:
            best = scores["guide"]
            model.save_pretrained(
                out / "adapter", safe_serialization=True, save_embedding_layers=False
            )
            path = out / "adapter" / "adapter_config.json"
            settings = json.loads(path.read_text())
            settings["base_model_name_or_path"] = BASE
            settings["revision"] = REVISION
            save(path, settings)
            (path.parent / "README.md").unlink(missing_ok=True)
            report["files"] = {p.name: sha256(p) for p in path.parent.iterdir() if p.is_file()}
            report["best_epoch"] = epoch
        save(out / "training.json", report)
    if "best_epoch" not in report:
        raise ValueError("no checkpoint improved unseen guide loss")
    return model


def evaluate(tok, model, rows, out: Path, name: str, *, raw=False, guides_only=False):
    writer = Writer(tok, model)
    results = []
    stats = Counter()
    for row in rows:
        for task in row.references:
            if guides_only and task != "guide":
                continue
            start = time.monotonic()
            drafts = exercise(row.material, task, writer, raw=raw, retries=0 if raw else 1)
            results.append(
                {
                    "article": row.material.key,
                    "task": task,
                    "source": row.source,
                    "attempts": drafts,
                    "seconds": round(time.monotonic() - start, 2),
                }
            )
            stats[task + ".count"] += 1
            stats[task + ".initial"] += int(not drafts[0]["error"])
            stats[task + ".accepted"] += int(not drafts[-1]["error"])
            save(out / (name + ".json"), results)
            # Content is kept out of runner logs, including workflow commands in
            # untrusted text. The downloadable JSON retains every actual attempt.
            print(
                name,
                row.material.key[:8],
                task,
                results[-1]["seconds"],
                [d["error"] or "ok" for d in drafts],
            )
    print(name, dict(stats))
    return dict(stats)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("stage", choices=["baseline", "train", "student"])
    parser.add_argument(
        "--practice-from",
        type=Path,
        help="Continue a finished archive adapter on separate exercises, in a new directory.",
    )
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(ROOT):
        parser.error("keep private training checkpoints outside the repository")
    if args.practice_from and (
        args.stage != "train"
        or args.output.resolve().is_relative_to(args.practice_from.resolve())
        or args.practice_from.resolve().is_relative_to(args.output.resolve())
    ):
        parser.error("practice requires train and a separate output directory")
    args.output.mkdir(parents=True, exist_ok=True)
    parts = split(collect())
    print("articles and formats", stats(parts))
    random.seed(SEED)
    torch.manual_seed(SEED)
    prepare(args.directory)
    tok, base = load_base(args.directory)
    print("pinned writer loaded", BASE, REVISION, "CPU threads", torch.get_num_threads())
    if args.stage == "baseline":
        save(args.output / "split.json", manifest(parts))
        # Compare the same unseen prompts before any updates to the model.
        for raw in (True, False):
            evaluate(
                tok,
                base,
                parts["dev"],
                args.output,
                "base" if raw else "harness",
                raw=raw,
                guides_only=True,
            )
    elif args.stage == "train":
        path = args.output / "split.json"
        if path.exists() and json.loads(path.read_text()) != manifest(parts):
            raise ValueError("release or teachers changed after baseline")
        save(path, manifest(parts))
        train(tok, base, parts, args.output, args.practice_from)
    else:
        model = PeftModel.from_pretrained(base, str(args.output / "adapter"), local_files_only=True)
        evaluate(tok, model.merge_and_unload(safe_merge=True), parts["dev"], args.output, "student")


if __name__ == "__main__":
    main()
