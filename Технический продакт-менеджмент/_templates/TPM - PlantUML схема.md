# TPM - PlantUML схема

> [!summary]
> Заготовки для учебных схем в Obsidian. Используй их, когда note описывает поток, lifecycle, причинную цепочку, уровни архитектуры, governance loop или dependency map.

## Базовый стиль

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
@enduml
```

## Поток или pipeline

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

rectangle "Шаг 1" as A
rectangle "Шаг 2" as B
rectangle "Шаг 3" as C
rectangle "Результат" as D

A --> B
B --> C
C --> D
@enduml
```

## Lifecycle или loop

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

rectangle "Start" as A
rectangle "Operate" as B
rectangle "Review" as C
rectangle "Update" as D

A --> B
B --> C
C --> D
D --> A
@enduml
```

## Причинная цепочка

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

rectangle "Причина /\nintervention" as Cause
rectangle "Механизм /\nmediator" as Mechanism
rectangle "Эффект /\noutcome" as Effect
rectangle "Смешивающий\nфактор" as Confounder

Cause --> Mechanism
Mechanism --> Effect
Confounder --> Cause
Confounder --> Effect
@enduml
```

## Слои архитектуры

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

rectangle "Core" as Core
rectangle "Application" as App
rectangle "Adapters" as Adapters
rectangle "Infrastructure" as Infra

Infra --> Adapters
Adapters --> App
App --> Core
@enduml
```

## Dependency map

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

rectangle "Основа" as A
rectangle "Связанный\nмодуль" as B
rectangle "Практика" as C
rectangle "Повторение" as D

A --> B
B --> C
C --> D
@enduml
```

## Когда схема обязательна

- `lifecycle`, `loop`, `pipeline`, `workflow`
- `decision flow`, `governance`, `rollout`
- `architecture layers`, `domains`, `boundaries`
- `metric tree`, `causal chain`, `dependency map`

## Когда лучше оставить только текст

- если note объясняет один термин;
- если схема дублирует короткий список без новой структуры;
- если визуализация усложняет чтение больше, чем помогает.
