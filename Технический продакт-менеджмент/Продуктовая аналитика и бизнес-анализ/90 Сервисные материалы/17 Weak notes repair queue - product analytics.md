---
title: "17 Weak notes repair queue - product analytics"
kind: "service"
domain: "product-analytics"
status: "active"
created: 2026-06-29
source:
  - "local vault audit 2026-06-29"
related:
  - "[[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/00 Навигация/00 Product analytics cockpit - решения, метрики, эксперименты, HSE-UCP|00 Product analytics cockpit]]"
  - "[[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/_bases/Product analytics control.base|Product analytics control.base]]"
tags:
  - product-analytics
  - vault-governance
  - repair-queue
---

# 17 Weak notes repair queue - product analytics

> [!summary]
> Очередь слабых заметок после пересборки раздела `Продуктовая аналитика и бизнес-анализ`. Raw/capture notes сюда не попадают: слабой считается рабочая заметка, если по ней нельзя сразу получить output, ответить на вопрос или закрыть практику.

## Audit rule

| Signal | Meaning |
|---|---|
| `< 260 words` in non-capture note | слишком тонкая статья или practice bridge |
| `< 3 headings` | нет нормальной структуры для чтения/повторения |
| no links to canonical notes | заметка изолирована от маршрута |
| no tasks/checklist in practice note | нельзя понять, что считать выполнением |
| placeholders/TODO markers | заметка прямо просит доработку |

## Repair standard

Каждая repaired note должна иметь:

- [ ] one-line decision purpose: какое решение или действие она поддерживает;
- [ ] минимум 3 рабочих блока: context, framework, execution/checklist;
- [ ] ссылки на canonical/product analytics notes;
- [ ] 2-minute start;
- [ ] finish criteria;
- [ ] review prompts или карточки, если это учебная дисциплина.

## Priority queue

| Priority | Note | Problem | Repair target | Status |
|---:|---|---|---|---|
| 1 | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Основы проведения продуктовых исследований/02 Практика/76.P1 Практика - исследовательский план и interview guide|76.P1 Research practice]] | practice слишком короткая; нет decision matrix и evidence table | полноценный research-plan template + interview guide + synthesis | repaired 2026-06-29 |
| 2 | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Управление портфелем проектов/02 Практика/77.P1 Практика - портфель, capacity и roadmap|77.P1 Portfolio practice]] | нет capacity model, sequencing logic, examples | portfolio board + capacity trade-off + decision memo | repaired 2026-06-29 |
| 3 | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/UX-UI аналитика цифровых продуктов/02 Практика/78.P1 Практика и домашние задания - UX UI аналитика|78.P1 UX/UI practice]] | нет diagnostic rubric и связи qual/quant | UX friction audit + metric mapping + redesign hypothesis | repaired 2026-06-29 |
| 4 | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Наука о данных для бизнеса/01 Концепты/79.1 Data science for business - use case economics, model risk и impact|79.1 DS for business]] | короткая concept note; не хватает product/business framing | use-case economics + model risk + impact logic | repaired 2026-06-29 |
| 5 | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Управление распределенными командами/01 Концепты/80.1 Distributed teams - ownership, async artifacts и dependency management|80.1 Distributed teams]] | есть схема, но нет operating contract и anti-patterns | ownership contract + async rules + dependency escalation | repaired 2026-06-29 |
| 6 | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Основы проведения продуктовых исследований/01 Концепты/76.1 Research design - вопрос, метод, выборка, evidence quality|76.1 Research design]] | concept too thin | method selection matrix + bias risks + evidence quality | repaired 2026-06-29 |
| 7 | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/UX-UI аналитика цифровых продуктов/01 Концепты/78.1 UX UI analytics - сценарии, friction, funnels и qual quant synthesis|78.1 UX UI analytics]] | concept too thin | scenario/funnel/friction synthesis model | repaired 2026-06-29 |
| 8 | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Управление портфелем проектов/01 Концепты/77.1 Portfolio operating model - buckets, capacity, WIP и governance|77.1 Portfolio operating model]] | concept too thin | governance model + portfolio review ritual | repaired 2026-06-29 |
| 9 | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Управление распределенными командами/02 Практика/80.P1 Практика и домашние задания - distributed teams|80.P1 Distributed teams practice]] | practice too thin | team charter + DRI/RACI + dependency board + escalation playbook | repaired 2026-06-29 |
| 10 | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/06 Библиотека и ресурсы/51 Источники комплексной методологии|51 Источники комплексной методологии]] | source note не говорил, какой output делать после чтения | use-case map + reading order by artifact + finish criteria | repaired 2026-06-30 |
| 11 | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/02 Практика/67 Проект и домашние задания - трансформация бизнес-модели|67 Проект ЦБМ]] | practice bridge слишком тонкий для проекта | business-model transformation readout + decision matrix + finish checklist | repaired 2026-06-30 |
| 12 | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Модели управления цифровым продуктом/02 Практика/81.P3 Домашние задания и артефакты - Avito, discovery и product decisions|81.P3 Avito]] | Avito/homework layer без product decision contract | Avito decision memo + data sanity checks + case decomposition | repaired 2026-06-30 |

## Current sprint

- [x] Repair 76.P1: research plan and interview guide.
- [x] Repair 77.P1: portfolio, capacity and roadmap practice.
- [x] Repair 78.P1: UX/UI audit practice.
- [x] Repair 79.1 and 79.P1: DS business impact and homework canvas.
- [x] Repair 80.1: distributed team operating model.
- [x] Repair 76.1: research design concept.
- [x] Repair 77.1: portfolio operating model concept.
- [x] Repair 78.1: UX/UI analytics concept.
- [x] Repair 80.P1: distributed teams practice.
- [x] Update [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/00 Навигация/04 Product analytics assignment board - HSE, UCP, МУЦП|04 Product analytics assignment board]] with repaired practice links if needed.
- [x] Add [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/90 Сервисные материалы/19 Output artifact factory - product analytics|19 Output artifact factory]].
- [x] Repair 51: source reading layer as artifact-driven reading order.
- [x] Repair 67: ЦБМ project as business-model transformation readout.
- [x] Repair 81.P3: Avito case as product decision memo.

## Remaining after sprint

| Type | Count / examples | Decision |
|---|---|---|
| Term decks with 1 heading | `95 Термины - UX UI`, `95 Термины - Продуктовая аналитика`, `95 Термины - Техноброкер`, etc. | не чинить как articles; следующий проход должен расширять их как карточки/active recall, а не как long notes |
| General flashcards | `95 Термины - Приоритизация`, `95 Термины - Основа продукта`, `95 Термины - Метрики и аналитика` | оставить в review layer; чинить через flashcard generation tooling |
| Bibliography/source notes | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/06 Библиотека и ресурсы/51 Источники комплексной методологии|51 Источники комплексной методологии]] | repaired: источник теперь привязан к output factory |
| False positives | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Лидерство в корпоративной среде/02 Практика/82.P1 Практика и домашние задания - corporate leadership|82.P1 corporate leadership]] | уже action-ready; scanner цепляет слово "заполнения" |
| Large but still marked by placeholders | МУЦП/Техноброкер/ЦБМ advanced notes | чинить отдельно после карточек и STT/OCR, чтобы не смешивать source gaps и article repair |

## Done rule

> [!important]
> Статья считается repaired только если по ней можно выполнить одно задание без дополнительного объяснения от меня или преподавателя.
