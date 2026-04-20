#!/bin/zsh
set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${PATH:-}"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VAULT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
QUEUE_ROOT="${AUTOMATION_QUEUE_ROOT:-$VAULT_ROOT/automation}"
INBOX_DIR="$QUEUE_ROOT/inbox"

mkdir -p "$INBOX_DIR"

PROMPT="${1:-Reply with exactly QUEUE_OK and nothing else.}"
STAMP="$(/bin/date -u +%Y-%m-%dT%H-%M-%SZ)"
TASK_ID="${STAMP}_manual_test"
TMP_PATH="$INBOX_DIR/task-$TASK_ID.tmp"
JSON_PATH="$INBOX_DIR/task-$TASK_ID.json"
CREATED_AT="$(/bin/date -u +%Y-%m-%dT%H:%M:%SZ)"

cat > "$TMP_PATH" <<EOF
{
  "task_id": "$TASK_ID",
  "created_at": "$CREATED_AT",
  "source": "manual",
  "type": "codex_job",
  "payload": {
    "prompt": $(/usr/bin/python3 - <<'PY' "$PROMPT"
import json, sys
print(json.dumps(sys.argv[1], ensure_ascii=False))
PY
)
  }
}
EOF

/bin/mv "$TMP_PATH" "$JSON_PATH"
echo "Queued task: $JSON_PATH"
