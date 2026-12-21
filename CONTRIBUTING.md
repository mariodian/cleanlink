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

## Pull requests

Include the following for every new or changed rule:

- An original URL.
- The expected cleaned URL.
- An explanation of why the parameter is safe to remove.

## License

By contributing, you agree that your contributions are licensed under the MIT License.
