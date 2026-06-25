---
title: "90 ЦБМ - Монетизация цифровых продуктов и revenue mechanics"
kind: "concept"
module: "Цифровые бизнес-модели"
domain: "product-analytics"
learning_stage: "advanced"
pm_value: "high"
status: "working"
source_origin: "HSE iSpring"
source_unit: "Цифровые бизнес-модели"
source_docs:
  - "Лекция 7. Монетизация.pdf"
  - "HSE digital business models: lecture 7 raw capture"
depends_on:
  - "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/01 Концепты/87 ЦБМ - Маркетплейс экономика, GMV, take rate и liquidity"
  - "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/01 Концепты/88 ЦБМ - Подписочные модели, retention, churn и MRR"
related:
  - "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/01 Концепты/89 ЦБМ - AI-бизнес-модели, workflow, inference cost и outcome economics"
  - "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/01 Концепты/91 ЦБМ - Провалы цифровых бизнес-моделей и диагностика слабых мест"
tags:
  - technical-product-management
  - product-analytics
  - hse
  - digital-business-models
  - monetization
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

# 90 ЦБМ - Монетизация цифровых продуктов и revenue mechanics

> [!summary]
> Монетизация - это не "способ заработать", а система стимулов, которая должна усиливать продукт, retention, unit economics и network effects. Плохая монетизация может разрушить рост быстрее, чем отсутствие монетизации: ранний paywall, перегрузка рекламой, агрессивные комиссии и pricing без связи с value ломают пользовательское поведение.

## Где это в курсе
- Лекция 7: `Монетизация`.
- Опорный raw capture: [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/04 Источники/Capture Drafts/2026/06/material raw - презентации-лекция-7-монетизация|Лекция 7 raw capture]].
- Связанные блоки: [[87 ЦБМ - Маркетплейс экономика, GMV, take rate и liquidity]], [[88 ЦБМ - Подписочные модели, retention, churn и MRR]], [[89 ЦБМ - AI-бизнес-модели, workflow, inference cost и outcome economics]].

## Основная мысль
Разные модели монетизации создают разные стимулы и разные типы поведения пользователей.

Основные модели из лекции:

- подписка;
- реклама;
- комиссия;
- freemium;
- transaction fee;
- SaaS;
- usage-based;
- data monetization.

Монетизация должна отвечать на вопросы:

- кто платит;
- за что платит;
- как часто платит;
- что усиливает retention;
- где moat;
- как масштабируется revenue;
- как связана цена с полученной ценностью.

## PlantUML схема: monetization fit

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

rectangle "Core Value\nwhy user comes" as V
rectangle "Behavior\nhabit, transaction, attention, work" as B
rectangle "Pricing Unit\nseat, deal, usage, outcome" as P
rectangle "Revenue Model\nsubscription, ads, fee, usage" as R
rectangle "Unit Economics\nCAC, LTV, margin, payback" as U
rectangle "Product Health\nretention, UX, network effects" as H

V --> B
B --> P
P --> R
R --> U
R --> H
H --> V : should reinforce
U --> P : adjust pricing
@enduml
```

## Freemium
Freemium:

- бесплатная базовая ценность;
- платные premium-функции;
- рост через вирусность и низкий CAC.

Проблема: большинство пользователей никогда не платят.

Freemium работает только тогда, когда бесплатная аудитория:

- снижает CAC;
- усиливает network effects;
- создает supply, content, data или distribution;
- помогает платным пользователям получить больше value.

Если free users только создают cost-to-serve, модель становится дорогой.

## Подписочная модель
Подписка монетизирует:

- recurring revenue;
- предсказуемый cash flow;
- зависимость от retention.

Ключевые метрики:

- churn;
- retention;
- LTV;
- CAC;
- payback period.

Подписка монетизирует не продукт, а привычку пользователя. Поэтому paywall должен появляться после осознания value, а не до него.

## Рекламная модель
Реклама монетизирует:

- внимание;
- время пользователя;
- данные;
- intent.

Ключевые метрики:

- CPM;
- CPC;
- CTR;
- ARPU;
- engagement;
- advertiser ROI;
- ad load;
- retention impact.

Рекламная модель заставляет продукт конкурировать за внимание пользователя. Главный риск - ухудшение UX и retention ради краткосрочной выручки.

## Transaction fee и комиссия
Монетизация через:

- комиссию;
- fee per transaction;
- take rate.

Зависимость:

- liquidity;
- объем;
- network effects.

Комиссионная модель работает только при высокой liquidity платформы. Если сделки редкие, комиссия не спасает бизнес.

## Многослойная монетизация
Платформы часто зарабатывают:

- на комиссии;
- рекламе;
- подписке;
- финтехе;
- данных;
- сервисах для участников;
- fulfillment;
- API.

Самые сильные цифровые компании почти никогда не используют только одну модель монетизации.

Важно: новые слои должны усиливать core value. Если каждый слой забирает value у пользователя или supply, платформа разрушает собственную базу.

## Когда монетизация ломает продукт
Риски:

- слишком ранняя монетизация;
- ухудшение UX;
- paywall before value;
- агрессивная реклама;
- разрушение сетевых эффектов;
- повышение friction в ключевом сценарии;
- комиссия, которая мотивирует обход платформы;
- pricing, не связанный с outcome.

Главный тезис лекции: неправильная монетизация может уничтожить рост быстрее, чем отсутствие монетизации.

## AI и новая монетизация
AI меняет:

- структуру издержек;
- ценообразование;
- unit economics.

Модели:

- subscription;
- credits;
- usage-based;
- API monetization;
- outcome-based.

AI-сервисы все чаще монетизируют не доступ к продукту, а объем выполненной работы.

### Правило из расшифровок
Перед изменением цены нужно понять, зачем внедрен AI:

| Сценарий | Что делать с монетизацией |
| --- | --- |
| AI дает новую пользовательскую ценность | Можно вводить add-on, tier, credits, usage-based или outcome pricing |
| AI снижает внутренние затраты | Не обязательно повышать цену; можно сохранить цену и увеличить маржу или снизить цену для роста |
| AI добавлен "ради AI" | Не монетизировать и не масштабировать без доказанного эффекта |
| AI имеет высокий variable cost | Ввести лимиты, credits, overage и cost guardrails |
| AI заменяет ручной труд | Сравнить cost per task человека и AI с учетом QA и escalation |

Subscription для AI удобна пользователю, но опасна для маржи: heavy users потребляют больше inference, чем оплачивают. Usage-based ближе к себестоимости, но повышает friction и делает счет менее предсказуемым.

## Unit economics монетизации
Ключевые вопросы:

- `CAC < LTV?`
- Как быстро окупается пользователь?
- Что влияет на retention?
- Есть ли network effects?
- Как меняется gross margin при росте usage?
- Кто несет variable cost?
- Можно ли поднять price без разрушения behavior?

Хорошая монетизация усиливает unit economics. Плохая - ускоряет убытки.

## Финальный фреймворк
Проверяем:

- кто платит;
- за что платит;
- как часто;
- что усиливает retention;
- где moat;
- как масштабируется revenue.

Монетизация - система стимулов, которая должна усиливать продукт, а не конфликтовать с ним.

## Практическая диагностика
Для любого продукта заполни:

| Вопрос | Ответ |
| --- | --- |
| Core value | Что пользователь получает? |
| Paying customer | Кто реально платит? |
| Pricing unit | За какую единицу платят? |
| Revenue model | Подписка, fee, ads, usage, data, outcome? |
| Retention link | Почему пользователь вернется? |
| Unit economics | LTV, CAC, margin, payback |
| Moat | Что защищает модель? |
| Risk | Как монетизация может сломать value? |

## Связанные заметки
- [[88 ЦБМ - Подписочные модели, retention, churn и MRR]]
- [[87 ЦБМ - Маркетплейс экономика, GMV, take rate и liquidity]]
- [[89 ЦБМ - AI-бизнес-модели, workflow, inference cost и outcome economics]]
- [[91 ЦБМ - Провалы цифровых бизнес-моделей и диагностика слабых мест]]
- [[65 Практикум по цифровым бизнес-моделям]]
