---
title: "Inbox — README"
tags: [inbox, readme]
---
# 📥 Inbox — Точка входа для внешних материалов

> [!important] Принцип
> Inbox — временное хранилище. Материалы сюда попадают автоматически из Readwise/Omnivore и вручную. Ваша задача — обработать каждый файл и перевести в нужный домен.

## 🤖 Telegram Capture + Codex

Внешний capture из Telegram теперь тоже живёт в `Inbox`, но отдельным контуром:

```
Telegram -> n8n -> GitHub API -> Inbox/Telegram
                       ↓
                local Codex worker
                       ↓
              enrichment / filing / review
```

- Telegram-сообщения попадают в `Технический продакт-менеджмент/Inbox/Telegram`
- Голосовые вложения попадают в `Технический продакт-менеджмент/Inbox/_attachments/telegram`
- Пока note не обработан окончательно, он остаётся с `processed: false`
- После enrichment note уже виден как структурированный, но всё ещё остаётся в Inbox до filing
- Описание всей архитектуры: [[Технический продакт-менеджмент/90 Сервисные материалы/05 Архитектура Capture для Obsidian|Архитектура Capture для Obsidian]]

## 🔗 Авто-импорт: Readwise → Obsidian (рекомендуется)

1. Зарегистрируйтесь на [readwise.io](https://readwise.io)
2. Установите браузерное расширение **Readwise Highlighter**
3. В Obsidian: `Community Plugins` → установить **Readwise Official**
4. В настройках плагина:
   - **Sync folder:** `Технический продакт-менеджмент/Inbox`
   - **Sync frequency:** Every 12 hours
5. Нажмите **Initiate Sync** — все прошлые хайлайты подтянутся сразу

## 🆓 Авто-импорт: Omnivore → Obsidian (бесплатный)

1. Установите [Omnivore](https://omnivore.app) + браузерное расширение
2. В Obsidian: `Community Plugins` → установить **Omnivore**
3. Настройки: API Key с [omnivore.app/settings/api], Folder → `Технический продакт-менеджмент/Inbox`

## ✅ Процесс обработки Inbox

```
Файл попал в Inbox
  → Откройте и прочитайте
  → Создайте теоретическую заметку через QuickAdd (Cmd+Shift+N)
  → Поставьте processed: true в обработанном файле
  → Мастер-дашборд уберет его из списка автоматически
```

## 📊 Необработанные материалы

```dataview
TABLE source_url AS "Источник", date_created AS "Добавлено"
FROM "Технический продакт-менеджмент/Inbox"
WHERE processed = false AND file.name != "README"
SORT date_created ASC
```
