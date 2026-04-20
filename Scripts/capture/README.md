# Local Capture Worker

Локальный worker обслуживает архитектуру:

`Telegram -> n8n -> GitHub API -> Inbox/Telegram -> Codex worker -> enrichment / filing`

## Что делает worker

- подхватывает raw capture-notes из `Технический продакт-менеджмент/Inbox/Telegram`
- для `voice` пытается локально сделать транскрипт
- запускает `codex exec --oss --local-provider ollama` для enrichment
- если local Codex OSS не может использовать текущую модель, падает в direct `Ollama JSON mode`
- при однозначном домене создаёт draft note внутри соответствующего домена
- если тема спорная, оставляет note в `Inbox` с `review_required: true`

## Файлы

- `codex_capture_worker.py` — основной worker
- `stt_runner.py` — локальная транскрибация voice
- `run_capture_worker.sh` — shell-wrapper для `launchd`
- `com.pernya.obsidian-capture.plist` — шаблон `LaunchAgent`
- `schemas/` — JSON schema для structured output из Codex

## Установка

1. Создайте `Scripts/capture/.env` на основе `.env.example`
2. Убедитесь, что работает `Ollama`
3. Установите зависимости voice-STT:

```bash
brew install ffmpeg
python3 -m venv Scripts/capture/.venv
Scripts/capture/.venv/bin/pip install -r Scripts/capture/requirements-stt.txt
```

4. Протестируйте вручную:

```bash
Scripts/capture/run_capture_worker.sh
```

5. Установите `launchd`:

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
