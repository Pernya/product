---
title: "00 САП cockpit - экзамен, практика, повторение"
kind: "cockpit"
domain: "enterprise-architecture"
course: "Совершенствование архитектуры предприятия"
status: "active"
source_url: "https://baza-znaniy-ucp.vercel.app/sap/web"
created: 2026-06-29
tags:
  - ucp/sap
  - enterprise-architecture
  - cockpit
  - exam
  - review
---

# 00 САП cockpit - экзамен, практика, повторение

> [!summary]
> Рабочая панель по САП. Цель - не пересказать TOGAF и ArchiMate, а уметь разобрать архитектурный кейс через `business driver -> current state -> target state -> gap -> transition roadmap -> governance`.

## Открыть в первую очередь

| Экран | Когда открывать |
|---|---|
| [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/00 Навигация/01 Карта курса и экзаменационный маршрут|САП - карта курса и экзаменационный маршрут]] | если нужен маршрут сайта UCP |
| [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/00 Навигация/03 ВШЭ - Совершенствование архитектуры предприятия: карта курса и связи|03 ВШЭ - САП: карта курса и связи]] | если нужен HSE/course-layer |
| [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/00 Навигация/00 Карта темы|00 Карта темы EA]] | если нужен canonical domain |
| [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/90 Сервисные материалы/95 Flashcards/95 Экзамен - САП UCP test bank|95 Экзамен - САП UCP test bank]] | если нужны UCP-тесты и ловушки |
| [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/05 Практика/12 Практика ДЗ и экзамена - ArchiMate модели, отчёт и защита|12 Практика ДЗ и экзамена]] | если нужно готовить защиту модели |

## Каркас ответа

> [!important]
> Сильный ответ по САП всегда связывает архитектуру с изменением бизнеса. Нельзя отвечать только нотацией, слоями или фазами TOGAF.

| Слой ответа | Что назвать | Типичная ошибка |
|---|---|---|
| Business driver | stakeholder, driver, goal, constraint | сразу рисовать систему без бизнес-причины |
| Current state | baseline architecture, pain, dependency, data/application landscape | описывать только приложения без процессов и данных |
| Target state | capability, target architecture, quality attribute | обещать "улучшить архитектуру" без конкретного target |
| Gap | что отсутствует или конфликтует | путать gap с task list |
| Transition | plateau, migration roadmap, dependency | делать big-bang без переходных состояний |
| Governance | standard, exception, architecture board, compliance | не объяснять, кто удерживает решение после проекта |

## Темы и проверочные выходы

| Тема | Что повторить | Мини-выход |
|---|---|---|
| Базовые понятия | [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/01 Основы/02 Архитектура предприятия - базовые понятия|02 Архитектура предприятия - базовые понятия]] | дать рабочее определение EA и роли архитектора |
| Роли и operating model | [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/01 Основы/03 Роли архитектора и operating model|03 Роли архитектора и operating model]] | отличить enterprise, solution, data, application architect |
| Governance | [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/01 Основы/03.1 Architecture governance - комитет, стандарты, техдолг и exceptions|03.1 Architecture governance]] | объяснить exception process |
| TOGAF ADM | [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/02 TOGAF ADM/05 TOGAF и ADM - обзор|05 TOGAF и ADM - обзор]] | пройти ADM по фазам и не забыть Requirements Management |
| Repository | [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/03 Репозиторий и изменения/06 Architecture Repository и Enterprise Continuum|06 Architecture Repository и Enterprise Continuum]] | объяснить, где живут архитектурные артефакты |
| GAP и roadmap | [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/03 Репозиторий и изменения/07.1 Gap analysis, plateau и migration roadmap в ArchiMate|07.1 Gap analysis, plateau и migration roadmap]] | построить baseline/target/gap/transition |
| Представления | [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/04 Представления и домены/08 Модели представления архитектуры|08 Модели представления архитектуры]] | выбрать view под stakeholder |
| Motivation layer | [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/04 Представления и домены/08.2 Motivation layer - stakeholders, drivers, goals, requirements и KPI|08.2 Motivation layer]] | связать drivers, goals, requirements, KPI |
| Capability map | [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/04 Представления и домены/08.3 Business capabilities, value streams и capability map|08.3 Business capabilities, value streams и capability map]] | отличить capability от process и org unit |
| ArchiMate | [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/04 Представления и домены/08.4 ArchiMate relationship playbook - элементы, связи и ошибки|08.4 ArchiMate relationship playbook]] | не путать serving, realization, assignment, access |
| Приложения | [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/04 Представления и домены/09 Домен приложений|09 Домен приложений]] | показать application landscape и integration risk |
| Данные | [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/04 Представления и домены/10 Домен данных - обзор|10 Домен данных - обзор]] | связать data ownership, quality, governance |

## Практика и защита

| Практика | Что тренирует | Признак готовности |
|---|---|---|
| [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/05 Практика/11 Практика техпродакта - как работать с архитектурой|11 Практика техпродакта]] | перевод бизнес-проблемы в архитектурный анализ | можешь объяснить, зачем архитектура продукту |
| [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/05 Практика/12 Практика ДЗ и экзамена - ArchiMate модели, отчёт и защита|12 Практика ДЗ и экзамена]] | модель, отчет, защита | есть view, stakeholder, rationale |
| [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/05 Практика/13 Разбор тестов - ADM, Repository, ArchiMate и Data|13 Разбор тестов]] | экзаменационные ловушки | можешь объяснить, почему неправильный вариант неправильный |
| [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/05 Практика/14 Практикум ОО Доставка - от целей до инфраструктуры|14 Практикум ОО Доставка]] | end-to-end architecture case | есть capability, app, data, infra, transition |
| [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/05 Практика/15 Защита ДЗ - типовые вопросы и критерии качества|15 Защита ДЗ]] | устная защита | ответ держит связь с целью, риском и governance |

## Мини-кейсы для самопроверки

### Кейс 1. Компания хочет заменить legacy CRM

Ответ должен содержать:

- business driver и stakeholder;
- current application/data landscape;
- target capability;
- integration/data migration gap;
- transition roadmap;
- architecture governance.

### Кейс 2. В компании нет единого владельца клиентских данных

Ответ должен содержать:

- data domain и ownership;
- data quality problem;
- target governance model;
- application/data integration;
- метрики качества и ответственность.

### Кейс 3. Архитектурный комитет блокирует релизы

Ответ должен содержать:

- разницу между governance и bureaucracy;
- standard/exception process;
- risk-based review;
- связь с delivery flow;
- как уменьшить lead time без потери контроля.

### Кейс 4. Нужно объяснить ArchiMate view бизнес-заказчику

Ответ должен содержать:

- stakeholder и concern;
- какие элементы оставить, какие убрать;
- почему view не обязан показывать всю модель;
- какие связи критичны;
- какой decision поддерживает view.

## Быстрые карточки-проверки

- Чем enterprise architecture отличается от solution architecture?
- Почему ADM не является waterfall-планом?
- Что такое Architecture Repository?
- Чем baseline architecture отличается от target architecture?
- Что такое plateau и зачем нужен transition roadmap?
- Чем capability отличается от process?
- Когда нужен Motivation layer?
- Чем serving отличается от realization в ArchiMate?
- Почему data governance нельзя свести к DWH?
- Как architecture governance помогает delivery, а не тормозит его?

## Finish checklist

- [ ] Я могу объяснить САП через `driver -> current -> target -> gap -> roadmap -> governance`.
- [ ] Я решил минимум один мини-кейс из этой заметки.
- [ ] Я ответил на 10 карточек из [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/90 Сервисные материалы/95 Flashcards/95 Экзамен - САП UCP test bank|95 Экзамен - САП UCP test bank]].
- [ ] Я могу защитить один ArchiMate view: stakeholder, concern, elements, relationships, decision.

