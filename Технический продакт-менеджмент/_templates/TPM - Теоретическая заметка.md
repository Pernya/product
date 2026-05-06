---
title: "<% tp.file.title %>"
date_created: <% tp.date.now("YYYY-MM-DD") %>
date_modified: <% tp.date.now("YYYY-MM-DD") %>
kind: "theory"
domain: "<% await tp.system.suggester([\"product-analytics\", \"enterprise-architecture\", \"ml-data-science\", \"software-engineering\", \"cross-domain\"], [\"product-analytics\", \"enterprise-architecture\", \"ml-data-science\", \"software-engineering\", \"cross-domain\"], false, \"Выберите домен:\") %>"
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

## Схема понимания

> [!tip]
> Оставляй этот блок, если note описывает `lifecycle`, `pipeline`, `decision flow`, `dependency map`, `architecture layers`, `causal chain` или `governance loop`. Если тема чисто терминологическая, секцию можно удалить.
> Для более сложных вариантов используй [[Технический продакт-менеджмент/_templates/TPM - PlantUML схема|TPM - PlantUML схема]].

```plantuml
@startuml
left to right direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 18
skinparam linetype ortho
skinparam rectangle {
  BackgroundColor #F8FAFC
  BorderColor #0F172A
  FontColor #0F172A
}

rectangle "Вход /\nконтекст" as A
rectangle "Ключевой шаг /\nмеханизм" as B
rectangle "Результат /\nрешение" as C

A --> B
B --> C
@enduml
```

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
