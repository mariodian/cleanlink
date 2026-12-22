#!/usr/bin/env python3
"""Global end-to-end test runner for Copy & Clean URL."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_cache
import test_clean


def main() -> int:
    clean_passed, clean_failed = test_clean.run()
    cache_passed, cache_failed = test_cache.run()

    passed = clean_passed + cache_passed
    failed = clean_failed + cache_failed
    print(f"\n{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
