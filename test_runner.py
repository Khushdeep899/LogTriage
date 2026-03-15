#!/usr/bin/env python3
"""Test runner for logtriage."""

import unittest

from src.logtriage.cli import run
from src.logtriage.tests.test_core import _Tests

if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(_Tests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print("\nTest result:", "PASS" if result.wasSuccessful() else "FAIL")
    raise SystemExit(0 if result.wasSuccessful() else 1)
