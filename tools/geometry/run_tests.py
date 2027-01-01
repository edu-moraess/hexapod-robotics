#!/usr/bin/env python3
"""Run the geometry unit tests with repository-local imports configured.

This runner adds tools/geometry to sys.path so the existing flat-module imports
work consistently from the repository root, Colab, and other working dirs.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

GEOMETRY_DIR = Path(__file__).resolve().parent
TESTS_DIR = GEOMETRY_DIR / "tests"

if not TESTS_DIR.is_dir():
    raise SystemExit(f"Test directory not found: {TESTS_DIR}")

sys.path.insert(0, str(GEOMETRY_DIR))

suite = unittest.defaultTestLoader.discover(
    start_dir=str(TESTS_DIR),
    pattern="test_*.py",
)
result = unittest.TextTestRunner(verbosity=2).run(suite)
raise SystemExit(0 if result.wasSuccessful() else 1)
