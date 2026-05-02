---
title: "94 Система повторения и mastery"
kind: "service"
domain: "vault"
status: "evergreen"
tags:
  - technical-product-management
  - review
  - dashboard
  - study-system
---

# 🔁 Система повторения и mastery

> [!info] Что это за страница
> Это центральный вход в повторение: здесь лежит логика статусов, ссылки на колоды и обзор того, что уже дошло до настоящего mastery, а что пока только прочитано.

## 🚀 Быстрый вход

- [[Home|Home]] — главная страница vault.
- [[Технический продакт-менеджмент/_bases/Повторение и mastery.base|Повторение и mastery.base]] — живая база по всем review-заметкам и колодам.
- [[Технический продакт-менеджмент/Архитектура предприятия/90 Сервисные материалы/99 Вопросы для повторения|EA: вопросы для повторения]]
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/90 Сервисные материалы/99 Вопросы для повторения|ML: вопросы для повторения]]
- [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/90 Сервисные материалы/99 Вопросы для повторения|Analytics: вопросы для повторения]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/90 Сервисные материалы/99 Вопросы для повторения|Engineering: вопросы для повторения]]

---

## 🧭 Как теперь устроено повторение

```plantuml
@startuml
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 18
skinparam ArrowColor #2563EB
skinparam defaultTextAlignment center
skinparam state {
  BackgroundColor #F8FAFC
  BorderColor #0F172A
  FontColor #0F172A
}

[*] --> "Новая тема"
"Новая тема" --> "Прочитал" : study_read = true
"Прочитал" --> "Попрактиковался" : study_practiced = true
"Попрактиковался" --> "В review" : заметка идёт в SR
"В review" --> "Mastered" : interval >= 21 days
@enduml
```

> [!summary]
> `mastered` теперь значит не “я вроде понял”, а конкретную комбинацию: заметка прочитана, по ней была практика, и Spaced Repetition уже растянул повторение хотя бы до длинного интервала.

## 🏷 Статусы и теги

- `#review` — концепт или учебная заметка попадает в note review.
- `#flashcards` — заметка является карточной колодой и даёт быстрые Q/A по терминам.
- `completion_state_auto = not-started` — тема ещё не закрыта даже на уровне чтения.
- `completion_state_auto = read` — тема прочитана, но не закреплена практикой.
- `completion_state_auto = practiced` — чтение и практика есть, но повторение ещё короткое.
- `completion_state_auto = in-review` — тема уже пережила несколько SR-циклов.
- `completion_state_auto = mastered` — чтение, практика и длинный интервал повторения уже выполнены.

## 📁 Вложенность файлов

> [!tip] Логика хранения
> Основные учебные notes остаются в доменных папках по темам. Отдельно создаются только review-assets:

- `90 Сервисные материалы/95 Flashcards/` — термины, определения и короткие карточки.
- `90 Сервисные материалы/99 Вопросы для повторения.md` — concept review по домену.
- `94 Система повторения и mastery.md` — объяснение правил и быстрый вход.
- `Повторение и mastery.base` — табличный и карточный обзор по всем заметкам.

## 📚 Терминологические колоды

```dataview
TABLE domain AS "Домен", review_group AS "Группа", cards_total AS "Карточек"
FROM "Технический продакт-менеджмент"
WHERE contains(file.tags, "#flashcards")
SORT domain ASC, review_group ASC
```

## 🧠 Концепты, которые ещё не дошли до mastery

```dataview
TABLE domain AS "Домен", module AS "Модуль", study_read AS "Прочитал", study_practiced AS "Практика", review_interval_days AS "Интервал", completion_state_auto AS "Статус"
FROM "Технический продакт-менеджмент"
WHERE contains(file.tags, "#review")
  AND !contains(file.tags, "#flashcards")
  AND completion_state_auto
  AND completion_state_auto != "mastered"
SORT domain ASC, module ASC, file.name ASC
```

## ✅ Что считается реально пройденным

> [!success]
> Тема считается пройденной только если выполнены три условия:
> 1. `study_read = true`
> 2. `study_practiced = true`
> 3. `review_interval_days >= 21`

Это жёстче, чем обычный чекбокс, но именно так заметка перестаёт быть “я это видел” и становится рабочим знанием.
