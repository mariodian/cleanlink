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
        "x.com removes a, s, t params",
        "https://x.com/user/status/123456?a=abc123&s=20&t=oldtok",
        "https://x.com/user/status/123456",
    ),
    (
        "x.com preserves other params",
        "https://x.com/user/status/123456?a=abc123&s=20&lang=en",
        "https://x.com/user/status/123456?lang=en",
    ),
    (
        "twitter.com removes ref_src and ref_url",
        "https://twitter.com/user/status/123456?ref_src=twsrc&ref_url=https%3A%2F%2Fexample.com&s=20",
        "https://twitter.com/user/status/123456",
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
        "youtube.com removes tracking params and keeps v and t",
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ&si=abc123&pp=ygU&embeds_referring_euri=https%3A%2F%2Fexample.com&embeds_referring_origin=https%3A%2F%2Fexample.com&t=42",
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=42",
    ),
    (
        "music.youtube.com removes si and feature",
        "https://music.youtube.com/watch?v=dQw4w9WgXcQ&si=abc123&feature=shared",
        "https://music.youtube.com/watch?v=dQw4w9WgXcQ",
    ),
    (
        "instagram.com removes 4-letter tracking param",
        "https://www.instagram.com/p/ABC123/?igsh=MzRlODBiNWFlZA==",
        "https://www.instagram.com/p/ABC123/",
    ),
    (
        "instagram.com removes igshid and preserves img_index",
        "https://www.instagram.com/p/ABC123/?igshid=MzRlODBiNWFlZA==&img_index=2",
        "https://www.instagram.com/p/ABC123/?img_index=2",
    ),
    (
        "threads.net removes xmt and slof",
        "https://www.threads.net/@user/post/C1a2B3?xmt=AQGzKx1&slof=1",
        "https://www.threads.net/@user/post/C1a2B3",
    ),
    (
        "threads.com removes xmt and slof",
        "https://www.threads.com/@user/post/C1a2B3?xmt=AQGzKx1&slof=1",
        "https://www.threads.com/@user/post/C1a2B3",
    ),
    (
        "facebook.com removes share trackers and keeps story_fbid",
        "https://www.facebook.com/permalink.php?story_fbid=123&mibextid=abc&rdid=xyz&__cft__[0]=tok&__tn__=R",
        "https://www.facebook.com/permalink.php?story_fbid=123",
    ),
    (
        "tiktok.com removes share tracking params",
        "https://www.tiktok.com/@user/video/123456?_r=1&_t=ZS-98gq&is_from_webapp=1&sender_device=pc&share_app_name=musically&share_iid=999",
        "https://www.tiktok.com/@user/video/123456",
    ),
    (
        "reddit.com removes utm and share_id and keeps context",
        "https://www.reddit.com/r/mac/comments/abc/title/?utm_source=share&utm_medium=ios_app&share_id=xyz&context=3",
        "https://www.reddit.com/r/mac/comments/abc/title/?context=3",
    ),
    (
        "linkedin.com removes utm, trk, and rcm",
        "https://www.linkedin.com/posts/user_activity-123?utm_source=share&utm_medium=member_ios&rcm=ACoAA&trk=public_post",
        "https://www.linkedin.com/posts/user_activity-123",
    ),
    (
        "pinterest.com removes epik and invite_code",
        "https://www.pinterest.com/pin/123456/?epik=dj0yJnU&invite_code=abc",
        "https://www.pinterest.com/pin/123456/",
    ),
    (
        "open.spotify.com removes si and dlsi",
        "https://open.spotify.com/track/4cOdK2wGLETKBW3PvgPWqT?si=abc123&dlsi=xyz",
        "https://open.spotify.com/track/4cOdK2wGLETKBW3PvgPWqT",
    ),
    (
        "soundcloud.com removes si and utm params",
        "https://soundcloud.com/artist/track?si=abc123&utm_source=clipboard&utm_medium=text",
        "https://soundcloud.com/artist/track",
    ),
    (
        "substack.com removes r and utm params",
        "https://substack.com/home/post/p-123?r=abc12&utm_source=share&triedRedirect=true",
        "https://substack.com/home/post/p-123",
    ),
    (
        "medium.com removes source and gi and keeps sk",
        "https://medium.com/@author/post-123?source=friends_link&gi=abc&sk=secretkey",
        "https://medium.com/@author/post-123?sk=secretkey",
    ),
    (
        "amazon.com removes affiliate and recommendation trackers",
        "https://www.amazon.com/dp/B08N5WRWNW?ref_=cm_sw_r&tag=foo-20&pd_rd_r=1&pd_rd_w=2&pd_rd_wg=3&psc=1",
        "https://www.amazon.com/dp/B08N5WRWNW",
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
