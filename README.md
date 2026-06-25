---
title: "README"
kind: "index"
domain: "vault"
status: "evergreen"
tags:
  - technical-product-management
  - readme
---

# README

Этот vault собирает знания для technical product manager в трех крупных доменах:
- enterprise architecture;
- machine learning / data science;
- product analytics / business analysis.

Стартовая точка: [[Home]]. Архитектурный контракт: [[Технический продакт-менеджмент/90 Сервисные материалы/18 Архитектура vault - жесткие границы|Архитектура vault - жесткие границы]].

## Структура
- `Технический продакт-менеджмент/Архитектура предприятия`
- `Технический продакт-менеджмент/Машинное обучение и Data Science`
- `Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ`
- `Технический продакт-менеджмент/90 Сервисные материалы`
- `Технический продакт-менеджмент/_templates`
- `daily`

## Навигация
- [[MOC]] - междоменная карта.
- [[Технический продакт-менеджмент/90 Сервисные материалы/02 Междоменная навигация|Междоменная навигация]] - предметные мосты между доменами.

## Инфраструктура
- В vault уже используются `properties`, `daily notes`, `templates`, `bases`.
- Community plugins подключаются через `.obsidian/plugins`.
- Для EA-работы можно подключить `Archi MCP Server` как внешний MCP endpoint через [`.mcp.json`](./.mcp.json).

## Жесткая граница knowledge/ops
- `Home`, доменные `00 Карта темы` и canonical notes - учебная поверхность.
- `Scripts`, `automation`, `output`, `_source`, `_assets`, `Capture Drafts`, `logs`, `manifests` - инфраструктура и raw/source слой.
- Инфраструктурный слой исключен из активной навигации Obsidian через `.obsidian/app.json`.
