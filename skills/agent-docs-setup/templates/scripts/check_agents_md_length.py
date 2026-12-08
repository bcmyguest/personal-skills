"""Fail when AGENTS.md grows past its line budget."""

from __future__ import annotations

import sys
from pathlib import Path

MAX_LINES = 20


def main() -> int:
    """Report each file given that is longer than MAX_LINES; exit 1 if any is."""
    status = 0
    for name in sys.argv[1:]:
        count = len(Path(name).read_text(encoding="utf-8").splitlines())
        if count > MAX_LINES:
            print(f"{name}: {count} lines, limit {MAX_LINES}. Move detail into docs/ and link it.")
            status = 1
    return status


if __name__ == "__main__":
    raise SystemExit(main())
