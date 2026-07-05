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
- `docker-compose.cloudflare.yml` — optional fallback для `Cloudflare Tunnel`
- `Caddyfile` — TLS reverse proxy
- `.env.example` — единственный активный env-шаблон для Docker queue mode
- `check_public_endpoint.sh` — быстрый DNS/HTTPS smoke test
- `check_local_endpoint.sh` — локальная проверка UI через `127.0.0.1:5678`
- `workflows/telegram_capture_v1.json` — импортируемый workflow blueprint
- `workflows/README.md` — routing по доступным workflow mode
- `workflows/telegram_capture_local_mode.md` — legacy native-macOS mode
- `workflows/telegram_capture_queue_mode.md` — Docker-safe queue mode, пошагово по нодам
- `workflows/telegram_capture_queue_mode.json` — импортируемый Docker-safe queue blueprint
- `cloudflare_tunnel.md` — fallback-схема для public hostname через Cloudflare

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
- env из `Scripts/n8n/.env.example`
- локальный worker `Scripts/automation/codex_queue_worker.py`
- queue-mode workflow из `workflows/telegram_capture_queue_mode.json`
- при необходимости подробная расшифровка из `workflows/telegram_capture_queue_mode.md`
- для direct exposure DNS должен реально резолвить `N8N_HOST`, это можно проверить через `./check_public_endpoint.sh`

### 1a. Priority path: direct `A/AAAA + Caddy`

Это основной путь.

Нужно:

- `A` record для `N8N_HOST` на публичный IPv4
- при наличии IPv6 — `AAAA`
- проброс `80/443` на машину с Docker
- `docker-compose.yml` + `Caddyfile`

Запуск:

```bash
cd /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/n8n
docker compose up -d
./check_public_endpoint.sh
```

Если публичный DNS ещё не готов, локально на этом Mac можно отдельно проверить UI:

```bash
cd /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/n8n
./check_local_endpoint.sh
```

Это только локальная проверка. Для `Telegram Trigger` всё равно нужен реальный публичный DNS.

### 1b. Fallback path: Cloudflare Tunnel

Если direct exposure не получается, есть готовый fallback:

- `docker-compose.cloudflare.yml`
- `cloudflare_tunnel.md`

Запуск:

```bash
cd /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/n8n
docker compose -f docker-compose.yml -f docker-compose.cloudflare.yml up -d
```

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
4. подставь реальные credentials и переменные окружения из `Scripts/n8n/.env`
5. активируй workflow

Для direct exposure проверь:

```bash
cd /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/n8n
./check_public_endpoint.sh
```

Для локального входа в UI до поднятия DNS:

```bash
cd /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/n8n
./check_local_endpoint.sh
```

Потом добавь в `/etc/hosts`:

```text
127.0.0.1 n8n.pernyaev.ru
```

И открой:

```text
http://n8n.pernyaev.ru:5678/
```

Это не чинит webhook у Telegram, а только даёт локальный доступ к редактору `n8n`.

## Что должен делать workflow в Docker queue mode

- принимает Telegram DM и `/capture` из supergroup
- фильтрует sender/chat allowlist
- создаёт JSON task
- пишет `task-*.tmp` в `/automation/inbox`

## UCP Telegram WebApp

В `Caddyfile` есть отдельный read-only route:

```text
https://<N8N_HOST>/ucp/
```

Он отдаёт статический экспорт из:

```text
Scripts/webapp/ucp-miniapp
```

Обновить webapp из Obsidian:

```bash
cd /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан
python3 Scripts/automation/ucp_webapp_export.py --output Scripts/webapp/ucp-miniapp
```

После публичной проверки URL можно добавить в `Scripts/automation/.env`:

```env
UCP_WEBAPP_URL=https://n8n.pernyaev.ru/ucp/
```
- атомарно переименовывает `.tmp -> .json`
- не обрабатывает задачу сам

## Что workflow intentionally не делает

- не вызывает LLM
- не вызывает локальный Codex
- не выполняет host-команды
- не пишет в `daily`
- не редактирует состояние задач вручную

За это отвечает локальный `Scripts/automation/codex_queue_worker.py`, который следит за `automation/inbox`, делает редкий reconcile и сам запускает `Codex.app` на хосте.
