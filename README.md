<div align="center">
<h1>Copy &amp; Clean URL</h1>

Strip tracking junk from links on iPhone, iPad, and Mac.<br />Share or copy a URL, and get a clean link on your clipboard — without breaking what matters.

[Release Notes](./RELEASE_NOTES.md) · [Report Bug](https://github.com/mariodian/copy-clean-url/issues/new) · [Request Rule](https://github.com/mariodian/copy-clean-url/issues/new)

[![Version](https://img.shields.io/github/v/release/mariodian/copy-clean-url)](https://github.com/mariodian/copy-clean-url/releases)
[![Platform](https://img.shields.io/badge/platform-iOS%20%7C%20iPadOS%20%7C%20macOS-blue)](#-installation)
[![License](https://img.shields.io/badge/license-MIT-green)](./LICENSE)

<br />

[![Download Shortcut](https://img.shields.io/badge/Apple_Shortcuts-Download_Latest-007AFF?style=for-the-badge&logo=apple&logoColor=white)](https://github.com/mariodian/copy-clean-url/releases/latest/download/Copy-Clean-URL.shortcut)

</div>

## 📋 Table of Contents

- 🤔 [Why Copy & Clean URL?](#-why-copy--clean-url)
- ✨ [Features](#-features)
- 📥 [Installation](#-installation)
- 🚀 [Usage](#-usage)
- 🌐 [Supported Sites](#-supported-sites)
- 🔑 [Permissions](#-permissions)
- 🛠️ [Building from Source](#️-building-from-source)
- 💬 [Contributing](#-contributing)
- 📜 [License](#-license)

## 🤔 Why Copy & Clean URL?

When you copy or share a link from apps like X, YouTube, or Instagram, they tack on tracking parameters (`?s=20`, `?si=...`, `?igsh=...`) that clutter your messages and tie the link back to your account.

**Copy & Clean URL** is a lightweight Apple Shortcut that removes those tracking parameters automatically and puts a clean link on your clipboard — while keeping useful parts like YouTube timestamps.

| Before | After |
| --- | --- |
| `https://x.com/user/status/123456?s=20` | `https://x.com/user/status/123456` |
| `https://youtu.be/dQw4w9WgXcQ?si=abc123XYZ&t=42` | `https://youtu.be/dQw4w9WgXcQ?t=42` |
| `https://www.instagram.com/p/ABC123/?igsh=MzRlODBiNWFlZA==` | `https://www.instagram.com/p/ABC123/` |

## ✨ Features

- **Share Sheet & Clipboard**: run it from the Share Sheet in any app, or run it directly to clean whatever link is already on your clipboard
- **Keeps what matters**: removes only tracking parameters while preserving the path, timestamps, and other functional parameters
- **Fast & automatically updated**: caches [rules.txt](./rules.txt) locally in iCloud Drive and refreshes it automatically once every 24 hours — no need to reinstall when new sites are added
- **Native & lightweight**: runs directly in Apple Shortcuts on iOS, iPadOS, and macOS with no extra app or account required
- **Open & extensible**: community-maintained rules list; anyone can suggest or contribute new sites

## 📥 Installation

1. Download the latest shortcut: [**Copy-Clean-URL.shortcut**](https://github.com/mariodian/copy-clean-url/releases/latest/download/Copy-Clean-URL.shortcut)
2. Open the downloaded file on your iPhone, iPad, or Mac.
3. Tap or click **Add Shortcut** in the Shortcuts app.

## 🚀 Usage

### From the Share Sheet (iOS, iPadOS, macOS)

1. Tap **Share** on a link in Safari, X, YouTube, Instagram, or any other app.
2. Select **Copy & Clean URL**.
3. Paste anywhere — the cleaned link is now on your clipboard.

### From your Clipboard (Shortcuts app or Spotlight)

1. Copy any link as usual.
2. Run **Copy & Clean URL** from the Shortcuts app or Spotlight.
3. Your clipboard is updated with the cleaned link.

## 🌐 Supported Sites

Currently supported domains (including `www.` and `m.` variants):

| Site | What's removed |
| --- | --- |
| **X (`x.com`)** | Share tracking (`s`) |
| **YouTube (`youtu.be`)** | Share identifier (`si`) — timestamps (`t`) are kept |
| **Instagram (`instagram.com`)** | 4-letter tracking parameters (such as `igsh`) |

See [rules.txt](./rules.txt) for the full, live list of rules. Want another site supported? [Open an issue](https://github.com/mariodian/copy-clean-url/issues/new) or submit a pull request.

## 🔑 Permissions

On first run, Apple Shortcuts will ask for three permissions:

| Permission | Why |
| --- | --- |
| `raw.githubusercontent.com` | Downloads [rules.txt](./rules.txt) when the local cache is missing or older than 24 hours |
| iCloud Drive (`Shortcuts/CopyCleanURL/`) | Stores and reads the locally cached `rules.txt` so everyday runs need no network request |
| Clipboard | Reads a copied link (when run without Share Sheet input) and copies the cleaned URL |

### Rules Cache

Rules are cached at `iCloud Drive/Shortcuts/CopyCleanURL/rules.txt` with a **24-hour** refresh interval (controlled by a single `TTL_HOURS` constant in [copy-clean-url.cherri](./copy-clean-url.cherri)). While the cache is fresh, the shortcut reads the local file directly without contacting GitHub. Delete `rules.txt` at any time to force a refresh on the next run.

## 🛠️ Building from Source

The shortcut is written in [Cherri](https://cherrilang.org/) ([copy-clean-url.cherri](./copy-clean-url.cherri), [load-rules.cherri](./load-rules.cherri), and [clean.cherri](./clean.cherri)).

```bash
brew install electrikmilk/cherri/cherri
cherri copy-clean-url.cherri --share=anyone --output="./Copy-Clean-URL.shortcut"
```

For the rules file format, automated macOS tests, and release instructions, see [CONTRIBUTING.md](./CONTRIBUTING.md).

## 💬 Contributing

Contributions are welcome — especially new site rules! See [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines and how to test your changes.

## 📜 License

MIT. See [LICENSE](./LICENSE).
