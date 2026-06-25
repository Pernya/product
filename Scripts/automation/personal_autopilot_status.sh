#!/bin/zsh
set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${PATH:-}"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
LABEL="com.pernya.personal-autopilot"

echo "launchd:"
if launchctl print "gui/$(id -u)/$LABEL" >/tmp/personal-autopilot-status.$$ 2>/dev/null; then
  /usr/bin/sed -n '1,12p' "/tmp/personal-autopilot-status.$$"
else
  echo "not loaded"
fi
/bin/rm -f "/tmp/personal-autopilot-status.$$"

echo
echo "last run:"
if [[ -f "$SCRIPT_DIR/../../automation/personal_autopilot/state/last_run.json" ]]; then
  /bin/cat "$SCRIPT_DIR/../../automation/personal_autopilot/state/last_run.json"
else
  echo "no run summary yet"
fi
