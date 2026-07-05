---
title: "24 UCP Telegram WebApp - read-only"
kind: "service-note"
domain: "automation"
status: "active"
created: 2026-07-05
tags:
  - automation
  - telegram
  - ucp
  - webapp
---

# 24 UCP Telegram WebApp - read-only

> [!summary]
> Создан статический read-only webapp для открытия базы знаний UCP из Telegram. Он генерируется из Obsidian и локальных UCP markdown snapshots, не пишет обратно в vault и хранит прогресс карточек только в браузере.

## Что уже работает

- Локальный app: `Scripts/webapp/ucp-miniapp`.
- Генератор: `Scripts/automation/ucp_webapp_export.py`.
- Данные: `6` дисциплин, `97` разделов, `973` карточки, `12` markdown-экспортов.
- Режимы: чтение, поиск, карточки с пропуском ключевого слова, экспорт `.md`.
- Локальная проверка: `http://127.0.0.1:4173`.
- Caddy route подготовлен: `/ucp/` отдаёт app при попадании запроса в `n8n_caddy`.

## Как обновить

```bash
cd /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан
python3 Scripts/automation/ucp_webapp_export.py --output Scripts/webapp/ucp-miniapp
```

## Как проверить локально

```bash
cd /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан
python3 -m http.server 4173 --directory Scripts/webapp/ucp-miniapp
```

Открыть: `http://127.0.0.1:4173`.

## Публичный Telegram URL

Telegram требует публичный `https://` URL.

Текущий статус:

- `https://n8n.pernyaev.ru/` работает.
- `https://n8n.pernyaev.ru/ucp/` снаружи пока отдаёт `404`, потому что Cloudflare Tunnel маршрутизирует домен напрямую в `n8n`, а не в `n8n_caddy`.
- Локально внутри Caddy `/ucp/` работает.
- Vercel CLI установлен через bundled Node, но остановился на обязательном login: `https://vercel.com/oauth/device`.

## Вариант A - через Cloudflare Tunnel

В Cloudflare Tunnel ingress нужно добавить правило выше дефолтного:

```text
hostname: n8n.pernyaev.ru
path: /ucp/*
service: http://n8n_caddy:80
```

Дефолтный route для n8n оставить как есть.

После этого добавить в `Scripts/automation/.env`:

```env
UCP_WEBAPP_URL=https://n8n.pernyaev.ru/ucp/
UCP_WEBAPP_USE_WEB_APP_BUTTON=0
```

## Вариант B - через Vercel

После входа в Vercel:

```bash
cd /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/webapp/ucp-miniapp
export PATH="/Users/sanalpernyaev/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin:/Users/sanalpernyaev/.cache/codex-runtimes/codex-primary-runtime/dependencies/bin:$PATH"
pnpm dlx vercel@latest deploy --yes
```

Полученный preview URL добавить в `Scripts/automation/.env` как `UCP_WEBAPP_URL`.

## Telegram menu

`personal_autopilot.py` уже умеет добавлять кнопку `Открыть базу знаний` в меню повторения, если задан `UCP_WEBAPP_URL`.

По умолчанию используется обычная URL-кнопка, потому что настоящая Telegram `web_app`-кнопка нестабильна в forum topic-чатах и чаще нужна для приватного чата с ботом.
