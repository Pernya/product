#!/bin/zsh
set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${PATH:-}"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VAULT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
REQUESTS_ROOT="$VAULT_ROOT/automation/local_stt_requests"
LABEL="com.pernya.local-stt-request-consumer"

echo "Requests root: $REQUESTS_ROOT"
echo
echo "launchd:"
if launchctl print "gui/$(id -u)/$LABEL" >/tmp/local-stt-launchd-status.$$ 2>/dev/null; then
  /usr/bin/sed -n '1,12p' "/tmp/local-stt-launchd-status.$$"
else
  echo "not loaded"
fi
/bin/rm -f "/tmp/local-stt-launchd-status.$$"
echo

for dir in inbox processing done failed; do
  path="$REQUESTS_ROOT/$dir"
  if [[ -d "$path" ]]; then
    count=$(/usr/bin/find "$path" -maxdepth 1 -type f ! -name '.gitkeep' | /usr/bin/wc -l | /usr/bin/tr -d ' ')
    echo "$dir: $count"
  else
    echo "$dir: missing"
  fi
done
