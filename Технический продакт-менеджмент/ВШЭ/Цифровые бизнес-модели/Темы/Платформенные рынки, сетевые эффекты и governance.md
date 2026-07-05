---
title: "86 ЦБМ - Платформенные рынки, сетевые эффекты и governance"
kind: "concept"
module: "Цифровые бизнес-модели"
domain: "product-analytics"
learning_stage: "core"
pm_value: "high"
status: "working"
source_origin: "HSE iSpring"
source_unit: "Цифровые бизнес-модели"
source_docs:
  - "Лекция 2. Платформенные рынки.pdf"
  - "HSE digital business models: lecture 2 raw capture"
depends_on:
  - "Технический продакт-менеджмент/ВШЭ/Цифровые бизнес-модели/Темы/85 ЦБМ - Цифровая экономика, данные и value network"
related:
  - "Технический продакт-менеджмент/ВШЭ/Цифровые бизнес-модели/Темы/87 ЦБМ - Маркетплейс экономика, GMV, take rate и liquidity"
  - "Технический продакт-менеджмент/ВШЭ/Цифровые бизнес-модели/Темы/91 ЦБМ - Провалы цифровых бизнес-моделей и диагностика слабых мест"
tags:
  - technical-product-management
  - product-analytics
  - hse
  - digital-business-models
  - platform
  - network-effects
  - governance
  - review
  - review/product-analytics
study_read: false
study_practiced: false
study_repeated: false
review_group: "Цифровые бизнес-модели"
review_interval_days: 0
completion_state_auto: "not-started"
---

# 86 ЦБМ - Платформенные рынки, сетевые эффекты и governance

> [!summary]
> Платформа - это экономика взаимодействий. Она не просто продает продукт, а создает инфраструктуру, где участники совершают транзакции: товарами, услугами, временем, вниманием, данными или работой. Сила платформы появляется, когда liquidity, сетевые эффекты, governance и control points усиливают друг друга.

## Где это в курсе
- Лекция 2: `Платформенные рынки и сетевые эффекты`.
- Опорный raw capture: [[Технический продакт-менеджмент/ВШЭ/Цифровые бизнес-модели/Источники/Capture Drafts/2026/05/material raw - презентации-лекция-2-платформенные-рынки|Лекция 2 raw capture]].
- Предыдущий слой: [[85 ЦБМ - Цифровая экономика, данные и value network]].

## Платформа как экономика взаимодействий
Платформа соединяет стороны рынка через общие правила и инфраструктуру. Она может обслуживать разные типы транзакций:

- товары;
- услуги;
- время и внимание;
- контент;
- труд;
- данные;
- API и вычислительные ресурсы.

Ключевое отличие от обычного бизнеса: ценность создается не только компанией, но и участниками системы.

## PlantUML схема: platform flywheel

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

rectangle "Supply\nsellers, creators, drivers" as S
rectangle "Demand\nbuyers, viewers, riders" as D
rectangle "Platform\nrules, search, trust, payments" as P
rectangle "Liquidity\nsuccessful transactions" as L
rectangle "Network Effects\nmore useful network" as N
rectangle "Dominance\nwinner-take-most pressure" as W
rectangle "Governance\nfees, bonuses, ranking, penalties" as G

S --> P
D --> P
P --> L
L --> N
N --> S : attracts better supply
N --> D : attracts demand
N --> W
G --> P : shapes behavior
P --> G : observes market
@enduml
```

## Multi-layer business model
Платформа редко зарабатывает только на одной комиссии. В лекции выделяется многослойная логика:

| Layer | Что монетизируется | Пример продуктового решения |
| --- | --- | --- |
| Transaction layer | успешная сделка | комиссия, take rate, fee per transaction |
| Attention layer | внимание и намерение пользователя | реклама, sponsored placement, retail media |
| Service layer | инструменты для участников | SaaS для продавцов, аналитика, продвижение |
| Logistics / fulfillment layer | исполнение сделки | доставка, склад, сервисная операция |
| Financial layer | денежный поток и риск | платежи, кредит, BNPL, факторинг |

Сильная платформа на зрелой стадии часто становится не одним продуктом, а системой P&L-слоев.

## Cross-side effects
Cross-side effect - это ситуация, когда изменение одной стороны рынка влияет на ценность другой стороны.

Типовая положительная цепочка:

- больше supply -> выше выбор -> растет demand;
- больше demand -> выше доход supply -> приходит новый supply;
- лучше matching -> больше успешных транзакций -> выше retention обеих сторон.

Типовая отрицательная цепочка:

- слишком много низкокачественного supply -> падает доверие demand;
- слишком много demand при слабом supply -> растет frustration и cancellation;
- агрессивная комиссия -> supply уходит в обход платформы;
- плохое ранжирование -> качественные участники не получают трафик.

## Liquidity как главная проверка платформы
Liquidity - вероятность успешной транзакции в разумное время и с приемлемым качеством. В ранней платформе это важнее красивых MAU.

Полезные метрики:

- `time to match`;
- `fill rate`;
- `search success rate`;
- `conversion to transaction`;
- `repeat transaction rate`;
- `supply utilization`;
- `cancellation / refund / fraud rate`;
- доля спроса, который нашел подходящее предложение.

Если liquidity низкая, платформа выглядит активной, но рынок внутри нее не работает.

## Dominance и winner-take-most
Лекция связывает dominance с цепочкой:

`liquidity -> network effects -> scaling -> dominance`

Winner-take-most возникает, когда:

- сильные network effects усиливают лидера;
- высокая liquidity притягивает новых участников;
- switching costs удерживают участников;
- рынок не выдерживает много параллельных платформ одинакового назначения;
- пользователи хотят быть там, где выше вероятность успешной сделки.

Важно: dominance не является следствием только бренда. Это результат самоподкрепляющейся системы.

## Стратегии запуска платформы
Проблема платформы: каждая сторона ждет другую. Это `chicken-and-egg problem`.

Рабочие стратегии запуска:

- сфокусироваться на одной стороне, которая создает начальную ценность;
- субсидировать одну сторону рынка;
- запустить узкую географию, категорию или сегмент;
- получить эксклюзивный supply;
- сделать seeding предложения вручную;
- сначала создать single-player value, потом включить marketplace dynamics;
- использовать concierge mode, пока liquidity не появилась.

Запуск "сразу для всех" обычно размазывает liquidity и делает платформу пустой.

## Control points
Control point - место, где платформа управляет доступом, распределением и извлечением value.

Типовые точки контроля:

- identity;
- reputation;
- search;
- ranking;
- recommendations;
- pricing rules;
- payments;
- dispute resolution;
- moderation;
- transaction data;
- API access;
- supply admission rules.

Продуктово это означает: чтобы защищать модель, нужно владеть не только интерфейсом, но и правилами, данными и распределением внимания.

## Incentives and governance
Платформа управляет поведением через:

- комиссии;
- бонусы;
- субсидии;
- штрафы;
- ограничения доступа;
- ранжирование;
- правила качества;
- trust and safety.

Governance нужен не для "контроля ради контроля", а чтобы удерживать рынок здоровым. Если governance слабый, платформа деградирует: растет fraud, ухудшается supply, падает доверие и хорошие участники уходят.

## Почему платформы умирают
Из лекции:

- `Юла`: не сформировались сильные network effects;
- `Quibi`: не появился engagement loop;
- `Clubhouse`: не было устойчивой повторяемой ценности;
- `Delivery Club`: проигрыш экосистемной логике.

Общий вывод: платформа умирает не просто из-за слабого бренда. Она ломается, если нет работающей системы взаимодействий, ликвидности и повторяемого поведения.

## Инсайты из расшифровок
- Liquidity и network effects связаны, но не равны. Liquidity отвечает на вопрос "может ли пользователь совершить успешную транзакцию?", а network effect - "растет ли ценность для участников при росте других участников?".
- Новый игрок может атаковать сильную платформу только через конкретный wedge: категорию, регион, сегмент, UX, логистику, цену, supply или уникальное предложение. "Сделаем такой же маркетплейс" почти всегда поздно.
- Switching costs бывают не только финансовыми. Профиль, отзывы, сохраненные адреса, история покупок, привычный UX, доверие и быстрый checkout удерживают не хуже скидки.
- Субсидии и incentives полезны на запуске, но они не заменяют liquidity. Если после субсидий нет повторяемых сделок, платформа покупает активность, а не строит рынок.
- Dominance можно оспаривать по категориям: Ozon и Wildberries могут иметь разную силу в разных товарных вертикалях. Поэтому платформу надо анализировать не только целиком, но и по локальным рынкам.

## Для экзамена и практики
### Короткое определение
Платформа - это инфраструктура взаимодействий, где разные стороны рынка совершают транзакции через правила, данные, доверие и инструменты платформы.

### Обязательные понятия
- multi-sided market;
- cross-side effects;
- liquidity;
- network effects;
- winner-take-most;
- control points;
- governance;
- chicken-and-egg problem;
- transaction, attention, service, financial layers.

### Диагностический вопрос
Если у продукта много пользователей, но мало успешных транзакций, это еще не сильная платформа. Надо проверить liquidity, качество supply, matching, trust и repeat behavior.

## Promoted from text-bearing Capture: platform seminar cases

Источники:
- [[Технический продакт-менеджмент/ВШЭ/Цифровые бизнес-модели/Источники/Capture Drafts/2026/04/2026-04-08 - HSE - Цифровые бизнес-модели - Записи семинаров - Семинар 1. Гр 1 - f288eb11e596|Семинар 1 - платформы, Ozon/WB, динамическое ценообразование]]
- [[Технический продакт-менеджмент/ВШЭ/Цифровые бизнес-модели/Источники/Capture Drafts/2026/04/2026-04-29 - HSE - Цифровые бизнес-модели - Записи семинаров - Семинар Гр.1 - 55310bc891ec|Семинар 2 - marketplace vs subscription]]

### Ozon/Wildberries clone test

Если завтра появится копия Ozon/Wildberries с лучшим UX, меньшей комиссией и быстрой доставкой, она не победит зрелый marketplace быстро и "в лоб". У лидера сила не только в интерфейсе, а в накопленной системе:
- логистика, склады, ПВЗ и операционные процессы;
- seller base, отзывы, история сделок и привычный checkout;
- локальная liquidity по категориям, регионам и сценариям;
- multilayer monetization: комиссия, реклама, логистика, финсервисы, seller tools;
- trust, dispute resolution и governance.

Новый игрок может атаковать через wedge: отдельную категорию, регион, сегмент, уникальный supply, более выгодную экономику для одной стороны или радикально лучший сценарий. Просто "такой же marketplace, но симпатичнее" обычно не решает cold-start liquidity и switching costs.

### Dynamic pricing как governance mechanism

Кейс Яндекс Такси: убрать динамическое ценообразование означает не просто "сделать пользователям стабильную цену". Это ломает механизм координации supply и demand.

Когда спрос высокий, повышенная цена:
- сдерживает часть demand;
- мотивирует водителей выйти на линию;
- перераспределяет supply туда, где ценность выше;
- снижает вероятность долгого ожидания и отмен.

Если dynamic pricing убрать, сначала падает мотивация supply: водители не выходят в пиковые моменты или уходят в альтернативные занятости. Затем ломается passenger experience: растут ожидание, отмены и ненадежность. Итог: liquidity ухудшается с обеих сторон. Для платформы pricing rule - это часть governance, а не только монетизация.

## Связанные заметки
- [[85 ЦБМ - Цифровая экономика, данные и value network]]
- [[87 ЦБМ - Маркетплейс экономика, GMV, take rate и liquidity]]
- [[84 ВШЭ - Экосистемные стратегии компаний]]
- [[90 ЦБМ - Монетизация цифровых продуктов и revenue mechanics]]
- [[91 ЦБМ - Провалы цифровых бизнес-моделей и диагностика слабых мест]]
