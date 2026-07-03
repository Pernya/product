---
title: "00 Учебный cockpit"
kind: "index"
domain: "vault"
status: "active"
tags:
  - technical-product-management
  - dashboard
  - study-system
  - cockpit
---

# 00 Учебный cockpit

> [!summary]
> Это первый экран для учёбы. Его задача простая: показать, что делать дальше, где повторять, что разобрать из новых материалов и где проверить синхронизацию лекций.

## Быстрый цикл

```plantuml
@startuml
left to right direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 16
skinparam linetype ortho
skinparam rectangle {
  BackgroundColor #F8FAFC
  BorderColor #0F172A
  FontColor #0F172A
}

rectangle "1. Intake:\nновые лекции,\nматериалы, raw notes" as Intake
rectangle "2. Filing:\nположить в домен\nи связать с картой" as Filing
rectangle "3. Study:\nпрочитать\nи понять" as Study
rectangle "4. Practice:\nзадача, кейс,\nвопросы" as Practice
rectangle "5. Review:\nкарточки и\nnote review" as Review
rectangle "6. Mastery:\nread + practice +\nSR interval >= 21" as Mastery

Intake --> Filing
Filing --> Study
Study --> Practice
Practice --> Review
Review --> Mastery
Review --> Study : если ответ расплылся
@enduml
```

## Что открыть сейчас

- [[Технический продакт-менеджмент/_bases/Учебный pipeline.base|Учебный pipeline.base]] - очереди по чтению, практике, карточкам и intake.
- [[Технический продакт-менеджмент/_bases/Повторение и mastery.base|Повторение и mastery.base]] - текущий mastery по notes и колодам.
- [[Технический продакт-менеджмент/00 Учебный Roadmap (Kanban)|Учебный Roadmap]] - крупный план обучения.
- [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/00 Навигация/00 Product analytics cockpit - решения, метрики, эксперименты, HSE-UCP|Product analytics cockpit]] - главный рабочий экран вкладки product analytics/HSE/UCP.
- [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/00 Навигация/00 UCP cockpit - дисциплины, экзамены, повторение|UCP cockpit]] - общий рабочий экран по дисциплинам сайта: экзамены, повторение, практические выходы.
- [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/00 Навигация/01 UCP weekly board - задания, экзамены и повторение|UCP weekly board]] - недельная доска UCP + HSE assignments + review repair.
- [[Технический продакт-менеджмент/_bases/UCP дисциплины и экзамены.base|UCP дисциплины и экзамены.base]] - Base-view по cockpit, course-map, exam/review notes.
- [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/САП/00 Навигация/00 САП cockpit - экзамен, практика, повторение|САП cockpit]] - architecture driver, current/target, GAP, roadmap, governance.
- [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Разработка ПО/00 Навигация/00 Разработка ПО cockpit - экзамен, практика, повторение|Разработка ПО cockpit]] - SDLC, роли, архитектура, delivery, тестирование, эксплуатация.
- [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Low Code/00 Навигация/00 Low Code cockpit - экзамен, практика, повторение|Low Code cockpit]] - workflow automation, n8n, AI/RAG, production readiness.
- [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/МУЦП/00 Навигация/00 МУЦП cockpit - экзамен, практика, повторение|МУЦП cockpit]] - product discovery, HADI, метрики, эксперименты, решения.
- [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/ЦБМ/00 Навигация/00 ЦБМ cockpit - экзамен, практика, повторение|ЦБМ cockpit]] - платформы, marketplace, subscription, AI-модели, failure modes.
- [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Лидерство в корпоративной среде/00 Навигация/00 Leadership cockpit - экзамен, практика, повторение|Leadership cockpit]] - новый видимый экран по лидерству: 10 тем, кейсы, карточки, экзамен.
- [[Технический продакт-менеджмент/90 Сервисные материалы/98 Синхронизация лекций и источников|Синхронизация лекций и источников]] - где искать материалы и что нужно для входа.
- [[Технический продакт-менеджмент/90 Сервисные материалы/97 Аудит UX vault и учебного pipeline|Аудит UX vault и учебного pipeline]] - что улучшено и что осталось.

## Жесткий фокус недели

> [!important]
> Если нужно увидеть реальную пересборку vault, открывать не папки, а cockpit-экраны: [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/00 Навигация/00 UCP cockpit - дисциплины, экзамены, повторение|UCP cockpit]], [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/САП/00 Навигация/00 САП cockpit - экзамен, практика, повторение|САП cockpit]], [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Разработка ПО/00 Навигация/00 Разработка ПО cockpit - экзамен, практика, повторение|Разработка ПО cockpit]], [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Low Code/00 Навигация/00 Low Code cockpit - экзамен, практика, повторение|Low Code cockpit]], [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/МУЦП/00 Навигация/00 МУЦП cockpit - экзамен, практика, повторение|МУЦП cockpit]], [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/ЦБМ/00 Навигация/00 ЦБМ cockpit - экзамен, практика, повторение|ЦБМ cockpit]], [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Лидерство в корпоративной среде/00 Навигация/00 Leadership cockpit - экзамен, практика, повторение|Leadership cockpit]].

| Фокус | Зачем | Готовый выход |
|---|---|---|
| UCP cockpit | единый экран дисциплин сайта | выбор курса, экзаменационный протокол, 7-дневный маршрут |
| UCP weekly board | UCP + HSE задания в одном месте | Mandatory 3, assignment step, review repair |
| UCP Base-view | таблица по всем UCP notes | cockpit/course-map/review без поиска по папкам |
| САП | architecture answer без пересказа TOGAF | driver -> current -> target -> gap -> roadmap -> governance |
| Разработка ПО | engineering answer без набора терминов | SDLC -> roles -> architecture -> delivery -> testing -> operations |
| Low Code | automation answer с production readiness | process -> trigger -> data -> workflow -> exception -> ownership |
| МУЦП | product operating model без дублей | problem -> evidence -> hypothesis -> metric -> experiment -> decision |
| ЦБМ | стратегический слой product analytics | value creation -> delivery -> capture -> moat -> failure |
| Лидерство UCP | новый полноценный раздел сайта встроен в vault | 10 тем + справочник + глоссарий + шпаргалка + кейсы |
| Карточки | чтобы не было пассивного чтения | 82 термина + 60 экзаменационных вопросов |
| Практика | чтобы курс стал применимым | шаблоны кейса, ИПР, 30/60/90, executive memo |

Отчет, где увидеть изменения: [[Технический продакт-менеджмент/90 Сервисные материалы/22 Пересборка vault - видимые изменения 2026-06-29|22 Пересборка vault - видимые изменения 2026-06-29]].

## Очередь чтения

```dataview
TABLE domain AS "Домен", module AS "Модуль", completion_state_auto AS "Статус", review_interval_days AS "SR"
FROM "Технический продакт-менеджмент"
WHERE contains(file.tags, "review")
  AND !contains(file.tags, "flashcards")
  AND completion_state_auto
  AND completion_state_auto != "mastered"
SORT choice(completion_state_auto = "not-started", 0, choice(completion_state_auto = "read", 1, choice(completion_state_auto = "practiced", 2, 3))) ASC, file.mtime DESC
LIMIT 12
```

## Практика без закрепления

```dataview
TABLE domain AS "Домен", module AS "Модуль", study_read AS "Прочитал", study_practiced AS "Практика"
FROM "Технический продакт-менеджмент"
WHERE contains(file.tags, "review")
  AND !contains(file.tags, "flashcards")
  AND study_read = true
  AND study_practiced = false
SORT file.mtime DESC
LIMIT 12
```

## Карточки

```dataview
TABLE domain AS "Домен", review_group AS "Группа", cards_total AS "Карточек"
FROM "Технический продакт-менеджмент"
WHERE contains(file.tags, "flashcards")
SORT file.mtime DESC
LIMIT 12
```

## Новые материалы на разбор

```dataview
TABLE course AS "Курс", source_platform AS "Платформа", transcript_status AS "Текст", date_created AS "Добавлено"
FROM "Технический продакт-менеджмент"
WHERE kind = "capture"
SORT file.mtime DESC
LIMIT 12
```

## Как пользоваться

- Если есть новая лекция или raw note - сначала понять, есть ли уже каноническая note.
- Если канонической note нет - создать или расширить её в доменной папке.
- После чтения поставить `study_read: true`.
- После задачи, кейса или пересказа поставить `study_practiced: true`.
- После этого повторять через Spaced Repetition до `completion_state_auto: mastered`.
