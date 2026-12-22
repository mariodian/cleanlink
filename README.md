# copy-clean-url

Rule-based URL cleaning for Apple Shortcuts.

Install the shortcut: [Download latest Copy & Clean URL (.shortcut)](https://github.com/mariodian/copy-clean-url/releases/latest/download/Copy-Clean-URL.shortcut)

The Shortcut downloads a plain-text rules file and removes unwanted query parameters from URLs using domain-specific regular expressions. Everything else in the URL is preserved.

## How it works

1. The Shortcut fetches `rules.txt` from this repository.
2. It reads the URL's hostname and normalizes it by ignoring an optional `www.` or `m.` prefix.
3. It looks up the matching rule for that domain.
4. Each pattern in the rule is matched against query parameter names, not values.
5. Matching parameters are removed. Unrelated query parameters, the URL path, and the fragment are preserved.

## Rules file format

```
domain - parameter-name-regex[,parameter-name-regex...]
```

- One rule per line.
- Lines starting with `#` are comments.
- Domains are hostnames only, without scheme, path, or query string.
- Domain matching ignores optional `www.` and `m.` prefixes.
- Each parameter pattern is a regular expression matched against the parameter name, not its value.
- Multiple patterns for one domain are comma-separated.

## Rules file URL

The Shortcut should retrieve the rules file from:

```
https://raw.githubusercontent.com/mariodian/copy-clean-url/main/rules.txt
```

## Current rules

| Domain | Removes |
| --- | --- |
| `x.com` | The `s` parameter |
| `youtu.be` | The `si` parameter |
| `instagram.com` | Any four-character lowercase parameter name |

The `instagram.com` rule uses `[a-z]{4}`, which is intentionally broad. It assumes Instagram tracking parameters are always four lowercase characters. Review this rule if Instagram changes its URL format.

## Building from source

The shortcut source lives in [copy-clean-url.cherri](copy-clean-url.cherri) and is compiled with [Cherri](https://cherrilang.org/).

```bash
brew install electrikmilk/cherri/cherri
cherri copy-clean-url.cherri --share=anyone --output="./Copy-Clean-URL.shortcut"
```

Pushing a version tag (for example, `v0.1.0`) automatically builds, signs, and publishes `Copy-Clean-URL.shortcut` to GitHub Releases.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
