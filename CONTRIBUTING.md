# Contributing

Thanks for helping improve the rules. Keep changes small and verifiable.

## Rules guidelines

- Use the hostname only, without scheme, path, or query string.
- Do not include `www.` or `m.` prefixes. They are ignored during matching.
- Match parameter names, not values.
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

You can run the end-to-end test suite against your local `rules.txt` using [Cherri](https://cherrilang.org/) and Apple's `shortcuts` CLI:

1. Compile and import the test shortcut once:

   ```bash
   cherri tests/test-harness.cherri
   open 'tests/Copy & Clean URL Test.shortcut'
   ```

   Click **Add Shortcut** in the Shortcuts app.

2. Run the test suite:

   ```bash
   python3 tests/run.py
   ```

Changes to `rules.txt` are picked up automatically on every run. If you modify `clean.cherri` or `tests/test-harness.cherri`, re-import `tests/Copy & Clean URL Test.shortcut` to update the installed test shortcut.

## Pre-commit hook

This repository includes a pre-commit hook at `.githooks/pre-commit` that verifies both `copy-clean-url.cherri` and `tests/test-harness.cherri` compile before allowing a commit.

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

## License

By contributing, you agree that your contributions are licensed under the MIT License.
