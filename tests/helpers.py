"""Shared helpers for macOS Shortcuts end-to-end test runners."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def compile_shortcut(src: Path) -> None:
    subprocess.run(["cherri", str(src)], check=True, cwd=ROOT)


def ensure_shortcut_installed(name: str, shortcut_path: Path) -> None:
    result = subprocess.run(
        ["shortcuts", "list"], capture_output=True, text=True, check=True
    )
    installed = set(result.stdout.splitlines())
    if name not in installed:
        print(
            f"Shortcut '{name}' is not installed in the Shortcuts app yet.\n"
            f"Import it once by running:\n\n"
            f"  open '{shortcut_path.relative_to(ROOT)}'\n",
            file=sys.stderr,
        )
        sys.exit(1)


def run_shortcut_json(shortcut_name: str, payload_dict: dict) -> str:
    payload = json.dumps(payload_dict)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tmp:
        tmp.write(payload)
        tmp_path = Path(tmp.name)
    try:
        result = subprocess.run(
            ["shortcuts", "run", shortcut_name, "-i", str(tmp_path), "-o", "-"],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()
    finally:
        tmp_path.unlink(missing_ok=True)
