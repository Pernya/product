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
HOSTS_HIT="$(grep -n "[[:space:]]$HOST\\$" /etc/hosts || true)"
if [[ -n "$HOSTS_HIT" ]]; then
  echo "Warning: /etc/hosts overrides this host locally:"
  echo "$HOSTS_HIT"
  echo
fi

echo "Public CNAME via 1.1.1.1:"
dig @1.1.1.1 +short "$HOST" CNAME
echo
echo "Public A record via 1.1.1.1:"
PUBLIC_A="$(dig @1.1.1.1 +short "$HOST" A | tail -n 1)"
if [[ -n "$PUBLIC_A" ]]; then
  echo "$PUBLIC_A"
fi
echo
echo "Public AAAA record via 1.1.1.1:"
PUBLIC_AAAA="$(dig @1.1.1.1 +short "$HOST" AAAA | tail -n 1)"
if [[ -n "$PUBLIC_AAAA" ]]; then
  echo "$PUBLIC_AAAA"
fi
echo
echo "A record:"
dig +short "$HOST" A
echo
echo "AAAA record:"
dig +short "$HOST" AAAA
echo
echo "HTTPS probe:"
if [[ -n "$PUBLIC_A" ]]; then
  curl --resolve "${HOST}:443:${PUBLIC_A}" -I --max-time 10 "https://$HOST/" || true
else
  curl -I --max-time 10 "https://$HOST/" || true
fi
