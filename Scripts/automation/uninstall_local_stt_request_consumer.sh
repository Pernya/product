#!/bin/zsh
set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${PATH:-}"

PLIST_NAME="com.pernya.local-stt-request-consumer.plist"
TARGET_PLIST="$HOME/Library/LaunchAgents/$PLIST_NAME"

launchctl unload "$TARGET_PLIST" >/dev/null 2>&1 || true
rm -f "$TARGET_PLIST"

echo "Uninstalled: $TARGET_PLIST"
