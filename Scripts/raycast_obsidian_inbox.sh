#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Obsidian Quick Inbox
# @raycast.mode silent

# Optional parameters:
# @raycast.icon 🧠
# @raycast.argument1 { "type": "text", "placeholder": "Введи мысль или ссылку..." }

# Documentation:
# @raycast.description Быстрое добавление мыслей в Inbox на сегодня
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

# Проверяем, существует ли файл. Если нет, создаем с базовым фронтматтером.
if [ ! -f "$DAILY_FILE" ]; then
  echo "---" > "$DAILY_FILE"
  echo "date: $DATE" >> "$DAILY_FILE"
  echo "tags: [daily]" >> "$DAILY_FILE"
  echo "---" >> "$DAILY_FILE"
  echo "# $DATE" >> "$DAILY_FILE"
  echo "" >> "$DAILY_FILE"
  echo "## Inbox" >> "$DAILY_FILE"
fi

# Проверяем, есть ли заголовок Inbox, если нет - добавляем
if ! grep -q "## Inbox" "$DAILY_FILE"; then
  echo "" >> "$DAILY_FILE"
  echo "## Inbox" >> "$DAILY_FILE"
fi

# Добавляем запись в конец секции Inbox
# Идеально просто дописать в конец файла
echo "- [$TIME] $INPUT" >> "$DAILY_FILE"

echo "Добавлено в $DATE.md"
