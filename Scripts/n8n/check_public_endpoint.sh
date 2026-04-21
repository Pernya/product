#!/bin/zsh
set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${PATH:-}"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ENV_FILE="$SCRIPT_DIR/.env"
PYTHON_BIN="$(command -v python3 || true)"

HOST="${N8N_HOST:-}"
if [[ -z "$HOST" && -f "$ENV_FILE" && -n "$PYTHON_BIN" ]]; then
  HOST="$("$PYTHON_BIN" - "$ENV_FILE" <<'PY'
from pathlib import Path
import sys

env_path = Path(sys.argv[1])
for raw_line in env_path.read_text(encoding="utf-8").splitlines():
    line = raw_line.strip()
    if not line or line.startswith("#") or "=" not in line:
        continue
    key, value = line.split("=", 1)
    if key.strip() == "N8N_HOST":
        print(value.strip())
        break
PY
)"
fi

if [[ -z "$HOST" ]]; then
  echo "N8N_HOST is not set"
  exit 1
fi

echo "Host: $HOST"
echo
echo "A record:"
dig +short "$HOST" A
echo
echo "AAAA record:"
dig +short "$HOST" AAAA
echo
echo "HTTPS probe:"
curl -I --max-time 10 "https://$HOST/" || true
