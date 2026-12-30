#!/usr/bin/env python3
"""Download immutable GTE assets to an external cache, verifying both files."""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path
from tempfile import NamedTemporaryFile

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from processor.reading_model import ASSETS, REPOSITORY, REVISION, check_file  # noqa: E402


def _download(name: str, target: Path, size: int) -> None:
    url = f"https://huggingface.co/{REPOSITORY}/resolve/{REVISION}/{name}"
    with NamedTemporaryFile(dir=target.parent, delete=False) as tmp:
        path = Path(tmp.name)
        try:
            with requests.get(url, stream=True, timeout=(10, 35)) as response:
                response.raise_for_status()
                for chunk in response.iter_content(1024 * 1024):
                    if tmp.tell() + len(chunk) > size:
                        raise ValueError(f"oversized model asset: {name}")
                    tmp.write(chunk)
            tmp.flush()
            if not check_file(path, name):
                raise ValueError(f"incorrect model asset: {name}")
            os.replace(path, target)
        finally:
            path.unlink(missing_ok=True)


def prepare(directory: Path) -> None:
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    for name, (size, _) in ASSETS.items():
        target = directory / Path(name).name
        if check_file(target, name):
            continue
        for attempt in range(3):
            try:
                _download(name, target, size)
                break
            except requests.RequestException as exc:
                status = exc.response.status_code if exc.response is not None else None
                if attempt == 2 or (
                    status is not None and status not in {408, 429, 500, 502, 503, 504}
                ):
                    raise
                time.sleep(2**attempt)
    print(f"Verified {REPOSITORY} at {REVISION}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    prepare(parser.parse_args().directory)
