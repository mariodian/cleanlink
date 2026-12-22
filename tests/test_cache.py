#!/usr/bin/env python3
"""End-to-end rules cache TTL tests using macOS `shortcuts run`."""

import http.server
import os
import shutil
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from helpers import ROOT, compile_shortcut, ensure_shortcut_installed, run_shortcut_json

CACHE_HARNESS_SRC = ROOT / "tests" / "cache-test-harness.cherri"
CACHE_HARNESS_SHORTCUT = ROOT / "tests" / "Copy & Clean URL Cache Test.shortcut"
CACHE_SHORTCUT_NAME = "Copy & Clean URL Cache Test"
SHORTCUTS_ICLOUD_DIR = (
    Path.home()
    / "Library"
    / "Mobile Documents"
    / "iCloud~is~workflow~my~workflows"
    / "Documents"
)


class _RulesServer:
    def __init__(self) -> None:
        self.body = "x.com - s\n"
        self.requests = 0
        server_ref = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                server_ref.requests += 1
                data = server_ref.body.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, format: str, *args: object) -> None:
                pass

        self._httpd = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        self.port = self._httpd.server_address[1]
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.port}/rules.txt"

    def close(self) -> None:
        self._httpd.shutdown()
        self._httpd.server_close()


def run() -> tuple[int, int]:
    compile_shortcut(ROOT / "copy-clean-url.cherri")
    compile_shortcut(CACHE_HARNESS_SRC)
    ensure_shortcut_installed(CACHE_SHORTCUT_NAME, CACHE_HARNESS_SHORTCUT)

    passed = 0
    failed = 0
    cache_dir_name = f"CopyCleanURLTest-{os.getpid()}"
    cache_dir = SHORTCUTS_ICLOUD_DIR / cache_dir_name
    cache_file = cache_dir / "rules.txt"
    cache_rel_path = f"{cache_dir_name}/rules.txt"
    server = _RulesServer()

    def invoke(ttl_hours: int = 24) -> str:
        return run_shortcut_json(
            CACHE_SHORTCUT_NAME,
            {
                "rulesUrl": server.url,
                "cacheDir": cache_dir_name,
                "cachePath": cache_rel_path,
                "ttlHours": ttl_hours,
            },
        )

    def check(name: str, condition: bool, detail: str = "") -> None:
        nonlocal passed, failed
        if condition:
            print(f"PASS: {name}")
            passed += 1
        else:
            print(f"FAIL: {name}")
            if detail:
                print(f"  {detail}")
            failed += 1

    try:
        shutil.rmtree(cache_dir, ignore_errors=True)

        # 1. Missing cache creates folder, downloads rules, and writes cache
        server.body = "x.com - s\n"
        server.requests = 0
        out = invoke(24)
        check(
            "cache: missing cache creates folder and downloads",
            out == "x.com - s"
            and server.requests == 1
            and cache_file.exists()
            and cache_file.read_text().strip() == "x.com - s",
            f"out={out!r}, requests={server.requests}, exists={cache_file.exists()}",
        )

        # 2. Fresh cache reads local file with 0 HTTP requests
        server.body = "should-not-be-fetched.com - x\n"
        server.requests = 0
        out = invoke(24)
        check(
            "cache: fresh cache skips network",
            out == "x.com - s" and server.requests == 0,
            f"out={out!r}, requests={server.requests}",
        )

        # 3. 23h-old cache stays fresh (< 24h TTL)
        t_23h = time.time() - (23 * 3600)
        os.utime(cache_file, (t_23h, t_23h))
        server.requests = 0
        out = invoke(24)
        check(
            "cache: 23h-old cache stays fresh",
            out == "x.com - s" and server.requests == 0,
            f"out={out!r}, requests={server.requests}",
        )

        # 4. Future mtime (clock skew) stays fresh
        t_future = time.time() + (2 * 3600)
        os.utime(cache_file, (t_future, t_future))
        server.requests = 0
        out = invoke(24)
        check(
            "cache: future mtime stays fresh",
            out == "x.com - s" and server.requests == 0,
            f"out={out!r}, requests={server.requests}",
        )

        # 5. Stale cache (25h old) refreshes and overwrites local file
        t_25h = time.time() - (25 * 3600)
        os.utime(cache_file, (t_25h, t_25h))
        server.body = "youtu.be - si\n"
        server.requests = 0
        out = invoke(24)
        check(
            "cache: stale cache refreshes and overwrites",
            out == "youtu.be - si"
            and server.requests == 1
            and cache_file.read_text().strip() == "youtu.be - si",
            f"out={out!r}, requests={server.requests}, file={cache_file.read_text()!r}",
        )

        # 6. Empty existing cache file with fresh mtime still refreshes
        cache_file.write_text("")
        now = time.time()
        os.utime(cache_file, (now, now))
        server.body = "instagram.com - igsh\n"
        server.requests = 0
        out = invoke(24)
        check(
            "cache: empty existing cache with fresh mtime refreshes",
            out == "instagram.com - igsh"
            and server.requests == 1
            and cache_file.read_text().strip() == "instagram.com - igsh",
            f"out={out!r}, requests={server.requests}, file={cache_file.read_text()!r}",
        )

        # 7. Empty or whitespace-only download on stale cache preserves existing file
        for label, bad_body in [("empty", ""), ("whitespace", "   \n\t  ")]:
            t_25h = time.time() - (25 * 3600)
            os.utime(cache_file, (t_25h, t_25h))
            server.body = bad_body
            server.requests = 0
            invoke(24)
            check(
                f"cache: {label} download preserves existing cache",
                server.requests == 1
                and cache_file.read_text().strip() == "instagram.com - igsh",
                f"requests={server.requests}, file={cache_file.read_text()!r}",
            )
    finally:
        server.close()
        shutil.rmtree(cache_dir, ignore_errors=True)

    return passed, failed


def main() -> int:
    passed, failed = run()
    print(f"\n{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
