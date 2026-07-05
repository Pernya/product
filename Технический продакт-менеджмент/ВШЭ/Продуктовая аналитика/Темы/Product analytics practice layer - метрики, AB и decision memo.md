---
title: "75.2 Product analytics practice layer - метрики, AB и decision memo"
kind: "concept"
module: "Продуктовая аналитика"
domain: "product-analytics"
learning_stage: "core"
pm_value: "high"
status: "evergreen"
generated_by: "codex-practice-sync-2026-06-25"
tags:
  - technical-product-management
  - product-analytics
  - metrics
  - experiments
  - decision-memo
study_read: false
study_practiced: false
study_repeated: false
review_count: 0
completion_state_auto: "not-started"
---

# 75.2 Product analytics practice layer - метрики, AB и decision memo

> [!summary]
> Практика продуктовой аналитики — это не построить график, а принять или улучшить решение. Каждый расчёт должен заканчиваться управленческим выводом: что меняем, почему, насколько уверены и какой риск остаётся.

## Канонический маршрут анализа
```plantuml
@startuml
left to right direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 18
rectangle "Question" as Q
rectangle "Metric definition" as M
rectangle "Data / segments" as D
rectangle "Analysis / test" as A
rectangle "Interpretation" as I
rectangle "Decision memo" as R
Q --> M --> D --> A --> I --> R
@enduml
```

## Минимальный quality bar
- вопрос сформулирован до анализа;
- метрика имеет numerator, denominator, window, grain;
- сегменты выбраны до просмотра результата;
- для эксперимента есть MDE, sample, power и guardrails;
- вывод отделяет факт, интерпретацию и решение;
- есть next step: масштабировать, остановить, повторить, докопать качественно.

## Promoted from Capture: HSE iSpring overview

Источник: [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Источники/Capture Drafts/2026/05/2026-05-21 - HSE - Продуктовая аналитика - iSpring humanized overview|HSE - Продуктовая аналитика - iSpring humanized overview]].

### Data-driven vs data-informed

`Data-driven` полезен как дисциплина: не спорить вкусами, а опираться на факты. Но для продакта безопаснее `data-informed`: данные являются сильным входом в решение, но не заменяют контекст, ограничения, стратегию, качество данных и цену ошибки.

Практическое правило: если данных мало, они запаздывают или не отвечают на вопрос причинности, решение нельзя выдавать за "объективное". Нужно явно написать, что известно, что предполагается и какой следующий learning step закрывает неопределённость.

### TEMA как антихаос-рамка

`TEMA`:
- `Target it` - сначала цель анализа;
- `Explore it` - контекст, ограничения, сценарий, бизнес-вопрос;
- `Metric it` - выбор метрик после постановки вопроса;
- `Analyse it` - интерпретация и решение.

Это защищает от типовой ошибки: начать с доступной метрики и задним числом придумать, что она якобы отвечает на продуктовый вопрос.

### AARRR, HEART, HADI и growth

`AARRR` нужен для lifecycle-разбора: acquisition, activation, retention, referral, revenue. `HEART` нужен для качества опыта и UX-сценариев: happiness, engagement, adoption, retention, task success. `HADI` нужен для управляемой проверки гипотез: не просто придумать идею, а заранее определить действие, данные и критерий интерпретации.

`Growth hacking` в этой логике не набор трюков, а быстрый цикл исследования, дешёвых тестов, аналитики и delivery. Если growth-команда не фиксирует learning, она не хакает рост, а просто перебирает активности.

## Promoted from text-bearing Capture: hypothesis operating loop

Источник: [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Источники/Capture Drafts/2026/05/material raw - презентации-презентация-лекция-5-работа-с-гипотезами|Лекция 5 - Работа с гипотезами]].

Хорошая гипотеза - это не идея фичи. Это маленький контракт на обучение:
- `Если ..., то ...` - причинно-следственная ставка.
- `Чтобы проверить это ...` - дизайн проверки.
- `Мы будем правы, если ...` - критерий принятия решения.
- `Если правы ...` - план масштабирования.
- `Если нет ...` - план остановки или разворота.

Ключевой практический смысл: `план Б` не вторичен, потому что большинство продуктовых гипотез не подтверждаются. Если заранее не указано, что делаем при провале, команда будет защищать уже сделанную работу вместо того, чтобы учиться.

### RAT before MVP

`RAT` (`Riskiest Assumption Test`) полезнее, чем автоматическое строительство MVP, когда главный риск можно проверить дешевле. В банковском примере полная гипотеза "люди будут открывать больше вкладов со страницы карты" распадается на более дешёвую проверку: увидят ли ссылку, нажмут ли, откроют ли лендинг, заполнят ли форму.

Правило: сначала проверять самое рискованное допущение, а не строить самый большой прототип. Дешёвая проверка может быть `fake door`, одновариантный тест, кликабельный wireframe, концепт-тест, side-by-side сравнение или короткий коридорный UX-тест.

### RICE / ICE как слой над HADI

`RICE` и `ICE` не заменяют HADI. Они отвечают на другой вопрос: какую гипотезу проверять первой.

- `RICE = Reach * Impact * Confidence / Effort`.
- `ICE = Impact * Confidence * Ease`.

Сначала нужна формулировка HADI, затем скоринг. Если скорить сырые идеи без гипотезы, высокие баллы получают громкие пожелания, а не управляемые проверки.
