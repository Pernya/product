# n8n Telegram Ingress

Этот контур обслуживает Telegram capture для Obsidian.

Primary сценарий для Docker mode:

`Telegram -> n8n (Docker) -> automation/inbox -> worker (macOS) -> Codex.app`

Прямой `Execute Command -> Codex` остаётся допустим только для native `n8n` на macOS-хосте. Для Docker-контейнера основной режим теперь — файловая очередь.

## Почему нужен HTTPS

`Telegram Trigger` в `n8n` регистрирует webhook в Telegram. Telegram принимает только публичный `https://` URL с валидным сертификатом.

Если `n8n` запущен локально на `localhost` без внешнего HTTPS, trigger падает с ошибкой:

`Bad Request: bad webhook: An HTTPS URL must be provided for webhook`

## Что входит в папку

- `docker-compose.yml` — вариант для удалённого `n8n + Caddy`
- `Caddyfile` — TLS reverse proxy
- `.env.example` — переменные окружения без секретов
- `workflows/telegram_capture_v1.json` — импортируемый workflow blueprint
- `workflows/README.md` — routing по доступным workflow mode
- `workflows/telegram_capture_local_mode.md` — old native-macOS mode
- `workflows/telegram_capture_queue_mode.md` — Docker-safe queue mode, пошагово по нодам
- `workflows/telegram_capture_queue_mode.json` — импортируемый Docker-safe queue blueprint

## Поддерживаемые режимы

### 1. Docker n8n + automation queue

Используй этот режим, если:

- `n8n` крутится в Docker;
- `Codex.app` доступен только на macOS-хосте;
- нужна событийная очередь без прямого вызова Codex из контейнера.

Что нужно:

- контейнер `n8n`
- публичный `https://` URL поверх локального `n8n`
- bind mount `${LOCAL_VAULT_PATH}/automation:/automation`
- локальный worker `Scripts/automation/codex_queue_worker.py`
- queue-mode workflow из `workflows/telegram_capture_queue_mode.json`
- при необходимости подробная расшифровка из `workflows/telegram_capture_queue_mode.md`

### 2. Native n8n + direct Codex

Используй этот режим только если `n8n` запущен не в Docker, а нативно на macOS-хосте. Тогда допустим прямой `Execute Command -> Codex CLI`.

## Развёртывание remote-варианта

```bash
cd Scripts/n8n
cp .env.example .env
docker compose up -d
```

После этого:

1. зайди в `https://<N8N_HOST>`
2. создай Telegram credentials в `n8n`
3. для Docker queue mode импортируй `workflows/telegram_capture_queue_mode.json`
4. подставь реальные credentials и переменные окружения
5. активируй workflow

## Что должен делать workflow в Docker queue mode

- принимает Telegram DM и `/capture` из supergroup
- фильтрует sender/chat allowlist
- создаёт JSON task
- пишет `task-*.tmp` в `/automation/inbox`
- атомарно переименовывает `.tmp -> .json`
- не обрабатывает задачу сам

## Что workflow intentionally не делает

- не вызывает LLM
- не вызывает локальный Codex
- не выполняет host-команды
- не пишет в `daily`
- не редактирует состояние задач вручную

За это отвечает локальный `Scripts/automation/codex_queue_worker.py`, который следит за `automation/inbox`, делает редкий reconcile и сам запускает `Codex.app` на хосте.
