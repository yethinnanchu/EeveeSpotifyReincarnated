#!/usr/bin/env bash
# Remove Watch app artifacts before ipapatch scans an IPA while keeping normal
# app extensions and PlugIns intact.

set -euo pipefail

IPA="${1:-}"
[ -f "$IPA" ] || { echo "usage: $0 path/to/Eevee.ipa" >&2; exit 1; }

IPA_ABS=$(cd "$(dirname "$IPA")" && pwd)/$(basename "$IPA")
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

( cd "$WORK" && unzip -q "$IPA_ABS" )

PAYLOAD="$WORK/Payload"
[ -d "$PAYLOAD" ] || { echo "no Payload/ directory in IPA" >&2; exit 1; }

# Watch bundles can be nested in the app, embedded PlugIns, or included at the
# Payload root. Match Watch-specific bundle names without removing normal appex.
find "$PAYLOAD" -type d \
    \( -name 'Watch' -o -name 'WatchKit' -o -name 'WatchKitSupport' \
       -o -name 'com.apple.WatchPlaceholder' -o -name 'WatchPlaceholder' \
       -o -name 'Watch.app' -o -name 'WatchApp.app' -o -name '*.watchkitapp' \) \
    -prune -exec rm -rf {} +

rm -f "$IPA_ABS"
( cd "$WORK" && zip -qyr "$IPA_ABS" . )
