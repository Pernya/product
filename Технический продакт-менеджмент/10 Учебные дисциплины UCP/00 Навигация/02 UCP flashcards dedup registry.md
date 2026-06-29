---
title: "02 UCP flashcards dedup registry"
kind: "review-registry"
domain: "technical-product-management"
status: "active"
created: 2026-06-29
source_url: "https://baza-znaniy-ucp.vercel.app/"
tags:
  - ucp
  - flashcards
  - review
  - deduplication
---

# 02 UCP flashcards dedup registry

> [!summary]
> UCP flashcards не должны жить одной общей колодой. Правильная схема - доменные decks рядом с canonical notes и course hubs. Этот registry фиксирует, что уже сгенерировано после dedup, и куда добавлять новые вопросы.

## Source-of-truth decks

| Дисциплина UCP | Deck | Тип | Cards |
|---|---|---|---:|
| САП | [[Технический продакт-менеджмент/Архитектура предприятия/90 Сервисные материалы/95 Flashcards/95 Экзамен - САП UCP test bank|95 Экзамен - САП UCP test bank]] | targeted exam bank | 112 |
| Разработка ПО | [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/90 Сервисные материалы/95 Flashcards/95 Экзамен - Разработка ПО UCP test bank|95 Экзамен - Разработка ПО UCP test bank]] | targeted exam bank | 65 |
| Low Code | [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/90 Сервисные материалы/95 Flashcards/95 Термины - Low Code, n8n и AI-агенты|95 Термины - Low Code, n8n и AI-агенты]] | terms | 30 |
| Low Code | [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/90 Сервисные материалы/95 Flashcards/95 Экзамен - Low Code test bank|95 Экзамен - Low Code test bank]] | targeted exam bank | 75 |
| ЦБМ | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/03 Повторение/96 ЦБМ - экзаменационный банк UCP|96 ЦБМ - экзаменационный банк UCP]] | targeted exam bank | 84 |
| МУЦП | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Модели управления цифровым продуктом/03 Повторение/95 Термины - Модели управления цифровым продуктом|95 Термины - Модели управления цифровым продуктом]] | deduped terms | 54 |
| МУЦП | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Модели управления цифровым продуктом/03 Повторение/97 МУЦП - банк экзаменационных вопросов|97 МУЦП - банк экзаменационных вопросов]] | primary exam bank | 242 |

Known total in UCP-oriented review decks: `662` cards.

## Dedup policy

- Не создавать `UCP all-in-one flashcards.md`: это вернет дубли и сломает доменную навигацию.
- Новые САП-вопросы добавлять только в EA-domain decks.
- Новые Low Code / Разработка ПО вопросы добавлять только в engineering-domain decks.
- Новые МУЦП / ЦБМ вопросы добавлять только в course-layer `03 Повторение`.
- Если вопрос уже есть в canonical `95 Термины`, не копировать его в UCP bank без экзаменационной ловушки или специфичной формулировки.
- Если новая карточка нужна только как формула/шпаргалка, сначала проверить course cheat sheet, а не добавлять duplicate card.

## Coverage decision

| Дисциплина | Решение |
|---|---|
| САП | покрыто targeted bank; дополнять только missed questions |
| МУЦП | покрыто основным exam bank + deduped terms; второй банк не нужен |
| Low Code | gap закрыт terms + targeted test bank |
| Разработка ПО | покрыто targeted bank + screenshot bank |
| ЦБМ | покрыто targeted UCP bank + existing ЦБМ terms |

## Следующий проход

- [ ] После реального теста добавлять только missed questions с пометкой `source: missed-question`.
- [ ] Раз в неделю прогонять дубли между UCP banks и canonical `95 Термины` по точному совпадению вопроса.
