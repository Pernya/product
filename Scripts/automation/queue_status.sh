#!/bin/zsh
set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${PATH:-}"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VAULT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
QUEUE_ROOT="${AUTOMATION_QUEUE_ROOT:-$VAULT_ROOT/automation}"
LABEL="com.pernya.codex-automation-queue"

echo "Queue root: $QUEUE_ROOT"
echo
echo "launchd:"
if launchctl print "gui/$(id -u)/$LABEL" >/tmp/codex-launchd-status.$$ 2>/dev/null; then
  /usr/bin/sed -n '1,12p' "/tmp/codex-launchd-status.$$"
else
  echo "not loaded"
fi
/bin/rm -f "/tmp/codex-launchd-status.$$"
echo

for dir in inbox processing done failed results state locks logs; do
  path="$QUEUE_ROOT/$dir"
  if [[ -d "$path" ]]; then
    count=$(/usr/bin/find "$path" -maxdepth 1 -type f ! -name '.gitkeep' | /usr/bin/wc -l | /usr/bin/tr -d ' ')
    echo "$dir: $count"
  else
    echo "$dir: missing"
  fi
done
