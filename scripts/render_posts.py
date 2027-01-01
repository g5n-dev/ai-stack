#!/usr/bin/env python3
"""Run Hugo with current lineage routing and byte-stable published sources."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ai_stack.lineage import apply_lineage_post_metadata  # noqa: E402
from ai_stack.topic_groups import taxonomy_overrides, without_namesakes  # noqa: E402


def _render_taxonomies(view: Path) -> bool:
    """Hugo constructs native archives before its topic templates run."""
    changed = False
    for path in (view / "posts").rglob("*.md"):
        document = path.read_text(encoding="utf-8")
        if not document.startswith("---\n") or without_namesakes(document) == document:
            continue
        header, boundary, body = document[4:].partition("\n---\n")
        if not boundary:
            continue
        overrides = taxonomy_overrides(yaml.safe_load(header) or {}, document)
        if not overrides:
            continue
        # Replace only the relevant YAML arrays, in reverse offset order. Retain
        # timestamps, quoted titles, source identifiers and the entire body.
        for key, value in reversed(yaml.compose(header).value):
            if key.value in overrides:
                start = header.index(":", key.end_mark.index) + 1
                end = value.end_mark.index
                end = start + len(header[start:end].rstrip())
                labels = json.dumps(overrides[key.value], ensure_ascii=False)
                header = header[:start] + " " + labels + header[end:]
        path.write_text("---\n" + header + boundary + body, encoding="utf-8")
        changed = True
    return changed


@contextmanager
def rendering_input(content: Path, registry: Path) -> Iterator[Path]:
    """Materialize mutable presentation fields only in a private, short-lived copy."""
    if content.is_symlink() or any(item.is_symlink() for item in content.rglob("*")):
        raise ValueError("Hugo content must not contain symbolic links")
    with tempfile.TemporaryDirectory(prefix="ai-stack-hugo-") as directory:
        view = Path(directory) / "content"
        shutil.copytree(content, view)
        report = apply_lineage_post_metadata(
            content_root=view,
            internal_dir=registry,
            apply=True,
            render_only=True,
        )
        # Keep Hugo's ordinary watcher on the original directory when there
        # are no overrides. No generated files are ever written to that tree.
        adjusted = _render_taxonomies(view)
        yield view if report["changed"] or adjusted else content


def main(argv: Sequence[str] | None = None) -> int:
    command = list(sys.argv[1:] if argv is None else argv)
    if command[:1] != ["hugo"]:
        raise SystemExit("usage: python3 scripts/render_posts.py hugo [server] [options]")
    blog = ROOT / "blog"
    with rendering_input(blog / "content", ROOT / "data/lineage") as source:
        return subprocess.run(
            [*command, "--contentDir", str(source)], cwd=blog, check=False
        ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
