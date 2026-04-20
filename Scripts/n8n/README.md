# n8n Telegram Ingress

Этот контур поднимает `n8n` как удалённый webhook-ingress для Telegram.

## Почему нужен HTTPS

`Telegram Trigger` в `n8n` регистрирует webhook в Telegram. Telegram принимает только публичный `https://` URL с валидным сертификатом.

Если `n8n` запущен на `localhost` или plain HTTP, trigger падает с ошибкой:

`Bad Request: bad webhook: An HTTPS URL must be provided for webhook`

## Что входит в папку

- `docker-compose.yml` — production-раскладка `n8n + Caddy`
- `Caddyfile` — TLS reverse proxy
- `.env.example` — переменные окружения без секретов
- `workflows/telegram_capture_v1.json` — импортируемый workflow blueprint
- `workflows/README.md` — ручная доводка workflow после импорта, включая voice attachment branch

## Развёртывание

```bash
cd Scripts/n8n
cp .env.example .env
docker compose up -d
```

После этого:

1. зайди в `https://<N8N_HOST>`
2. создай Telegram credentials в `n8n`
3. импортируй `workflows/telegram_capture_v1.json`
4. подставь реальные credentials и переменные окружения
5. активируй workflow

## Что делает workflow

- принимает Telegram DM и `/capture` из supergroup
- фильтрует sender/chat allowlist
- создаёт raw markdown note в `Inbox/Telegram`
- для `voice` сохраняет `.ogg` attachment в `_attachments/telegram`
- не вызывает AI и не делает классификацию домена

## Что делает workflow intentionally не делает

- не вызывает LLM
- не транскрибирует voice
- не пишет в `daily`
- не редактирует существующие capture notes

За это отвечает локальный `Scripts/capture/codex_capture_worker.py`.
