---
title: "03 UCP missed questions inbox - пробные тесты и ошибки"
kind: "review-inbox"
domain: "technical-product-management"
course: "UCP"
status: "active"
created: 2026-06-29
related:
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/99 Архив/2026-07-05 UCP legacy navigation/02 UCP flashcards dedup registry|02 UCP flashcards dedup registry]]"
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/99 Архив/2026-07-05 UCP legacy navigation/01 UCP weekly board - задания, экзамены и повторение|01 UCP weekly board]]"
tags:
  - ucp
  - review
  - missed-questions
  - exam
---

# 03 UCP missed questions inbox - пробные тесты и ошибки

> [!summary]
> Это inbox для ошибок после пробных тестов, устных прогонов и active recall. Сюда попадает только то, где реально был провал: неправильный ответ, неуверенный ответ, спутанные понятия, забытая формула или неверный пример.

## Правило

> [!danger]
> Не создавать новую общую колоду. Каждый missed question должен уйти в существующий доменный deck из [[Технический продакт-менеджмент/90 Сервисные материалы/99 Архив/2026-07-05 UCP legacy navigation/02 UCP flashcards dedup registry|02 UCP flashcards dedup registry]].

## Routing

| Дисциплина | Куда добавлять missed question | Что считать дублем |
|---|---|---|
| САП | [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/90 Сервисные материалы/95 Flashcards/95 Экзамен - САП UCP test bank|95 Экзамен - САП UCP test bank]] | тот же ArchiMate/TOGAF/data-governance вопрос без новой ловушки |
| Разработка ПО | [[Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/90 Сервисные материалы/95 Flashcards/95 Экзамен - Разработка ПО UCP test bank|95 Экзамен - Разработка ПО UCP test bank]] | тот же SDLC/role/testing/operations вопрос без новой формулировки |
| Low Code | [[Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/90 Сервисные материалы/95 Flashcards/95 Экзамен - Low Code test bank|95 Экзамен - Low Code test bank]] | тот же n8n/RAG/agent/workflow вопрос без production-risk нюанса |
| МУЦП | [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Модели управления цифровым продуктом/03 Повторение/97 МУЦП - банк экзаменационных вопросов|97 МУЦП - банк экзаменационных вопросов]] | тот же discovery/HADI/metric/A-B вопрос без новой ловушки |
| ЦБМ | [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Цифровые бизнес-модели/03 Повторение/96 ЦБМ - экзаменационный банк UCP|96 ЦБМ - экзаменационный банк UCP]] | тот же platform/marketplace/subscription/AI question без нового failure mode |
| Лидерство | [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Лидерство в корпоративной среде/03 Повторение/96 Лидерство в корпоративной среде - экзаменационный банк|96 Лидерство - экзаменационный банк]] | тот же style/value/safety/dark-side question без нового кейса |

## Test run log

| date | discipline | source | score | missed | next action |
|---|---|---|---:|---:|---|
| 2026-06-29 | UCP mixed | manual cockpit run | - | - | после первого реального прогона заполнить строки ниже |

## Missed question queue

| status | discipline | question | failure type | target deck | action |
|---|---|---|---|---|---|
| inbox | - | - | wrong / unsure / slow / no-example / formula | - | добавить после пробного теста |

## Capture template

```markdown
### YYYY-MM-DD - discipline - short question

- status: inbox
- source: missed-question
- discipline:
- original_question:
- my_wrong_answer:
- correct_answer:
- why_failed: wrong / unsure / slow / no-example / formula / confused-pair
- target_deck:
- duplicate_check:
- final_card:

Q: ...
A: ...
Ловушка: ...
Пример: ...
```

## Duplicate check protocol

| Шаг | Проверка |
|---|---|
| 1 | Найти ключевую фразу вопроса в целевом deck |
| 2 | Если вопрос уже есть, добавить только новую ловушку или пример |
| 3 | Если вопроса нет, добавить карточку с `source: missed-question` |
| 4 | Если вопрос относится к двум дисциплинам, выбрать primary deck и поставить cross-link |
| 5 | После добавления отметить строку в queue как `routed` |

## Failure taxonomy

| Тип провала | Что делать |
|---|---|
| wrong | добавить карточку с правильным ответом и ловушкой |
| unsure | добавить карточку с контрастом понятий |
| slow | добавить короткую карточку на recall без длинного объяснения |
| no-example | добавить карточку с примером и антипримером |
| formula | добавить карточку с формулой, переменными и интерпретацией |
| confused-pair | добавить карточку `A vs B`, а не две отдельные карточки |

## Weekly closeout

- [ ] Все новые missed questions имеют target deck.
- [ ] Дубли проверены по ключевой фразе.
- [ ] Карточки добавлены в доменные banks, а не в общий UCP dump.
- [ ] [[Технический продакт-менеджмент/90 Сервисные материалы/99 Архив/2026-07-05 UCP legacy navigation/02 UCP flashcards dedup registry|02 UCP flashcards dedup registry]] обновлен, если изменилось количество cards.
- [ ] [[Технический продакт-менеджмент/90 Сервисные материалы/99 Архив/2026-07-05 UCP legacy navigation/01 UCP weekly board - задания, экзамены и повторение|01 UCP weekly board]] получил следующий review repair.

