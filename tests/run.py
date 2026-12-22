#!/usr/bin/env python3
"""End-to-end test runner for Copy & Clean URL using macOS `shortcuts run`."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES_FILE = ROOT / "rules.txt"
TEST_HARNESS_SRC = ROOT / "tests" / "test-harness.cherri"
TEST_HARNESS_SHORTCUT = ROOT / "tests" / "Copy & Clean URL Test.shortcut"
SHORTCUT_NAME = "Copy & Clean URL Test"

TEST_CASES = [
    (
        "x.com removes s param",
        "https://x.com/user/status/123456?s=20",
        "https://x.com/user/status/123456",
    ),
    (
        "www.x.com strips www prefix when matching",
        "https://www.x.com/user/status/123456?s=20",
        "https://www.x.com/user/status/123456",
    ),
    (
        "m.x.com strips m prefix when matching",
        "https://m.x.com/user/status/123456?s=20",
        "https://m.x.com/user/status/123456",
    ),
    (
        "x.com preserves other params",
        "https://x.com/user/status/123456?s=20&t=keepme",
        "https://x.com/user/status/123456?t=keepme",
    ),
    (
        "youtu.be removes si param",
        "https://youtu.be/dQw4w9WgXcQ?si=abc123XYZ",
        "https://youtu.be/dQw4w9WgXcQ",
    ),
    (
        "youtu.be preserves timestamp param",
        "https://youtu.be/dQw4w9WgXcQ?si=abc123XYZ&t=42",
        "https://youtu.be/dQw4w9WgXcQ?t=42",
    ),
    (
        "youtu.be preserves URL fragment",
        "https://youtu.be/dQw4w9WgXcQ?si=abc123XYZ#chapter-2",
        "https://youtu.be/dQw4w9WgXcQ#chapter-2",
    ),
    (
        "instagram.com removes 4-letter tracking param",
        "https://www.instagram.com/p/ABC123/?igsh=MzRlODBiNWFlZA==",
        "https://www.instagram.com/p/ABC123/",
    ),
    (
        "unmatched domain is left untouched",
        "https://example.com/page?s=20&si=123",
        "https://example.com/page?s=20&si=123",
    ),
]


def compile_shortcuts() -> None:
    subprocess.run(["cherri", str(ROOT / "copy-clean-url.cherri")], check=True, cwd=ROOT)
    subprocess.run(["cherri", str(TEST_HARNESS_SRC)], check=True, cwd=ROOT)


def ensure_shortcut_installed() -> None:
    result = subprocess.run(
        ["shortcuts", "list"], capture_output=True, text=True, check=True
    )
    installed = set(result.stdout.splitlines())
    if SHORTCUT_NAME not in installed:
        print(
            f"Shortcut '{SHORTCUT_NAME}' is not installed in the Shortcuts app yet.\n"
            f"Import it once by running:\n\n"
            f"  open '{TEST_HARNESS_SHORTCUT.relative_to(ROOT)}'\n\n"
            f"Then re-run: python3 tests/run.py",
            file=sys.stderr,
        )
        sys.exit(1)


def run_case(url: str, rules: str) -> str:
    payload = json.dumps({"url": url, "rules": rules})
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tmp:
        tmp.write(payload)
        tmp_path = Path(tmp.name)
    try:
        result = subprocess.run(
            ["shortcuts", "run", SHORTCUT_NAME, "-i", str(tmp_path), "-o", "-"],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()
    finally:
        tmp_path.unlink(missing_ok=True)


def main() -> int:
    compile_shortcuts()
    ensure_shortcut_installed()

    rules = RULES_FILE.read_text()
    passed = 0
    failed = 0

    for name, input_url, expected in TEST_CASES:
        actual = run_case(input_url, rules)
        if actual == expected:
            print(f"PASS: {name}")
            passed += 1
        else:
            print(f"FAIL: {name}")
            print(f"  input:    {input_url}")
            print(f"  expected: {expected}")
            print(f"  actual:   {actual}")
            failed += 1

    print(f"\n{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
