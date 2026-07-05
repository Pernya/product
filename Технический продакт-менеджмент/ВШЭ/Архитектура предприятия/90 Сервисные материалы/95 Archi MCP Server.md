---
title: Archi MCP Server
kind: tooling
domain: enterprise-architecture
status: evergreen
tags:
  - enterprise-architecture
  - archi
  - mcp
  - tooling
  - review
  - review/enterprise-architecture
  - review/concepts
study_read: true
study_practiced: true
review_group: ""
review_interval_days: 0
completion_state_auto: not-started
---

# Archi MCP Server

`archi-mcp-server` - это Eclipse plugin для Archi, который поднимает MCP endpoint поверх открытой ArchiMate-модели.

## Что он даёт

- MCP-клиент может читать модель, обходить связи и создавать/менять элементы.
- Это удобно для архитектурных ревью, анализа зависимостей и генерации view.
- Endpoint по умолчанию: `http://127.0.0.1:18090/mcp`.

## Как подключить

1. Установить плагин в Archi из `.archiplugin` релиза или через `dropins/`.
2. Открыть модель в Archi.
3. Запустить сервер через `MCP Server > Start MCP Server`.
4. Подключить MCP-клиент через проектный [`/.mcp.json`](../../../.mcp.json).

## Локальная установка

- Версия, установленная в этом окружении: `v1.6.0`
- Файл: `/Applications/Archi.app/Contents/Eclipse/dropins/net.vheerden.archi.mcp_1.6.0.archiplugin`
- После копирования файла в `dropins/` нужно перезапустить Archi

## Конфигурация клиента

```json
{
  "mcpServers": {
    "archi": {
      "type": "http",
      "url": "http://127.0.0.1:18090/mcp"
    }
  }
}
```

## Ограничение

Этот vault сам по себе не запускает Archi и не ставит plugin binary. Для полной интеграции нужен установленный Archi Desktop и локально запущенный MCP server.
