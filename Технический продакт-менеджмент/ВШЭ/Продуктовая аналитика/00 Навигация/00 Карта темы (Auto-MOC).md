---
title: "00 Карта темы — Продуктовая аналитика (Auto-MOC)"
kind: "generated-index"
status: "support"
canonical_target:
  - "00 Карта темы"
  - "02 Канонический маршрут - продуктовая аналитика, бизнес-анализ и МУЦП"
  - "03 Router - слои, дубли и правила пересборки"
tags: [moc, auto, product-analytics]
---
# 🗺 Карта темы: Продуктовая аналитика и бизнес-анализ

> [!info] Этот документ обновляется автоматически
> Любая новая заметка с тегом `product-analytics` в вашем хранилище мгновенно появляется здесь. Вам не нужно редактировать этот файл руками.

> [!warning]
> Это не главный вход в раздел. Канонический вход: [[00 Карта темы]]. Маршрут без дублей: [[02 Канонический маршрут - продуктовая аналитика, бизнес-анализ и МУЦП]]. Правила слоев: [[03 Router - слои, дубли и правила пересборки]].

---

## PlantUML схема модулей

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

rectangle "Основы\nпродукта" as B
rectangle "Метрики /\nаналитика" as M
rectangle "Эксперименты /\nпричинность" as E
rectangle "Приоритизация /\nroadmap" as P
rectangle "Процессы /\ndelivery" as D
rectangle "Инсайты /\nэксперименты" as I

B --> M --> E --> P --> D
E --> I
@enduml
```

---

## 📊 По статусу (Что изучить дальше)

```dataview
TABLE status AS "Статус", learning_stage AS "Уровень", pm_value AS "Ценность PM"
FROM "Технический продакт-менеджмент"
WHERE contains(tags, "product-analytics") AND file.name != this.file.name
SORT choice(status = "backlog", 0, choice(status = "in-progress", 1, 2)) ASC, pm_value DESC
```

---

## 🔴 Высокая ценность для PM

```dataview
TABLE module AS "Модуль", learning_stage AS "Уровень", status AS "Статус"
FROM "Технический продакт-менеджмент"
WHERE contains(tags, "product-analytics") AND pm_value = "high"
SORT learning_stage ASC
```

---

## 📚 По модулям

### Основы продукта
```dataview
LIST
FROM "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/01 Основы продукта"
SORT file.name ASC
```

### Метрики и аналитика
```dataview
LIST
FROM "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/02 Метрики и аналитика"
SORT file.name ASC
```

### Эксперименты (A/B тесты)
```dataview
LIST
FROM "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/03 Эксперименты и причинность"
SORT file.name ASC
```

### Приоритизация и Roadmap
```dataview
LIST
FROM "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/04 Приоритизация и roadmap"
SORT file.name ASC
```

### Процессы и Delivery
```dataview
LIST
FROM "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/05 Процессы и delivery"
SORT file.name ASC
```

---

## 💡 Инсайты и эксперименты

```dataview
TABLE hypothesis_status AS "Статус гипотезы", date_created AS "Дата"
FROM "Технический продакт-менеджмент"
WHERE kind = "insight" AND contains(tags, "product-analytics")
SORT date_created DESC
```
