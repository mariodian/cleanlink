# copy-clean-url

Rule-based URL cleaning for Apple Shortcuts.

## Install

- Add on iCloud: [Copy & Clean URL](https://www.icloud.com/shortcuts/d2af43e0ab3e44cc906324cc1da1244b)
- Download the shortcut file: [shortcut/copy-clean-url.shortcut](shortcut/copy-clean-url.shortcut)

The file in the repository is the signed shortcut as served by iCloud. Tap the download on an iPhone or Mac and open it in Shortcuts.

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

## Updating the shortcut file

After editing the shortcut in the Shortcuts app, share it via iCloud and run:

```
scripts/sync-shortcut.sh
```

It resolves the iCloud share record and copies the signed `.shortcut` asset into `shortcut/`. Pass a share ID or link to use a different record.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
