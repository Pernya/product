---
title: "17 Telegram control plane - setup"
kind: "service"
domain: "cross-domain"
status: "active"
tags:
  - telegram
  - setup
  - service
---

# 17 Telegram control plane - setup

> [!summary]
> Здесь лежит короткий setup path, чтобы вывести Telegram control plane из `degraded` в полноценный режим с fixed topics и read-only user session.

## 1. Сделать нормальный write-surface для fixed topics
- Используйте отдельную Telegram-группу типа `supergroup`.
- Включите в ней `Topics / Темы`.
- Добавьте туда `@pernyaevPMBot` админом.
- Дайте боту право `Manage Topics`.
- После этого сохраните id чата в `.env` как `AUTOPILOT_TELEGRAM_FORUM_CHAT_ID`.
- Если id уже указывает на группу, но статус `supergroup-topics-disabled`, проблема не в коде: в этой группе не включён forum/topic mode.

Команда для проверки:
```bash
python3 Scripts/automation/telegram_control_plane.py status
```

## 2. Поднять read-only Telegram user session
- Получите `api_id` и `api_hash` на [my.telegram.org](https://my.telegram.org).
- Запишите их в `Scripts/automation/.env` как `TG_API_ID` и `TG_API_HASH`.
- Затем выполните:
```bash
python3 Scripts/automation/telegram_control_plane.py auth-user-session --phone '+7...'
```

## 3. Найти chat_id и thread_id без ручного поиска
После авторизации user-session:
```bash
python3 Scripts/automation/telegram_control_plane.py list-dialogs --groups-only
python3 Scripts/automation/telegram_control_plane.py list-topics --chat-id <forum-chat-id>
```
- `list-dialogs` покажет доступные группы и supergroups.
- `list-topics` покажет `thread_id` и названия forum topics.

## 4. Вписать whitelist в registry note
- Откройте [[Технический продакт-менеджмент/90 Сервисные материалы/15 Telegram control plane - registry|registry]].
- Заполните `telegram_read_scopes`.
- Для чтения всего чата используйте `chat_mode: whole_chat`.
- Для отдельных forum topics используйте `chat_mode: forum_topics` и `allowed_thread_ids`.

## 5. Проверить, что контур вышел из degraded
```bash
python3 Scripts/automation/telegram_control_plane.py run
python3 Scripts/automation/telegram_control_plane.py status
```

## Текущий статус
- write_surface: `supergroup` `-1003844098030` -> `supergroup-topics-disabled`
- reader: `degraded` -> `missing-mtproto-api-credentials`

