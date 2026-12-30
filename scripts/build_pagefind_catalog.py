#!/usr/bin/env python3
"""Thin CLI wrapper for the typed Pagefind catalog builder."""

import sys
from pathlib import Path

if __name__ == "__main__":
    # npm runs the file by path, so Python starts its search in scripts/.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from ai_stack.pagefind_catalog import main

    raise SystemExit(main())
