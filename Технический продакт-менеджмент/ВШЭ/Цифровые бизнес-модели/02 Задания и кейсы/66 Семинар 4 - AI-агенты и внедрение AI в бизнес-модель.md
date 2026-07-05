---
title: "66 Семинар 4 - AI-агенты и внедрение AI в бизнес-модель"
kind: "practice"
module: "Практика"
domain: "product-analytics"
learning_stage: "practice"
pm_value: "high"
status: "working"
source_origin: "HSE iSpring + transcript"
source_unit: "Цифровые бизнес-модели"
source_docs:
  - "семинар 4 AI агенты aI.pdf"
  - "2026-06-03__Цифровые бизнес-модели__семинар__AI-агенты.txt"
depends_on:
  - "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/01 Концепты/89 ЦБМ - AI-бизнес-модели, workflow, inference cost и outcome economics"
  - "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/01 Концепты/90 ЦБМ - Монетизация цифровых продуктов и revenue mechanics"
related:
  - "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/02 Практика/65 Практикум по цифровым бизнес-моделям"
  - "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/00 Навигация/92 ЦБМ - Расшифровки курса, кейсы и экзаменационные акценты"
tags:
  - technical-product-management
  - product-analytics
  - digital-business-models
  - ai-business-models
  - ai-agents
  - practice
  - review
  - review/product-analytics
study_read: false
study_practiced: false
study_repeated: false
review_group: "Цифровые бизнес-модели"
review_interval_days: 0
completion_state_auto: "not-started"
---

# 66 Семинар 4 - AI-агенты и внедрение AI в бизнес-модель

> [!summary]
> Семинар 4 учит не "добавлять AI", а считать, куда AI реально встраивается: в cost structure, matching, retention, monetization, workflow, support, logistics, data loop или moat. Главная проверка: AI увеличивает value, снижает cost per task или просто добавляет дорогую модную прослойку.

## Что нужно вынести
- AI может быть самостоятельным продуктом, внутренним workflow layer или скрытой системой улучшения matching, рекомендаций, логистики и контроля качества.
- Подписка конфликтует с AI, когда тяжелые пользователи потребляют больше inference, чем оплачивают.
- Usage-based честнее по cost-to-serve, но хуже для прогнозирования выручки, adoption и retention.
- Network effects усиливаются не фактом AI, а улучшением взаимодействий: search, recommendations, trust, fraud detection, supply allocation, review summaries, routing.
- AI moat строится не на модели, а на proprietary data, workflow, привычке, дистрибуции, бренде, интеграциях и feedback loop.

## PlantUML: решение о внедрении AI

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

rectangle "Product / platform\ncurrent workflow" as W
diamond "What is AI for?" as Q
rectangle "New user value\nbetter task outcome" as V
rectangle "Internal cost reduction\ncheaper operations" as C
rectangle "AI for AI\nno clear value" as N
rectangle "Add-on / credits /\nusage / outcome pricing" as P1
rectangle "Keep price or lower price;\nmargin improves" as P2
rectangle "Do not ship\nor keep as experiment" as Stop
rectangle "Measure: A/B, cohorts,\nunit economics, UX guardrails" as M

W --> Q
Q --> V
Q --> C
Q --> N
V --> P1
C --> P2
N --> Stop
P1 --> M
P2 --> M
Stop --> M
@enduml
```

## Ответы на вопросы из PDF

### 1. Как AI меняет переменные и постоянные затраты цифрового продукта?
AI обычно снижает часть постоянных затрат, если заменяет или ускоряет повторяемый труд: support triage, обработку отчетов, модерацию, подготовку карточек, аналитику, routing, генерацию контента, внутренний мониторинг.

Но AI повышает переменные затраты:

- inference / API calls;
- RAG retrieval и хранение контекста;
- tool execution;
- модерация и guardrails;
- human escalation;
- повторные запросы из-за ошибок;
- latency и инфраструктурная нагрузка.

Ключевая формула:

`AI margin per task = revenue per task - inference - retrieval - tools - QA - escalation - infra amortization`

Если AI снижает зарплатный cost, но добавляет дорогой token cost и контроль качества, экономический эффект нужно считать по задаче, а не по "наличию AI".

### 2. Какие риски возникают при subscription vs usage-based монетизации?
Subscription:

- heavy users потребляют больше inference, чем оплачивают;
- лимиты защищают маржу, но повышают churn;
- fixed price делает cost-to-serve непредсказуемым;
- fair-use политика может ухудшить доверие;
- пользователи сравнивают лимиты между продуктами и мигрируют.

Usage-based:

- выручка ближе к себестоимости, но пользователю сложнее прогнозировать счет;
- возможен bill shock и снижение adoption;
- продукту сложнее обещать простую ценность;
- пользователи могут экономить запросы и не формировать привычку;
- revenue становится волатильнее.

Практический вариант для AI: base subscription + included credits + usage overage + enterprise limits + outcome-based pricing для задач с понятной ценностью.

### 3. Может ли AI усилить network effects?
Да, если AI улучшает взаимодействие сторон платформы. Но AI не создает network effects автоматически.

AI усиливает network effects через:

- рекомендации и ranking;
- более точный search и matching;
- summary отзывов и повышение trust;
- fraud / spam detection;
- прогноз спроса по регионам;
- распределение supply;
- персонализацию карточек и выдачи;
- снижение friction в каталоге, карточке и checkout.

Важное различие: liquidity - вероятность успешной транзакции, а network effect - рост ценности для одних участников за счет действий других. AI может улучшать liquidity, а через нее поддерживать network effects, но это разные вещи.

### 4. Как меняются loyalty и retention при внедрении AI?
Retention растет, если AI:

- экономит время пользователя;
- повышает task success;
- делает продукт персональнее;
- накапливает пользовательский контекст;
- встраивается в привычку;
- снижает effort в повторяемом сценарии;
- улучшает надежность сервиса.

Retention падает, если AI:

- галлюцинирует;
- дает неподходящие ответы;
- замедляет продукт;
- усложняет интерфейс;
- не передает пользователя человеку;
- ухудшает trust;
- решает не ту задачу.

Правило: AI повышает loyalty только через рост ценности или снижение effort. "AI ради AI" retention не создает.

### 5. Какие функции легко копируются через AI?
Легко копируются:

- thin wrappers над API модели;
- generic chatbots;
- базовая генерация текста и изображений;
- простые summaries;
- простая аналитика без proprietary data;
- прямые API-интеграции без workflow;
- персонализация на общедоступных или поверхностных данных.

Сложнее копируются:

- proprietary data;
- глубокая интеграция в workflow;
- исторический пользовательский контекст;
- brand и trust;
- distribution;
- операционные процессы;
- ecosystem entry points;
- compliance и domain expertise.

### 6. Где строить moat: данные, экосистема, привычка, дистрибуция?
Moat строится там, где конкурент не может быстро воспроизвести источник ценности:

| Источник moat | Что защищает |
| --- | --- |
| Proprietary data | Лучшее качество output и matching |
| Workflow ownership | Пользователь решает задачу внутри продукта, а не в generic tool |
| Habit | Пользователь возвращается автоматически |
| Distribution | Продукт уже находится в рабочем контуре пользователя |
| Brand / trust | Пользователь доверяет ответам и действиям |
| Ecosystem | AI связан с ID, payments, data, services, subscription |
| Integrations | Смена продукта требует перенастройки процессов |
| Feedback loop | Каждая выполненная задача улучшает следующую |

Модель без данных, дистрибуции и workflow чаще всего превращается в commodity.

### 7. Если добавляете AI в платформу, нужно ли менять monetization?
Зависит от причины внедрения.

| Сценарий | Решение по монетизации |
| --- | --- |
| AI дает новую пользовательскую ценность | Можно вводить add-on, tier, credits, usage-based или outcome pricing |
| AI снижает внутренние затраты | Не обязательно повышать цену; можно оставить цену и увеличить маржу или снизить цену для роста |
| AI компенсирует дорогой ручной процесс | Сравнить cost per task человека и AI с учетом QA и escalation |
| AI не дает измеримого эффекта | Не монетизировать и не масштабировать |
| AI повышает value, но имеет высокий variable cost | Делать лимиты, credits, usage overage и guardrails |

Сначала задается вопрос "зачем?", потом "куда встраиваем?", потом "как это менять в pricing?".

### 8. Как измерить влияние AI на LTV, CAC и retention?
Не путать A/B тест с "до и после".

Правильный A/B test:

- одновременно есть control и treatment;
- часть пользователей видит AI-функцию, часть нет;
- сравниваются метрики в одном временном окне;
- сезонность и внешние факторы действуют на обе группы.

Если A/B тест дорогой или невозможен:

- использовать cohort analysis;
- сравнивать когорты до и после запуска;
- обязательно размечать exposure к AI-функции;
- смотреть leading indicators до полного LTV.

Метрики:

| Область | Что смотреть |
| --- | --- |
| LTV | retention, repeat usage, paid conversion, expansion, ARPU, gross margin |
| CAC | conversion from acquisition channel, referral rate, paid CAC, activation after acquisition |
| Retention | D7/D30, cohort retention, frequency, habit loop, task success |
| UX | latency, CSAT, NPS, complaint rate, human escalation |
| Economics | cost per task, token cost per active user, support cost, margin per task |

CAC может измениться, если AI повышает conversion в acquisition funnel, усиливает virality, снижает onboarding friction или улучшает SEO/контент. Если AI работает только внутри retention-сценария, CAC может почти не измениться.

### 9. Какие риски для пользовательского опыта могут возникнуть?
Основные UX-риски:

- hallucinations;
- неточный или опасный совет;
- отсутствие fact-checking;
- неэтичный или оскорбительный output;
- утечка или неправильное использование данных;
- ограниченное context window;
- потеря контекста в длинных задачах;
- невозможность передать на человека;
- latency;
- усложнение интерфейса;
- деградация доверия;
- SEO и performance-проблемы из-за медленного ответа.

Guardrails:

- явная зона ответственности AI;
- human-in-the-loop для дорогих решений;
- confidence thresholds;
- escalation rules;
- logging и review;
- latency budget;
- content safety;
- red-teaming;
- fallback без AI.

### 10. Какая модель интеграции AI устойчивее: freemium, подписка или marketplace?
Нет универсального ответа. Устойчивость зависит от value, variable cost и источника moat.

| Модель | Когда подходит | Главный риск |
| --- | --- | --- |
| Freemium | Бесплатное использование дешево или создает data / network / distribution | Free users сжигают inference cost |
| Subscription | Cost-to-serve предсказуем, usage ограничен, value регулярная | Heavy users ухудшают gross margin |
| Usage-based | Себестоимость прямо зависит от объема использования | Плохая предсказуемость счета и retention |
| Marketplace | Есть много агентов, моделей, tools или workflow-компонентов | Нужны trust, liquidity и governance |
| Outcome-based | Результат задачи измерим и ценен | Сложно атрибутировать outcome и управлять риском |

Для AI-агентов чаще всего устойчив гибрид: подписка за доступ + credits/usage за интенсивность + outcome fee для задач с измеримым результатом.

## Практика 1. AI insertion map
Выбери продукт: `Ozon`, `Wildberries`, `Яндекс Маркет`, `Авито`, `ChatGPT`, `Notion AI`, `GitHub Copilot`, `Сбер`, `Яндекс Плюс`, рабочий продукт.

Заполни:

| Вопрос | Ответ |
| --- | --- |
| Где в workflow появляется AI? |  |
| Это frontend AI или hidden AI? |  |
| Что AI улучшает: cost, revenue, retention, matching, support, risk? |  |
| Какая задача повторяемая и предсказуемая? |  |
| Какие данные нужны? |  |
| Какой cost-to-serve на активного пользователя? |  |
| Что будет fallback без AI? |  |
| Что надо логировать для оценки эффекта? |  |

## Практика 2. Monetization decision

| Ситуация | Что делать |
| --- | --- |
| AI улучшил matching и conversion | Рассмотреть paid add-on или higher tier, но проверить A/B uplift |
| AI сократил support cost | Не повышать цену автоматически, сначала зафиксировать margin gain |
| AI добавил дорогую генерацию | Ввести credits, usage limit или overage |
| AI не улучшил метрики | Не масштабировать |
| AI повысил retention, но снизил gross margin | Пересчитать тарифы и лимиты |

## Практика 3. Case readout из семинара
- `Cassiere AI cultural assistant`: AI-помощник подбора мероприятий был запущен в A/B тесте, но не дал прироста conversion. Вывод: AI в поиске и рекомендациях должен доказывать uplift, а не выглядеть умно.
- `Marketplace seller operations`: AI помог автоматизировать распределение товара по грузоместам, отчеты и недельные показатели, что сэкономило время и деньги на приемке. Вывод: backend / operations AI иногда ценнее frontend-чатбота.
- `Support AI`: AI лучше использовать как triage, суфлера или second line, а не как дорогую замену простого сценарного чат-бота для типовых вопросов.
- `Review summaries`: AI-summary отзывов повышает trust и снижает cognitive load, если честно агрегирует плюсы и минусы товара.
- `Enterprise AI / RAG`: summaries, RAG-пайплайны и корпоративные ассистенты требуют не только модели, но и стратегии внедрения, данных, governance и метрик успеха.

## Mastery checklist
- [ ] Могу объяснить, почему AI увеличивает variable cost.
- [ ] Могу отличить A/B test от before/after сравнения.
- [ ] Могу назвать 5 точек платформы, где AI может улучшить matching.
- [ ] Могу выбрать pricing model под AI-функцию.
- [ ] Могу объяснить, почему support AI не всегда окупается.
- [ ] Могу построить AI moat не вокруг модели, а вокруг workflow и данных.

## Связанные заметки
- [[65 Практикум по цифровым бизнес-моделям]]
- [[83 ВШЭ - Цифровые бизнес-модели: карта курса и соответствие notes]]
- [[89 ЦБМ - AI-бизнес-модели, workflow, inference cost и outcome economics]]
- [[90 ЦБМ - Монетизация цифровых продуктов и revenue mechanics]]
- [[91 ЦБМ - Провалы цифровых бизнес-моделей и диагностика слабых мест]]
- [[92 ЦБМ - Расшифровки курса, кейсы и экзаменационные акценты]]
