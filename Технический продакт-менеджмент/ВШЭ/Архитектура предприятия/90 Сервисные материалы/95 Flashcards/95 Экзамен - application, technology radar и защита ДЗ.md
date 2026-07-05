---
title: "95 Экзамен - application, technology radar и защита ДЗ"
kind: review
review_type: flashcards
module: "Сервисные материалы"
domain: enterprise-architecture
learning_stage: review
pm_value: high
source_origin: "HSE / Совершенствование архитектуры предприятия"
source_docs:
  - "_КрамаренкоАА_Совершенствование_архитектуры_предприятия_v1_04_20260522.pdf"
  - "HSE seminar transcripts 2026-04-04..2026-06-15"
review_group: "EA экзамен"
cards_total: 49
tags:
  - technical-product-management
  - enterprise-architecture
  - flashcards
  - flashcards/enterprise-architecture
  - flashcards/exam
  - flashcards/application
  - flashcards/defense
---

# 95 Экзамен - application, technology radar и защита ДЗ

> [!summary]
> Карточки по следующему недоимпортированному слою: application architecture styles, technology radar, data modeling levels и реальные вопросы защиты.

## Application architecture

Чем application architecture style отличается от IT landscape?::IT landscape показывает набор систем и их роль в enterprise; style показывает, как система или группа сервисов устроена внутри: монолит, модули, микросервисы или гибрид.

Что такое монолит?::Одна система/один deployable, где большая часть логики живёт внутри общего runtime.

Когда монолит уместен?::На ранней стадии, при малом числе команд и низкой сложности домена, если важна скорость запуска.

Что такое модульная архитектура?::Архитектура, где логика разделена на модули с явными границами, но deployment может оставаться единым.

Почему модульная архитектура полезна до микросервисов?::Она выделяет bounded contexts и снижает coupling без немедленной цены распределённой системы.

Что такое микросервисная архитектура?::Набор автономных сервисов с отдельным lifecycle, API/contracts, ownership и независимым deployment.

Когда микросервисы оправданы?::Когда есть независимые bounded contexts, разные команды, разные нагрузки, разные release cycles и зрелая эксплуатация.

Что такое распределённый монолит?::Много сервисов/deployments, но общий coupling, shared database, общий release и отсутствие реальной автономии.

Что такое гибридная application architecture?::Часть домена остаётся модульной, а отдельные bounded contexts выносятся в автономные сервисы.

Почему клиент-серверная архитектура не равна микросервисам?::Client-server описывает распределение вычислений между клиентом и сервером; микросервисы описывают декомпозицию серверной/application логики.

Какой главный риск "сразу сделать микросервисы"?::Усложнить эксплуатацию, сеть, consistency, monitoring и deployment до появления реальных доменных границ.

Что нужно показать на защите, если выбраны микросервисы?::Bounded contexts, owners, data boundaries, APIs/flows, contracts, CI/CD, monitoring, logging и failure handling.

## Technology radar

Что такое technology radar?::Инструмент architecture governance для управления технологиями, стандартами, lifecycle, рисками и допустимостью применения.

Зачем business-level архитектуре technology radar?::Чтобы не выбирать стек хаотично и заранее видеть support, vendor, security, migration и debt risks.

Какие типовые кольца technology radar?::Adopt, trial, assess, hold.

Что значит adopt?::Технология разрешена и рекомендована для стандартного применения.

Что значит trial?::Технологию можно использовать в пилотах или ограниченных сценариях с критериями успеха.

Что значит assess?::Технология изучается, но ещё не является стандартом для critical path.

Что значит hold?::Технологию не следует использовать в новых решениях; для existing usage нужен migration или exception.

Какие сектора могут быть в radar?::Backend, frontend, data, infrastructure, security, integration, observability.

Как technology radar связан с architecture board?::Board пересматривает standards, templates, exceptions, tech debt и статусы технологий в radar.

Когда технология становится technological debt?::Когда она устарела, unsupported, не соответствует стандартам или используется без migration plan/exception.

Что должно быть в radar decision?::Technology, sector, ring, reason, owner, constraints, review date, migration impact.

Почему импортозамещение является architecture issue?::Потеря vendor support, запасных частей и migration path влияет на availability, risk, cost и target architecture.

## Infrastructure risk

Что показывает пример с ЦОД и оборудованием Cisco?::Инфраструктурная причина может быть скрыта до отказа vendor support; проблема охлаждения/оборудования становится архитектурным риском.

Какие параметры infrastructure нужно проверять при выборе размещения?::On-prem/private/public cloud, закупка capacity, RTO/RPO, DR, migration, repatriation, physical equipment, oversubscription.

Что такое RTO?::Recovery Time Objective - допустимое время восстановления после сбоя.

Что такое RPO?::Recovery Point Objective - допустимая потеря данных по времени.

Что такое DR plan?::Disaster Recovery plan - план восстановления при серьёзном отказе площадки, инфраструктуры или критичного сервиса.

Что такое repatriation в cloud/infrastructure context?::Возможность вернуть workload или данные из cloud/внешней площадки обратно в свой контур или на другие мощности.

## Data modeling

Чем conceptual data model отличается от logical?::Conceptual фиксирует бизнес-сущности и смысл; logical добавляет атрибуты, ключи, связи, правила и cardinality.

Чем logical data model отличается от physical?::Physical задаёт таблицы, колонки, типы, индексы, partitions, storage engine и schema details.

Что такое metadata?::Данные о данных: определения, владельцы, источники, lineage, трансформации, quality rules, ограничения доступа.

Почему metadata обязательны?::Без них нельзя объяснить происхождение, смысл, качество и правила использования данных.

Что такое цифровой двойник?::Цифровое представление физического объекта, услуги, процесса или системы, через которое можно наблюдать, анализировать или управлять реальностью.

Пример цифрового двойника для доставки?::Модель доставки: заказ, курьер, маршрут, статус, ETA, отклонения и события.

Какой ArchiMate элемент подходит для бизнесовой сущности?::Business Object.

Какой ArchiMate элемент подходит для данных внутри приложения или DWH?::Data Object.

Какой ArchiMate элемент подходит для physical backup/file/deployed data artifact?::Artifact.

## Defense traps

Какой главный вопрос преподавателя на защите?::Как этот driver/goal/principle/KPI реализуется в архитектуре предприятия?

Как отвечать на вопрос про driver?::Показать current problem, target state, business change, application/data/technology realization, gap и work package.

Почему "дублирование данных" не goal?::Это problem/driver/assessment; goal должен описывать желаемое состояние, например единая master-запись.

Как объяснить единый источник правды?::Назвать сущность, system of record, owner, consumers, data contract, duplicate handling и flows.

Как объяснить безопасность внешнего data lake/cloud?::Показать data sensitivity, constraints, encryption, access, audit, jurisdiction, backup, contract и owner approval.

Почему KPI без data source слабый?::Непонятно, кто его считает, из каких данных, с какой частотой и кто отвечает за качество.

Что добавить перед защитой для traceability?::Таблицу motivation -> capability -> process -> app -> data -> tech -> work package.

Что говорить, если цель "развитие онлайн-канала"?::Показать ecommerce/front, CRM, order management, payment, delivery integration, client master data, KPI доли онлайн-продаж.

Что говорить, если цель "проактивный мониторинг аварий"?::Показать sensors/drones/events, status platform, source of truth, alerting, response process, analytics and work packages.

Что делает модель декоративной?::Несвязанные схемы без объяснения, как goals, systems, data, technology и roadmap реализуют друг друга.
