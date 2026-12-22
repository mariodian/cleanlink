#!/usr/bin/env bash
# Download the signed .shortcut file from its iCloud share link into shortcut/.
# Run this after updating the shortcut and re-sharing it from the Shortcuts app.
#
# Usage: scripts/sync-shortcut.sh [share-id-or-url]
set -euo pipefail

SHARE="${1:-https://www.icloud.com/shortcuts/d2af43e0ab3e44cc906324cc1da1244b}"
ID="${SHARE##*/}"
OUT="$(cd "$(dirname "$0")/.." && pwd)/shortcut/copy-clean-url.shortcut"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

curl -fsS "https://www.icloud.com/shortcuts/api/records/$ID" -o "$tmp/record.json"

url="$(python3 - "$tmp/record.json" <<'PY'
import json, sys
record = json.load(open(sys.argv[1]))
if "signedShortcut" not in record.get("fields", {}):
    sys.exit("share record has no signedShortcut asset")
asset = record["fields"]["signedShortcut"]["value"]
# ${f} is the placeholder for the asset filename; the record name works.
print(asset["downloadURL"].replace("${f}", record["recordName"]))
PY
)"

curl -fsS "$url" -o "$tmp/out.shortcut"

# Signed shortcuts are AEA1 (Apple Encrypted Archive) containers.
if [ "$(head -c 4 "$tmp/out.shortcut")" != "AEA1" ]; then
  echo "unexpected file format: not a signed shortcut" >&2
  exit 1
fi

mkdir -p "$(dirname "$OUT")"
mv "$tmp/out.shortcut" "$OUT"
echo "wrote $OUT ($(wc -c < "$OUT" | tr -d ' ') bytes)"
