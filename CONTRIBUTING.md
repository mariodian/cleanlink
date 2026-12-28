# Contributing

Thanks for helping improve the rules. Keep changes small and verifiable.

## Rules guidelines

Rules live in [rules.txt](rules.txt) using one rule per line:

```text
domain - parameter-name-regex[,parameter-name-regex...]
```

- Lines starting with `#` are comments.
- Use the hostname only, without scheme, path, or query string.
- Do not include `www.` or `m.` prefixes. They are ignored during matching.
- Regional TLDs sharing the exact same parameters can be grouped with bracketed TLD syntax (no spaces inside brackets), for example `amazon.[com,co.uk,de] - ...` or `ebay.[com,co.uk,de] - ...`. Distinct domain names (such as `x.com` and `twitter.com`) stay on separate lines.
- Subdomains sharing parameters can be grouped with bracketed subdomain syntax (no spaces inside brackets), for example `[music,podcasts,tv,apps].apple.com - ...`. When a URL matches both a bracketed subdomain rule and a per-subdomain rule (such as `music.apple.com - ...`), all matching rules are combined.
- Each pattern is an ICU regular expression matched against the **full** parameter name (case-insensitively), not its value. For example, `s` matches `?s=20` without matching `?sort=asc`.
- Multiple patterns for one domain are comma-separated.
- `*` rules define global parameters (such as `utm_*`, `fbclid`, `gclid`, `mc_cid`, etc.) stripped from every URL (multiple `*` lines are combined), so do not repeat them in per-domain rules unless needed for backwards compatibility.
- Prefer specific patterns over broad patterns. Avoid patterns that could remove functional parameters.
- Test each rule against real example URLs.

## Testing rules

Before opening a pull request, confirm that:

- The intended parameter is removed.
- Unrelated parameters are preserved.
- The URL path is unchanged.
- The URL fragment (`#...`) is preserved.
- Optional `www.` and `m.` hostname prefixes still match the rule.

### Automated tests (macOS)

You can run the end-to-end test suite against your local `rules.txt` using [Cherri](https://cherrilang.org/) and Apple's `shortcuts` CLI.

**Prerequisites:** macOS, `cherri` (`brew install electrikmilk/cherri/cherri`), and `python3` (uses only the standard library).

1. Compile and import the test shortcuts once:

   ```bash
   cherri tests/test-harness.cherri
   cherri tests/cache-test-harness.cherri
   open 'tests/Copy & Clean URL Test.shortcut'
   open 'tests/Copy & Clean URL Cache Test.shortcut'
   ```

   Click **Add Shortcut** in the Shortcuts app (or **Replace** if updating an existing copy).

2. Run the test suite (or run either suite individually):

   ```bash
   python3 tests/run.py         # all tests
   python3 tests/test_clean.py  # URL cleaning rules only
   python3 tests/test_cache.py  # rules cache TTL only
   ```

`tests/run.py` automatically recompiles `copy-clean-url.cherri`, `tests/test-harness.cherri`, and `tests/cache-test-harness.cherri`, and picks up changes to `rules.txt` on every run. If you modify `clean.cherri`, `load-rules.cherri`, or either test harness, re-open the corresponding `.shortcut` file and click **Replace** so the installed shortcut reflects your changes.

#### Adding test cases

Add new cases to `TEST_CASES` in [tests/test_clean.py](tests/test_clean.py) as `(description, input_url, expected_url)` tuples:

```python
(
    "example.com removes ref param",
    "https://example.com/post?ref=share&page=2#comments",
    "https://example.com/post?page=2#comments",
),
```

## Pre-commit hook

This repository includes a pre-commit hook at `.githooks/pre-commit` that verifies `copy-clean-url.cherri`, `tests/test-harness.cherri`, and `tests/cache-test-harness.cherri` compile before allowing a commit.

Enable it once after cloning:

```bash
git config core.hooksPath .githooks
```

You can also run it manually at any time:

```bash
.githooks/pre-commit
```

## Pull requests

Include the following for every new or changed rule:

- An original URL.
- The expected cleaned URL.
- An explanation of why the parameter is safe to remove.

## Releasing

1. Create `release-notes/vX.Y.Z.md` (the release workflow requires this file and strips a leading `# vX.Y.Z` heading automatically).
2. Add the new version to [RELEASE_NOTES.md](RELEASE_NOTES.md).
3. Commit your changes, tag the release, and push:

   ```bash
   git tag vX.Y.Z
   git push origin main vX.Y.Z
   ```

GitHub Actions will compile, sign, and publish `Copy-Clean-URL.shortcut` to GitHub Releases. Tags containing a hyphen (for example, `v0.2.0-beta.1`) are marked as pre-releases.

## License

By contributing, you agree that your contributions are licensed under the MIT License.
