---
title: "89 ЦБМ - AI-бизнес-модели, workflow, inference cost и outcome economics"
kind: "concept"
module: "Цифровые бизнес-модели"
domain: "product-analytics"
learning_stage: "advanced"
pm_value: "high"
status: "working"
source_origin: "HSE iSpring"
source_unit: "Цифровые бизнес-модели"
source_docs:
  - "Лекция 5. AI-бизнес-модели: как AI меняет экономику компаний.pdf"
  - "HSE digital business models: lecture 5 raw capture"
  - "2026-05-18__Цифровые бизнес-модели__лекция__AI-бизнес-модели.txt"
  - "2026-06-03__Цифровые бизнес-модели__семинар__AI-агенты.txt"
  - "семинар 4 AI агенты aI.pdf"
depends_on:
  - "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/01 Концепты/85 ЦБМ - Цифровая экономика, данные и value network"
related:
  - "Технический продакт-менеджмент/Машинное обучение и Data Science/04 Deep Learning/09.4 GenAI, LLM, RAG, prompt engineering и fine-tuning"
  - "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/03 Эксперименты и причинность/31.2 Product ML, uplift и policy layer"
  - "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/01 Концепты/90 ЦБМ - Монетизация цифровых продуктов и revenue mechanics"
  - "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/02 Практика/66 Семинар 4 - AI-агенты и внедрение AI в бизнес-модель"
  - "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/00 Навигация/92 ЦБМ - Расшифровки курса, кейсы и экзаменационные акценты"
tags:
  - technical-product-management
  - product-analytics
  - hse
  - digital-business-models
  - ai-business-models
  - genai
  - unit-economics
  - review
  - review/product-analytics
study_read: false
study_practiced: false
study_repeated: false
review_group: "Цифровые бизнес-модели"
review_interval_days: 0
completion_state_auto: "not-started"
---

# 89 ЦБМ - AI-бизнес-модели, workflow, inference cost и outcome economics

> [!summary]
> AI-бизнес-модель определяется не тем, что "в продукте есть AI", а тем, как AI встроен в цепочку создания ценности, меняет cost structure, workflow, pricing и defensibility. Устойчивыми будут модели, которые владеют workflow, данными, distribution и экономикой результата, а не просто тонкой оберткой над чужой моделью.

## Где это в курсе
- Лекция 5: `AI-бизнес-модели: как AI меняет экономику компаний`.
- Опорный raw capture: [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/04 Источники/Capture Drafts/2026/05/material raw - презентации-лекция-5-ai-бизнес-модели-как-ai-меняет-экономику-компаний|Лекция 5 raw capture]].
- Семинарская практика: [[66 Семинар 4 - AI-агенты и внедрение AI в бизнес-модель]].
- ML bridge: [[Технический продакт-менеджмент/Машинное обучение и Data Science/04 Deep Learning/09.4 GenAI, LLM, RAG, prompt engineering и fine-tuning|GenAI, LLM, RAG, prompt engineering и fine-tuning]].

## AI как инфраструктурный сдвиг
Лекция начинает с различия:

- классический вычислительный слой: `данные -> вычисления -> результат`;
- AI-вычислительный слой: `контекст -> reasoning / generation -> действие`.

Главная формулировка: AI-layer - инфраструктура, которая превращает интеллектуальные задачи в программируемые операции.

Это означает, что AI влияет не только на UX, а на:

- стоимость операции;
- скорость выполнения задачи;
- количество людей на успешную операцию;
- затраты на контроль качества;
- возможность персонализации;
- распределение value между поставщиком модели, приложением и владельцем workflow.

## PlantUML схема: AI value chain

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

rectangle "User Workflow\nreal task context" as W
rectangle "Proprietary Data\nhistory, domain, feedback" as D
rectangle "Model Layer\nreasoning, generation, tools" as M
rectangle "Execution\nagent, API, automation" as E
rectangle "Outcome\ncompleted work" as O
rectangle "Pricing\nseat, usage, credits, outcome" as P
rectangle "Moat\nworkflow + data + distribution" as Moat

W --> D
D --> M
M --> E
E --> O
O --> P
O --> D : feedback
W --> Moat
D --> Moat
P --> Moat : viable economics
@enduml
```

## Типы AI-бизнес-моделей
Из лекции:

- `AI SaaS / Copilot`;
- `AI Infrastructure`;
- `AI-enabled Services`;
- `AI Agents`;
- `AI Marketplace / Model Marketplace`;
- `Vertical AI`.

### AI SaaS / Copilot
Продукт помогает человеку выполнить задачу быстрее или качественнее. Риск: если это просто UI поверх модели, defensibility слабая.

### AI Infrastructure
Компания продает слой, на котором другие строят AI-продукты: модели, inference, orchestration, observability, data tooling, evaluation.

### AI-enabled Services
Сервисная компания использует AI для изменения себестоимости услуги. Важный вопрос: экономия реально переходит в margin или в снижение цены из-за конкуренции.

### AI Agents
Agent не просто помогает, а выполняет задачу. Переход из лекции:

`recommendation -> generation -> execution -> autonomy`

Новая логика монетизации: платеж за выполненную работу или outcome.

### AI Marketplace / Model Marketplace
Платформа связывает спрос на AI-возможности и supply моделей, агентов, инструментов или workflow-компонентов.

### Vertical AI
AI для конкретной профессии или отрасли. Примеры из лекции:

- legal AI;
- medical AI;
- sales AI;
- developer tools;
- finance operations;
- customer support.

Vertical AI устойчивее generic AI, потому что глубже встроен в профессиональный workflow и решает конкретную дорогую задачу.

## Инсайты из расшифровок: когда AI действительно работает
AI быстрее всего дает эффект там, где задача:

- повторяемая;
- предсказуемая;
- имеет понятные правила;
- опирается на доступную базу знаний;
- имеет измеримый outcome;
- допускает проверку результата;
- не несет катастрофической цены ошибки.

Поэтому поддержка, модерация, routing, summary, отчеты, review analysis, demand forecasting и seller operations часто подходят лучше, чем "универсальный умный чат".

Сложная аналитика и стратегия не исчезают. AI может ускорить расчеты, подсказать направления и собрать черновик, но выводы требуют human judgment, проверки данных и контекста.

## PlantUML схема: agentic workflow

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
skinparam diamond {
  BackgroundColor #FFF7ED
  BorderColor #9A3412
}

rectangle "User goal /\nbusiness task" as G
rectangle "Context\nprofile, docs, history" as C
rectangle "Planner\nbreak task into steps" as P
rectangle "Tools\nAPI, DB, RAG, browser" as T
rectangle "Action\nexecute step" as A
rectangle "Observation\nresult + logs" as O
diamond "Good enough /\nsafe?" as Q
rectangle "Human review /\nescalation" as H
rectangle "Outcome\ncompleted work" as R
rectangle "Memory /\nfeedback loop" as M

G --> C
C --> P
P --> T
T --> A
A --> O
O --> Q
Q --> R : yes
Q --> H : risk
Q --> P : no
R --> M
M --> C
@enduml
```

## Где AI встраивать в платформу
Из семинара: AI не обязан быть chatbot на фронте. Часто сильнее работают скрытые слои:

- поиск и ranking;
- рекомендательные системы;
- summary отзывов;
- обогащение карточек;
- прогноз спроса;
- распределение supply по регионам;
- fraud / spam detection;
- support triage;
- operator copilot;
- monitoring отказов;
- обработка отчетов;
- checkout assistance.

Пример из семинара: AI-помощник подбора мероприятий в A/B тесте не дал прироста conversion. Вывод: красивый AI interface не равен бизнес-эффекту.

Другой пример: AI в seller operations на маркетплейсах помог автоматизировать отчеты и распределение товаров, экономя деньги и время. Вывод: backend AI может быть сильнее публичной AI-фичи.

## AI cost formula
Для AI-продукта нужно считать не только revenue, но и cost per task:

`AI margin per task = revenue per task - inference - retrieval - tools - QA - escalation - infra amortization`

Где ломается экономика:

- активные пользователи в подписке сжигают больше inference, чем оплачивают;
- лимиты защищают маржу, но повышают churn;
- usage-based честнее по себестоимости, но хуже для прогнозируемости и adoption;
- бесплатные AI-запросы в freemium могут создавать убытки с первого дня;
- human escalation возвращает часть затрат, которые AI должен был снять.

## Как измерять эффект AI
Нельзя называть A/B тестом сравнение "до и после". A/B тест - это одновременный control и treatment.

Если AI-функция включается части пользователей:

- зафиксируй exposure;
- сравни treatment и control в одном временном окне;
- смотри primary metric и guardrails;
- отдельно считай cost per active AI user.

Если A/B невозможен:

- используй cohort analysis;
- помечай дату внедрения и exposure;
- смотри leading indicators: task success, CSAT, latency, repeat usage, complaint rate;
- не делай вывод по LTV раньше, чем созреет когорта.

## Как AI-компании зарабатывают
Слои монетизации AI:

- subscription;
- usage-based pricing;
- API / infrastructure;
- seat-based SaaS;
- outcome-based pricing;
- services + automation;
- marketplace commission.

AI-монетизация зависит от того, что продает компания:

- доступ;
- использование;
- результат;
- инфраструктуру;
- снижение затрат;
- повышение output.

## Почему AI SaaS не равен классическому SaaS
Классический SaaS:

- низкий marginal cost;
- высокая gross margin;
- стоимость почти не растет по мере использования.

AI SaaS:

- inference cost растет по мере использования;
- активный пользователь стоит дороже;
- маржинальность может ухудшаться при росте;
- персонализация и качество могут требовать дорогого data/context layer.

Вывод: AI-продукт может выглядеть как SaaS в интерфейсе, но иметь другую экономику в P&L.

## Где возникает настоящий moat
Лекция подчеркивает: AI moat не равен просто модели.

Настоящие источники защиты:

- proprietary data;
- workflow ownership;
- distribution;
- switching costs;
- integrations;
- trust / brand;
- ecosystem;
- compliance и domain constraints;
- feedback loop от выполненных задач.

Thin wrapper над чужой моделью легко копируется. Workflow AI, который встроен в критический процесс и накапливает уникальные данные, защищается лучше.

## Data network effects
AI data network effect:

`users -> usage -> data -> better output -> more users`

Но это работает только если данные:

- уникальны;
- улучшают качество;
- накапливаются внутри workflow;
- недоступны конкурентам;
- реально влияют на outcome.

Если данные не создают улучшение продукта, это не data moat, а просто telemetry.

## Почему многие AI-стартапы не выживут
Типовые причины провала из лекции:

- wrapper risk;
- no distribution;
- weak retention;
- high inference cost;
- no workflow integration;
- no proprietary data;
- unclear willingness to pay.

AI-демо создать легко. AI-бизнес возникает там, где есть retention, workflow integration и понятная готовность платить.

## Когда AI меняет unit economics
AI создает экономический эффект, если снижает:

- стоимость операции;
- время до решения задачи;
- количество людей на успешную операцию;
- затраты на контроль качества;
- затраты на персонализацию.

Или повышает output без пропорционального роста затрат.

Ключевой вопрос для product manager: AI улучшает demo или меняет unit economics?

## Устойчивые и уязвимые модели
### Более устойчивые
- workflow AI;
- vertical AI;
- AI infrastructure;
- AI + human services;
- outcome-based agents;
- ecosystem AI.

### Более уязвимые
- thin wrappers;
- generic copilots;
- low-retention tools;
- "AI for everything";
- продукты без proprietary data;
- продукты без distribution.

## Практическая диагностика AI-модели
Проверь:

1. В какой workflow встроен AI?
2. Кто платит: пользователь, команда, предприятие, разработчик, платформа?
3. За что платят: доступ, usage, seat, API, outcome?
4. Есть ли proprietary data?
5. Растет ли inference cost быстрее выручки?
6. Что будет, если базовая модель подешевеет и станет доступна всем?
7. Есть ли retention после первого wow-effect?
8. Улучшает ли продукт output или только создает красивую демонстрацию?

## Короткое правило
AI-business не равен AI-feature. Побеждают не те, кто добавил AI, а те, кто перестроил workflow и unit economics вокруг AI.

## Связанные заметки
- [[85 ЦБМ - Цифровая экономика, данные и value network]]
- [[90 ЦБМ - Монетизация цифровых продуктов и revenue mechanics]]
- [[91 ЦБМ - Провалы цифровых бизнес-моделей и диагностика слабых мест]]
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/04 Deep Learning/09.4 GenAI, LLM, RAG, prompt engineering и fine-tuning|GenAI, LLM, RAG]]
- [[65 Практикум по цифровым бизнес-моделям]]
- [[66 Семинар 4 - AI-агенты и внедрение AI в бизнес-модель]]
- [[92 ЦБМ - Расшифровки курса, кейсы и экзаменационные акценты]]
