---
title: "<% tp.file.title %>"
date_created: <% tp.date.now("YYYY-MM-DD") %>
date_modified: <% tp.date.now("YYYY-MM-DD") %>
kind: "theory"
domain: "<% await tp.system.suggester(["product-analytics", "enterprise-architecture", "ml-data-science"], ["product-analytics", "enterprise-architecture", "ml-data-science"], false, "Выберите домен:") %>"
module: "<% tp.file.cursor(1) %>"
learning_stage: "<% await tp.system.suggester(["foundation", "core", "advanced", "practice"], ["foundation", "core", "advanced", "practice"], false, "Уровень материала:") %>"
pm_value: "<% await tp.system.suggester(["high", "medium", "low"], ["high", "medium", "low"], false, "Ценность для PM:") %>"
status: "backlog"
source: "<% tp.file.cursor(2) %>"
study_read: false
study_practiced: false
review_interval_days: 0
completion_state_auto: "not-started"
tags:
  - technical-product-management
  - theory
  - review
---
# <% tp.file.title %>

> [!summary]
> <% tp.file.cursor(3) %>

## Ключевые концепции

- 

## Детали и механика

### 

## Примеры применения

> [!example]
> 

## Связь с работой PM

> [!tip] Применение в работе
> 

## Вопросы для проверки
- <% tp.file.cursor(4) %>
- Как ты объяснишь это инженеру, аналитику и стейкхолдеру разными словами?
- Какой failure mode или anti-pattern связан с этой темой?

## Практический след
- Где ты это применил?
- Какой кейс или упражнение это закрепляет?

## Связанные заметки
- 
