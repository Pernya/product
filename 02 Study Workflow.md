---
title: "02 Study Workflow"
kind: "index"
domain: "vault"
status: "evergreen"
tags:
  - technical-product-management
  - workflow
  - study
---

# 02 Study Workflow

> [!summary]
> Рабочий цикл сделан вокруг простого ритма: `homepage -> daily note -> 1 theory block -> 1 practice block -> weekly review -> git snapshot`.

## Daily rhythm
### 1. Старт
- Открываешь [[00 Home]] или [[01 Study Dashboard]].
- Через Calendar создаешь/открываешь сегодняшний daily note.

### 2. Выбор фокуса
- Берешь один теоретический блок:
  - architecture;
  - ML;
  - product analytics.
- И одну практику:
  - упражнение;
  - разбор кейса;
  - повторение review-note.

### 3. Фиксация прогресса
- Для новых заметок используй [[Технический продакт-менеджмент/_templates/note_template|note_template]].
- Для практик — [[Технический продакт-менеджмент/_templates/exercise_template|exercise_template]].
- Обновляй поля:
  - `status`: `draft`, `todo`, `active`, `review`, `done`, `evergreen`;
  - `mastery`: `skimmed`, `understood`, `practiced`, `explained`;
  - `review_due`: дата следующего повторения;
  - `date_completed`: когда завершил практику.

### 4. Закрытие сессии
- В daily note запиши:
  - что изучил;
  - что осталось неясным;
  - какой следующий шаг;
  - какие notes перевести в `review` или `done`.

## Weekly rhythm
- Раз в неделю создаешь weekly review через Calendar.
- Смотришь:
  - что реально завершено;
  - где застрял;
  - что перенести в следующий фокус;
  - какие темы требуют повторения.

## Что делают плагины в этом workflow
- `Homepage` — открывает [[00 Home]] на старте.
- `Calendar` — быстрый вход в daily/weekly notes.
- `Dataview` — живые таблицы на [[01 Study Dashboard]] и сервисных страницах.
- `Git` — локальная история изменений vault.
- `Notebook Navigator` — удобнее ходить по структуре и recent notes.
- `Advanced Tables` — быстрее редактировать таблицы.
- `Checklist` — быстро поддерживать чек-листы внутри daily/weekly review.

## Recommended status flow
| Status | Когда использовать |
| --- | --- |
| `draft` | заметка только создана, еще не разобрана |
| `todo` | знаешь, что это надо пройти, но еще не начал |
| `active` | текущий фокус недели или дня |
| `review` | тему нужно повторить и закрепить |
| `done` | практика/упражнение закрыто |
| `evergreen` | опорная заметка, которую используешь как reference |

## Recommended mastery flow
| Mastery | Что значит |
| --- | --- |
| `skimmed` | быстро просмотрел |
| `understood` | понял основную логику |
| `practiced` | прорешал или применил |
| `explained` | можешь объяснить без опоры на текст |

## Где смотреть прогресс
- [[01 Study Dashboard]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/All Tasks|All Tasks]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/All ML Exercises|All ML Exercises]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/All Review Notes|All Review Notes]]
