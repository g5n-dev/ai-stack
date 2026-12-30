"""Optional local training tests. Run with the requirements-writer environment."""

from __future__ import annotations

import importlib.util
import os
import tempfile
import unittest
from pathlib import Path


@unittest.skipUnless(
    not (os.getenv("CI") or os.getenv("GITHUB_ACTIONS"))
    and all(importlib.util.find_spec(lib) for lib in ("torch", "safetensors")),
    "local CPU training environment only",
)
class CheckpointTest(unittest.TestCase):
    def test_resume_keeps_optimizer_dropout_and_task_order(self):
        import torch

        from scripts.writer_checkpoint import checkpoint, fingerprint, restore

        def fresh():
            model = torch.nn.Linear(16, 8)
            params = list(model.parameters())
            return model, params, torch.optim.AdamW(params, lr=0.002)

        def advance(model, params, optimizer):
            optimizer.zero_grad()
            predictions = model(torch.randn(7, 16))
            torch.nn.functional.dropout(predictions, 0.1).square().mean().backward()
            optimizer.step()

        with tempfile.TemporaryDirectory() as tmp, torch.random.fork_rng(devices=[]):
            torch.manual_seed(7)
            path = Path(tmp) / "progress.safetensors"
            original, params, opt = fresh()
            task = (torch.tensor([[2, 3, 4]]), 1, "guide")
            sig = fingerprint({}, [task], [])
            for i in range(4):
                advance(original, params, opt)
                checkpoint(path, sig, {}, i + 1, 12.5, params, opt)
            for _ in range(3):
                advance(original, params, opt)

            second, copies, opt2 = fresh()
            with self.assertRaises(ValueError):
                restore(path, fingerprint({}, [], [task]), copies, opt2)
            saved = restore(path, sig, copies, opt2)
            self.assertEqual((saved["step"], saved["loss_sum"]), (4, 12.5))
            for _ in range(3):
                advance(second, copies, opt2)
            for before, after in zip(params, copies, strict=True):
                self.assertTrue(torch.equal(before, after))
            self.assertEqual([path], list(path.parent.iterdir()))


if __name__ == "__main__":
    unittest.main()
