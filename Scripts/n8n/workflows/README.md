# Workflows

## `telegram_capture_v1.json`

Это импортируемый базовый blueprint для `Telegram -> GitHub raw capture`.

Что уже покрыто:

- `Telegram Trigger`
- allowlist по `user_id` и `supergroup`
- routing `text | link | voice`
- создание raw markdown note через GitHub API
- Telegram ack после сохранения note

## Что нужно проверить после импорта

1. Telegram credentials в `Telegram Trigger`
2. Telegram credentials в `Ack Text or Link`
3. env vars:
   - `TELEGRAM_ALLOWED_USER_ID`
   - `TELEGRAM_ALLOWED_GROUP_ID`
   - `GITHUB_TOKEN`
   - `GITHUB_REPO`
   - `GITHUB_BRANCH`
   - `GITHUB_CAPTURE_BASE`
   - `GITHUB_ATTACHMENT_BASE`

## Voice attachment branch

Для production-контура добавь после `Route Capture Type -> voice` следующие узлы:

1. `HTTP Request: Get Telegram File`
   - `GET https://api.telegram.org/bot{{$env.TELEGRAM_BOT_TOKEN}}/getFile?file_id={{$json.voice_file_id}}`
2. `HTTP Request: Download Voice`
   - `GET https://api.telegram.org/file/bot{{$env.TELEGRAM_BOT_TOKEN}}/{{$json.result.file_path}}`
   - response as file / binary
3. `HTTP Request: Create Voice Attachment via GitHub API`
   - `PUT https://api.github.com/repos/{{$env.GITHUB_REPO}}/contents/{{ encodeURIComponent($json.attachmentPath) }}`
   - `content = $binary.data.data`
4. `Create Note via GitHub API`
   - note уже должен ссылаться на `attachment_path`

Причина, почему это вынесено отдельной проверкой: бинарные настройки `HTTP Request` в разных версиях `n8n` отличаются, и после импорта их нужно руками подтвердить в UI.
