# Legacy Local Capture Worker

Этот контур оставлен как legacy reference. Он обслуживает два совместимых режима:

- `Telegram -> local n8n -> local vault write -> Codex worker -> git push`
- `Telegram -> n8n -> GitHub API -> Inbox/Telegram -> Codex worker -> git pull -> enrichment / filing`

Для текущего production-контура этот путь больше не используется как основной. Канонический путь сейчас: `Scripts/n8n` + `Scripts/automation`.

## Что делает worker

- подхватывает raw capture-notes из `Технический продакт-менеджмент/Inbox/Telegram`
- для `voice` пытается локально сделать транскрипт
- запускает обычный `codex exec` для enrichment и filing
- умеет обрабатывать весь inbox или один конкретный note из `n8n`
- при желании может использовать `Ollama` только как optional fallback
- при однозначном домене создаёт draft note внутри соответствующего домена
- если тема спорная, оставляет note в `Inbox` с `review_required: true`

## Файлы

- `codex_capture_worker.py` — основной worker
- `run_codex_for_note.sh` — wrapper для `n8n Execute Command`
- `stt_runner.py` — локальная транскрибация voice
- `run_capture_worker.sh` — shell-wrapper для `launchd`
- `com.pernya.obsidian-capture.plist` — шаблон `LaunchAgent`
- `schemas/` — JSON schema для structured output из Codex

## Установка

1. Создайте `Scripts/capture/.env` на основе `Scripts/capture/.env.legacy.example`
2. Убедитесь, что локально работает `Codex CLI`
3. Опционально настройте `Ollama`, только если хочешь offline fallback
4. Установите зависимости voice-STT:

```bash
brew install ffmpeg
python3 -m venv Scripts/capture/.venv
Scripts/capture/.venv/bin/pip install -r Scripts/capture/requirements-stt.txt
```

5. Протестируйте worker вручную:

```bash
Scripts/capture/run_capture_worker.sh
```

6. Для точечного запуска из `n8n` используй:

```bash
Scripts/capture/run_codex_for_note.sh "/абсолютный/или/vault-relative/path/to/note.md"
```

7. Установите `launchd`:

```bash
cp Scripts/capture/com.pernya.obsidian-capture.plist ~/Library/LaunchAgents/
launchctl unload ~/Library/LaunchAgents/com.pernya.obsidian-capture.plist 2>/dev/null || true
launchctl load ~/Library/LaunchAgents/com.pernya.obsidian-capture.plist
```

## Поведение git

Worker не делает слепой `git add .`. Он:

- работает только с capture-managed файлами
- коммитит только изменённые capture notes / attachments / drafts
- пропускает `pull/push`, если рабочее дерево грязное вне capture-контура

Это защищает твои ручные изменения в остальных частях vault.

## Что сейчас primary path

- для текущего production-контура это уже не primary path
- основной production-путь теперь: `Scripts/n8n` + `Scripts/automation`
- local direct-exec path оставлен только как legacy reference
- optional fallback: `Ollama`, только если явно включить `CAPTURE_USE_OLLAMA_FALLBACK=true`
