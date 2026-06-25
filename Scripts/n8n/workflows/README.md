# Workflows

## Which mode to use

- If `n8n` runs in Docker: use `telegram_capture_queue_mode.json` for import and `telegram_capture_queue_mode.md` as the step-by-step explainer
- If `n8n` runs in Docker and you want host-side lecture transcription: use `telegram_lecture_local_stt_request_mode.json` and `telegram_lecture_local_stt_request_mode.md`
- If `n8n` runs natively on macOS and you explicitly want the old direct-exec path: use `telegram_capture_local_mode.md` as a legacy reference
- If you need the old GitHub raw-ingress blueprint: use `telegram_capture_v1.json` as legacy reference

## `telegram_capture_queue_mode.json`

Это импортируемый blueprint для Docker-safe queue mode:

`Telegram -> n8n (Docker) -> /automation/inbox/task-*.json -> macOS worker -> Codex.app`

Что уже покрыто:

- `Telegram Trigger`
- allowlist по `user_id` и `supergroup`
- фильтр `/capture` для группового чата
- детерминированный `task_id`, завязанный на `chat_id + message_id`
- запись `task-*.tmp`
- атомарный `mv` в `task-*.json`
- Telegram ack после постановки задачи в очередь

Что нужно проверить после импорта:

1. Telegram credentials в `Telegram Trigger`
2. Telegram credentials в `Ack Queued`
3. env vars:
   - `TELEGRAM_ALLOWED_USER_ID`
   - `TELEGRAM_ALLOWED_GROUP_ID`
   - `AUTOMATION_QUEUE_ROOT`

## `telegram_capture_v1.json` (legacy)

Это импортируемый базовый blueprint для raw ingress. Для локального `n8n` его нужно довести до сценария:

`Telegram -> raw note in vault -> Execute Command -> Codex CLI`

Что уже покрыто:

- `Telegram Trigger`
- allowlist по `user_id` и `supergroup`
- routing `text | link | voice`
- создание raw markdown note через GitHub API в remote-режиме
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

## Native macOS mode (legacy)

Если `n8n` работает на том же Mac, где лежит vault, preferred схема такая:

1. Вместо GitHub API-узлов записывать raw note и attachment прямо в vault.
2. После создания note добавить узел `Execute Command`.
3. Команда узла:

```bash
/bin/zsh /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/capture/run_codex_for_note.sh "{{$json.notePath}}"
```

4. В `notePath` передавать абсолютный путь до только что созданной capture-note.

Это даёт прямой сценарий `local n8n -> Codex -> git push` без Ollama и без отдельного polling-цикла для конкретного note, но это больше не основной production-путь.

Полная точная сборка local-mode по нодам лежит в:

- `Scripts/n8n/workflows/telegram_capture_local_mode.md`

## Docker queue mode

Если `n8n` работает в Docker, direct `Execute Command -> Codex` больше не считается каноническим путём. Используй:

- `Scripts/n8n/workflows/telegram_capture_queue_mode.md`
- `Scripts/automation/codex_queue_worker.py`
- `automation/` как файловую очередь

## Lecture Local STT mode

Для автоматической расшифровки видеолекций через локальный Mac, а не через Colab, используй отдельный queue-style сценарий:

`n8n -> /automation/local_stt_requests/inbox -> local request consumer -> local STT worker -> outbox -> vault import`

Канонический entrypoint:

```bash
/bin/zsh /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/automation/run_local_stt_request_consumer.sh --once
```

Что делает этот сценарий:

- читает request-файл из `/automation/local_stt_requests/inbox`
- берёт текущий `colab_stt/next_quick_batch.json` или указанный manifest
- ставит batch в `local_stt/queue/inbox`
- локально качает media через `yt-dlp`
- прогоняет `faster-whisper` или `whisper`
- кладёт совместимый manifest в `local_stt/outbox`
- автоматически импортирует transcript обратно в raw lecture notes
- обновляет `colab_stt/upload_ready` и следующий batch

Если `n8n` в Docker и не может вызывать host-command напрямую, канонический path такой:

- workflow пишет `request-*.json` в shared bind mount
- `launchd` на macOS запускает `run_local_stt_request_consumer.sh`
- consumer сам делает `cycle`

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

## Что делает Codex после `Execute Command`

Wrapper `run_codex_for_note.sh` запускает worker по одному note. Дальше worker:

- при необходимости делает STT для `voice`
- обогащает note через `Codex CLI`
- выбирает `domain_candidate`
- либо оставляет note в enriched inbox, либо создаёт domain draft
- делает commit/push только по capture-managed путям
