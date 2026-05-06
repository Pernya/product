---
title: 03 Discovery, Delivery и Learning Loop
kind: method
module: Основы продукта
domain: product-analytics
learning_stage: core
pm_value: high
source_pages: 'Notion: Приоритизация; Notion: Главное. Метрики'
source_docs:
- 01 Notion - Приоритизация.md
- 02 Notion - Главное. Метрики.md
depends_on:
- 01 Этапы создания продукта
- 02 Как продукт создает ценность
tags:
- technical-product-management
- discovery
- delivery
- hadi
- product-analytics
- review
- review/product-analytics
- review/concepts
study_read: false
study_practiced: false
review_group: Основы продукта
review_interval_days: 0
completion_state_auto: not-started
---

# 03 Discovery, Delivery и Learning Loop

> [!summary]
> Продуктовая работа распадается на три разных контура: `искать правильную проблему`, `надежно доставлять решение` и `учиться на данных`. Если смешать их в один backlog, команда начинает путать важность, срочность и доказанность.

## Схема трёх контуров

```plantuml
@startuml
left to right direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 18
skinparam linetype ortho
skinparam rectangle {
  BackgroundColor #F8FAFC
  BorderColor #0F172A
  FontColor #0F172A
}

rectangle "Discovery:\nпроблема /\ninsight /\nclarity" as Discovery
rectangle "Delivery:\nbuild /\nrelease /\nquality" as Delivery
rectangle "Learning:\ndata /\ncausal read /\ndecision" as Learning
rectangle "Backlog /\nroadmap update" as Backlog

Discovery --> Delivery
Delivery --> Learning
Learning --> Backlog
Backlog --> Discovery
@enduml
```

## Почему это разделение критично
Многие команды ведут один большой backlog и считают, что этого достаточно. На практике это ломает систему:
- идеи выглядят как почти готовые задачи;
- delivery-команда получает недооформленные гипотезы;
- discovery вытесняется срочным delivery;
- learning после релиза теряется и не влияет на будущие решения.

Разделение контуров нужно, чтобы каждый тип работы имел свой ритм, свою степень ясности и свой критерий завершения.

## Три вида backlog
### Бэклог идей
Сырые направления и гипотезы, где мало данных и много неопределённости.

### Discovery backlog
То, что уже стоит исследовать глубже:
- проблема выглядит значимой;
- есть первые evidence;
- понятно, чего именно не хватает для решения.

### Delivery backlog
То, что уже прошло достаточно прояснения:
- решение более-менее понятно;
- зависимости видимы;
- есть критерии успеха;
- можно коммититься в реализацию.

## Discovery
Цель discovery — не придумать как можно больше идей, а понять:
- есть ли проблема;
- насколько она частая и болезненная;
- у кого она сильнее;
- какие есть plausible варианты решения.

Инструменты:
- интервью и наблюдения;
- карта сценариев;
- анализ текущих данных;
- size of problem;
- быстрые прототипы и smoke-tests.

Discovery заканчивается не “чувством уверенности”, а достаточным уровнем ясности для следующего шага.

## Delivery
Цель delivery — доставить решение предсказуемо и без потери качества.

Здесь нужны:
- decomposition;
- backlog refinement;
- dependency map;
- sequencing;
- release planning;
- quality gate.

Главная ошибка — тащить в delivery гипотезу, которая ещё не прошла discovery. Тогда сроки обсуждаются раньше, чем ценность.

## Learning loop
После запуска надо понять:
- был ли эффект;
- насколько он устойчив;
- причинно связан ли он с изменением;
- масштабировать его, откатывать или дорабатывать.

Инструменты:
- HADI;
- продуктовые метрики;
- A/B-тесты;
- post-analysis;
- корректировка backlog и roadmap.

Но сильный learning-loop отвечает ещё и на более глубокие вопросы:
- корректны ли вообще данные и split;
- насколько эффект статистически надёжен;
- достаточно ли он велик для бизнеса;
- не куплен ли локальный uplift ценой guardrails;
- не является ли улучшение поверхностным, краткоживущим или сегментно-ограниченным.

Именно здесь продуктовая аналитика перестаёт быть “отчётностью после релиза” и становится системой принятия решения.

Полный разбор этого слоя вынесен отдельно: [[03.1 Learning - как превращать запуск в знание, решение и следующий шаг]].

## HADI как мост между слоями
HADI особенно важен, потому что соединяет discovery, delivery и learning:
- `H` — формулируем гипотезу;
- `A` — делаем изменение;
- `D` — собираем данные;
- `I` — делаем вывод и меняем систему.

Это не модная аббревиатура, а дисциплина против хаотичных интерпретаций.

## Что должно быть у хорошей гипотезы
- конкретное изменение;
- понятная аудитория;
- ожидаемый эффект;
- primary metric;
- горизонт наблюдения;
- stop condition или условие успеха.

Без этого learning-loop быстро превращается в постфактум-рационализацию.

## Частые поломки процесса
- Discovery идёт без критериев и копит мнения.
- Delivery коммитит сроки для ещё недоказанных решений.
- Learning превращается в чтение графика без статистической проверки.
- Результаты не возвращаются обратно в backlog.

## Кейс
Идея: сократить onboarding до трёх экранов.

Правильный цикл:
- discovery показывает, что проблема не в длине onboarding, а в длинном профиле;
- delivery реализует progressive profiling;
- learning меряет activation, completion первого действия и retention;
- выясняется, что activation вырос, а retention — нет;
- команда делает вывод: проблема закрыта только частично.

Вот так learning возвращается обратно в product loop, а не заканчивается фразой “метрика выросла”.

## Правильный рабочий ритм
- Еженедельно держать отдельный обзор discovery.
- Не превращать delivery-митинг в обсуждение всех идей.
- Регулярно возвращаться к learning и решать: scale, iterate, rollback или stop.

## Связанные заметки
- [[03.1 Learning - как превращать запуск в знание, решение и следующий шаг]]
- [[13 HADI и цикл работы с гипотезами]]
- [[20 Приоритизация как система управления ресурсом]]
- [[30 A-B тесты для продукта]]
- [[40 Процессы продуктовой разработки и flow management]]
