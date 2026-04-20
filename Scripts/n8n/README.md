# n8n Telegram Ingress

Этот контур обслуживает Telegram capture для Obsidian.

Primary сценарий:

`Telegram -> local n8n -> raw note in vault -> Execute Command -> Codex CLI -> git push`

Remote `n8n + GitHub API` остаётся допустимым fallback, если нужен always-on ingress при выключенном Mac. Но если `n8n` уже поднят локально и ты хочешь, чтобы он отправлял команды прямо в Codex, именно local mode теперь считается основным.

## Почему нужен HTTPS

`Telegram Trigger` в `n8n` регистрирует webhook в Telegram. Telegram принимает только публичный `https://` URL с валидным сертификатом.

Если `n8n` запущен локально на `localhost` без внешнего HTTPS, trigger падает с ошибкой:

`Bad Request: bad webhook: An HTTPS URL must be provided for webhook`

## Что входит в папку

- `docker-compose.yml` — вариант для удалённого `n8n + Caddy`
- `Caddyfile` — TLS reverse proxy
- `.env.example` — переменные окружения без секретов
- `workflows/telegram_capture_v1.json` — импортируемый workflow blueprint
- `workflows/README.md` — ручная доводка workflow после импорта, включая local `Execute Command -> Codex`

## Поддерживаемые режимы

### 1. Local n8n + tunnel + Codex CLI

Используй этот режим, если:

- `n8n` уже крутится на твоём Mac;
- хочешь, чтобы `n8n` сразу вызывал `Codex CLI`;
- хочешь локальную запись в vault и локальный git push.

Что нужно:

- локальный `n8n`
- публичный `https://` URL поверх локального `n8n`
- доступ `n8n` к директории vault
- узел `Execute Command`, который вызывает:

```bash
/bin/zsh /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/capture/run_codex_for_note.sh "{{$json.notePath}}"
```

### 2. Remote n8n + GitHub API

Используй этот режим, только если нужен ingress 24/7 и Mac может быть выключен. В этом случае raw capture идёт через GitHub API, а локальный worker потом делает `pull` и дальнейший enrichment.

## Развёртывание remote-варианта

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

## Что должен делать workflow в local mode

- принимает Telegram DM и `/capture` из supergroup
- фильтрует sender/chat allowlist
- создаёт raw markdown note в `Inbox/Telegram`
- для `voice` сохраняет `.ogg` attachment в `_attachments/telegram`
- вызывает `run_codex_for_note.sh` через `Execute Command`
- даёт Codex самому сделать enrichment, filing и git push

## Что делает workflow intentionally не делает

- не вызывает LLM
- не транскрибирует voice
- не пишет в `daily`
- не редактирует существующие capture notes

За это отвечает локальный `Scripts/capture/codex_capture_worker.py`, который теперь использует обычный `Codex CLI` как primary path.
