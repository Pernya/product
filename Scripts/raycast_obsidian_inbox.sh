#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Obsidian Quick Inbox
# @raycast.mode silent

# Optional parameters:
# @raycast.icon 🧠
# @raycast.argument1 { "type": "text", "placeholder": "Введи мысль или ссылку..." }

# Documentation:
# @raycast.description Быстрое добавление мыслей в локальный Inbox сегодняшней Daily Note
# @raycast.author Sanal

# Конфигурация путей
OBSIDIAN_VAULT="/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан"
DAILY_FOLDER="$OBSIDIAN_VAULT/daily"

# Получаем текущую дату для названия файла
DATE=$(date +"%Y-%m-%d")
TIME=$(date +"%H:%M")
DAILY_FILE="$DAILY_FOLDER/$DATE.md"

# Текст из Raycast
INPUT="$1"

# Проверяем, существует ли папка
if [ ! -d "$DAILY_FOLDER" ]; then
  mkdir -p "$DAILY_FOLDER"
fi

# Проверяем, существует ли файл. Если нет, создаем минимальный daily note.
if [ ! -f "$DAILY_FILE" ]; then
  echo "---" > "$DAILY_FILE"
  echo "date: $DATE" >> "$DAILY_FILE"
  echo "tags: [daily]" >> "$DAILY_FILE"
  echo "---" >> "$DAILY_FILE"
  echo "# 🗓 $DATE" >> "$DAILY_FILE"
  echo "" >> "$DAILY_FILE"
  echo "## Inbox" >> "$DAILY_FILE"
  echo "" >> "$DAILY_FILE"
fi

# Проверяем, есть ли заголовок Inbox, если нет - добавляем
if ! grep -q "## Inbox" "$DAILY_FILE"; then
  printf "\n## Inbox\n\n" >> "$DAILY_FILE"
fi

python3 - "$DAILY_FILE" "$TIME" "$INPUT" <<'PY'
from pathlib import Path
import re
import sys

path = Path(sys.argv[1])
timestamp = sys.argv[2]
payload = sys.argv[3].strip()
content = path.read_text()
entry = f"- [ ] {timestamp} capture: {payload}\n"

pattern = re.compile(r"(^## Inbox\s*\n)(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)
match = pattern.search(content)
if not match:
    if not content.endswith("\n"):
        content += "\n"
    content += "\n## Inbox\n\n" + entry
    path.write_text(content)
    raise SystemExit

heading, body = match.groups()
body = body.lstrip("\n")
new_body = entry + ("\n" + body if body else "")
updated = content[:match.start()] + heading + new_body + content[match.end():]
path.write_text(updated)
PY

echo "Добавлено в $DATE.md"
