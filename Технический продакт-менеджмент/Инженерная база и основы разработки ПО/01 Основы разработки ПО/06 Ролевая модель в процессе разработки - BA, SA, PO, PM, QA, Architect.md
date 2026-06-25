---
title: 06 Ролевая модель в процессе разработки - BA, SA, PO, PM, QA, Architect
kind: concept
module: Основы разработки ПО
domain: software-engineering
learning_stage: core
pm_value: high
source_pages: ''
source_docs:
- 'HSE iSpring: Основы разработки программного обеспечения'
- Роли - семинар 2.docx
- Терминология - Основы разработки ПО.xlsx
depends_on:
- 01 SDLC - жизненный цикл разработки ПО
- 02 Методологии разработки - Agile, Scrum, Kanban, Waterfall
related:
- 'Технический продакт-менеджмент/Инженерная база и основы разработки ПО/00 Навигация/03 ВШЭ - Основы разработки ПО: карта курса и связи'
- Технический продакт-менеджмент/Инженерная база и основы разработки ПО/90 Сервисные материалы/93 Терминология - основы разработки ПО (расширенная карта)
- Технический продакт-менеджмент/Инженерная база и основы разработки ПО/05 Эксплуатация и сервис-менеджмент/40 ITSM и ITIL - сервисное управление и процессы
status: draft
mastery: skimmed
date_created: 2026-05-21
tags:
- technical-product-management
- software-engineering
- role-model
- hse
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Основы разработки ПО
review_interval_days: 0
completion_state_auto: not-started
---

# 06 Ролевая модель в процессе разработки - BA, SA, PO, PM, QA, Architect

> [!summary]
> Выбор процесса - это не только `Scrum vs Kanban`, а ещё и выбор координационного слоя: кто принимает приоритеты, кто режет требования, кто держит поток, кто защищает архитектуру и кто отвечает за поставку результата.

## Зачем это важно техпродакту
- один и тот же change проходит через разные контуры: `value -> requirements -> implementation -> quality -> release`
- спор о модели почти всегда на самом деле спор о том, где находится узкое место: в приоритетах, потоке, зависимостях или масштабе координации
- без понимания ролей легко перепутать `владельца ценности`, `владельца потока`, `владельца архитектуры` и `владельца срока`

## Роли по слоям
| Роль | Что держит | Где особенно заметна | Типовые артефакты |
| --- | --- | --- | --- |
| `Business Analyst` | бизнес-потребность, процессы, ожидания заказчика | intake, discovery, уточнение scope | problem statement, business requirements, process map |
| `System Analyst` | системное поведение, данные, интеграции | decomposition и handoff в разработку | system requirements, integration contracts, data mappings |
| `Product Owner` | ценность продукта и приоритет backlog | product delivery, feature trade-offs | product backlog, acceptance priorities |
| `Business Owner` | бизнес-результат инициативы и sponsorship | крупные программы и трансформации | business goals, success criteria, funding priorities |
| `Project Manager` | срок, бюджет, риск, объём | проектный governance layer | plan, milestones, risk register |
| `Flow Manager` | скорость и стабильность потока | `Kanban` и mixed workload | board policies, `WIP`, lead time review |
| `Delivery Manager` | координацию поставки и релизов | multi-team delivery и release coordination | delivery plan, release checklist, dependency log |
| `Scrum Master` | командный процесс и снятие impediments | `Scrum` cadence | planning/review/retro facilitation, impediment list |
| `Release Train Engineer` | синхронизацию нескольких команд | `SAFe`, `PI Planning`, dependency management | ART sync, dependency board, PI facilitation |
| `Solution Architect` | архитектуру конкретного решения | cross-service and cross-team design | architecture decisions, integration scheme |
| `Enterprise Architect` | архитектурные принципы уровня компании | enterprise governance | standards, target architecture, reference models |
| `Developer` | реализацию change в коде | build/change/fix loop | code, pull request, technical notes |
| `QA Engineer` | проверку качества и профилактику дефектов | verification before and after release | test cases, bug reports, smoke results |

> [!note]
> В реальной организации несколько ролей могут быть совмещены одним человеком. Важен не title, а то, какая функция действительно исполняется.

## Как роли меняются по модели
| Модель | Координационный центр | Ключевые роли | Ключевые артефакты | Ключевые ритуалы |
| --- | --- | --- | --- | --- |
| `Scrum` | cadence одной product-команды | `PO`, `Scrum Master`, команда, `QA`, при необходимости `BA/SA` | `Product Backlog`, `Sprint Backlog`, `Increment` | planning, daily, review, retrospective |
| `Kanban` | поток и ограничения параллелизма | `Flow Manager`, `Delivery Manager`, `BA/SA`, `Dev`, `QA` | board, `WIP` limits, service policies, release calendar | replenishment, flow review, delivery review, ежедневная синхронизация |
| `LeSS` | один продукт и несколько команд на одном backlog | единый `PO`, несколько команд, `Scrum Master`, shared expertise (`BA/SA/Architect`) | единый `Product Backlog`, integrated increment | общие backlog refinement/review/retro плюс team-level Scrum events |
| `SAFe` | программа из нескольких команд и зависимостей | `Business Owner`, `RTE`, `Solution Architect`, `PO`, команды, `QA`, `Delivery` roles | `PI` objectives, program/team backlogs, dependency map, architecture runway | `PI Planning`, ART sync, system demo, inspect & adapt |

## Быстрые эвристики выбора
- `Kanban` нужен там, где поток непрерывный: баги, инциденты, мелкие улучшения, аналитические запросы, интеграционные хвосты.
- `Scrum` силён там, где одна команда способна регулярно отдавать осмысленный increment продукта.
- `LeSS` уместен, когда продукт один, backlog один, а команд уже несколько и нужна интегрированная поставка без тяжёлой иерархии.
- `SAFe` нужен, когда change пересекает много команд, систем, governance-ограничений и бизнес-стейкхолдеров.
- В регулируемых и safety-critical средах реальность часто гибридная: agile-модель остаётся внутри delivery, а сверху добавляются stage gates, protocol reviews и compliance checks.

## Семинар 2: рабочая карта кейсов
- `ERP / НДС incident`, `BI-дашборды`, `Яндекс Еда / courier integrations` -> ближе к `Kanban`, потому что доминирует поток заявок, дефектов и мелких изменений.
- `ПРОФИ.РУ / новый раздел`, `Призма` -> базовая гипотеза `Scrum`, если это одна продуктовая команда с управляемым backlog и регулярным review результата.
- `Издательство / онлайн-озвучивание книг с ИИ` -> рабочая гипотеза `LeSS`, если мобильная, backend- и AI-части остаются внутри одного продукта и единого backlog.
- `MAX в ритейле`, `логистический оператор`, `LLM в ЭДО`, `адаптация ПО дрона` -> ближе к `SAFe`, потому что там много зависимостей, архитектурных решений и межкомандной координации.

## Что отдельно держать в голове
- `Product Owner` и `Business Owner` не одно и то же: первый управляет backlog, второй владеет business outcome.
- `Project Manager`, `Flow Manager` и `Delivery Manager` отвечают за разные контуры: проект, поток и поставку.
- `Solution Architect` и `Enterprise Architect` расходятся по масштабу: решение против enterprise standards.
- `Developer` и `QA` не существуют изолированно от процесса: их поведение определяется тем, живёт ли команда спринтами, потоком или программными инкрементами.

## Ограничения этого драфта
- Источник даёт шпаргалку по ролям и набор кейсов, но не даёт официального answer key.
- Некоторые распределения по `Scrum/LeSS/SAFe` здесь являются рабочими гипотезами, а не формальным учебным эталоном.
- Кейс `Призма` остаётся недоопределённым, пока не появится контекст задачи и масштаба изменений.

## Связанные заметки
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/01 Основы разработки ПО/02 Методологии разработки - Agile, Scrum, Kanban, Waterfall|02 Методологии разработки - Agile, Scrum, Kanban, Waterfall]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/00 Навигация/03 ВШЭ - Основы разработки ПО: карта курса и связи|03 ВШЭ - Основы разработки ПО: карта курса и связи]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/90 Сервисные материалы/92 Карта источников|92 Карта источников]]
