---
title: "00 Low Code cockpit - экзамен, практика, повторение"
kind: "cockpit"
domain: "software-engineering"
course: "Low-code разработка"
status: "active"
source_url: "https://baza-znaniy-ucp.vercel.app/lowcode/web"
created: 2026-06-29
tags:
  - ucp/low-code
  - low-code
  - automation
  - cockpit
  - exam
  - review
---

# 00 Low Code cockpit - экзамен, практика, повторение

> [!summary]
> Рабочая панель по Low Code. Цель - уметь объяснить, когда low-code ускоряет бизнес, а когда создает скрытый техдолг: `process -> trigger -> data -> workflow -> exception -> ownership -> production readiness`.

## Открыть в первую очередь

| Экран | Когда открывать |
|---|---|
| [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Low Code/00 Навигация/Low Code - карта курса и экзаменационный маршрут|Low Code - карта курса и экзаменационный маршрут]] | если нужен маршрут сайта UCP |
| [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/08 Low-code, automation и AI-инструменты/60 Low-code, no-code и citizen development|60 Low-code, no-code и citizen development]] | если нужно определение и область применения |
| [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/08 Low-code, automation и AI-инструменты/61 n8n и workflow automation как операционный слой|61 n8n и workflow automation]] | если нужно разобрать workflow |
| [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/08 Low-code, automation и AI-инструменты/62 AI-агенты, RAG и low-code production readiness|62 AI-агенты, RAG и readiness]] | если вопрос про AI/RAG/agents |
| [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/90 Сервисные материалы/95 Flashcards/95 Экзамен - Low Code test bank|95 Экзамен - Low Code test bank]] | если нужно active recall |

## Каркас ответа

> [!important]
> Low-code не отвечать как "быстро и без программистов". Сильный ответ показывает границы применимости, состояние, ошибки, ownership и production readiness.

| Слой ответа | Что назвать | Типичная ошибка |
|---|---|---|
| Process | какой процесс автоматизируем и зачем | автоматизировать хаос без process owner |
| Trigger | что запускает workflow | забыть idempotency и повторные события |
| Data | где живут данные и кто владелец | хранить критичные данные в случайной таблице |
| Workflow | transform/action/branching | описывать только happy path |
| Exception path | retries, alerts, manual fallback | не проектировать сбои |
| Ownership | кто поддерживает после запуска | оставить workflow без владельца |
| Readiness | logging, access, secrets, tests, monitoring | считать demo production-ready |

## Темы и проверочные выходы

| Тема | Что повторить | Мини-выход |
|---|---|---|
| No-code vs low-code | [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/08 Low-code, automation и AI-инструменты/60 Low-code, no-code и citizen development|60 Low-code, no-code и citizen development]] | отличить citizen development от engineering delivery |
| Workflow automation | [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/08 Low-code, automation и AI-инструменты/61 n8n и workflow automation как операционный слой|61 n8n и workflow automation]] | описать trigger, transform, action, state, error path |
| AI-агенты | [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/08 Low-code, automation и AI-инструменты/62 AI-агенты, RAG и low-code production readiness|62 AI-агенты, RAG и readiness]] | объяснить tool use, memory, guardrails, escalation |
| RAG | [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/08 Low-code, automation и AI-инструменты/62 AI-агенты, RAG и low-code production readiness|62 AI-агенты, RAG и readiness]] | назвать retrieval, chunking, ranking, grounding, eval |
| n8n practice | [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/06 Практика и повторение/67 n8n - workflow orchestration и attendance pipeline|67 n8n practice]] | разобрать реальный pipeline без магии |

## Мини-кейсы для самопроверки

### Кейс 1. Автоматизация отправляет дубли клиентам

Ответ должен содержать:

- trigger source;
- idempotency key;
- state table;
- retry policy;
- alert и manual fallback;
- кто owner.

### Кейс 2. Бизнес хочет собрать CRM на no-code

Ответ должен содержать:

- какие процессы можно оставить в low-code;
- какие данные критичны;
- security/access model;
- интеграции;
- критерий перехода в custom development.

### Кейс 3. RAG-бот отвечает уверенно, но неверно

Ответ должен содержать:

- retrieval failure;
- stale source или missing source;
- grounding;
- confidence/abstention policy;
- eval set;
- human escalation.

### Кейс 4. n8n workflow упал ночью

Ответ должен содержать:

- logging;
- retry;
- dead-letter/manual queue;
- monitoring;
- ownership;
- runbook.

## Быстрые карточки-проверки

- Чем no-code отличается от low-code?
- Что такое citizen development и где его риск?
- Почему trigger без state опасен?
- Что такое idempotency в workflow?
- Когда Postgres лучше Data Table?
- Почему Code node не должен становиться скрытым backend?
- Какие 7 точек отказа RAG нужно проверять?
- Чем AI-agent отличается от обычного LLM prompt?
- Что делает workflow production-ready?
- Когда low-code надо остановить и перейти в custom development?

## Finish checklist

- [ ] Я могу описать workflow через `process -> trigger -> data -> workflow -> exception -> ownership -> readiness`.
- [ ] Я решил один кейс про automation failure.
- [ ] Я ответил на 10 вопросов из [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/90 Сервисные материалы/95 Flashcards/95 Экзамен - Low Code test bank|95 Экзамен - Low Code test bank]].
- [ ] Я могу объяснить, почему demo не равно production.

