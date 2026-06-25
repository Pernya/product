#!/bin/zsh
set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${PATH:-}"

LABEL="com.pernya.telegram-control-plane"
PRINT_OUTPUT="$(launchctl print "gui/$(id -u)/$LABEL" 2>/dev/null || true)"
if [[ -n "$PRINT_OUTPUT" ]]; then
  STATE="$(printf '%s\n' "$PRINT_OUTPUT" | awk -F'= ' '/^[[:space:]]*state = / {print $2; exit}')"
  RUNS="$(printf '%s\n' "$PRINT_OUTPUT" | awk -F'= ' '/^[[:space:]]*runs = / {print $2; exit}')"
  LAST_EXIT="$(printf '%s\n' "$PRINT_OUTPUT" | awk -F'= ' '/^[[:space:]]*last exit code = / {print $2; exit}')"
  echo "launchd: loaded"
  echo "state: ${STATE:-unknown}"
  echo "runs: ${RUNS:-0}"
  echo "last_exit_code: ${LAST_EXIT:-unknown}"
else
  echo "launchd: not loaded"
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
if [[ -f "$SCRIPT_DIR/../../automation/telegram_control_plane/state/last_run.json" ]]; then
  /bin/cat "$SCRIPT_DIR/../../automation/telegram_control_plane/state/last_run.json"
fi
