#!/usr/bin/env python3
"""Wrapper directo para ejecutar el cronómetro PRE-08 sin requerir PYTHONPATH."""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from tesis_exp.effort.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
