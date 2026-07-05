---
title: 05.2 Phase A - Architecture Vision
kind: phase
module: TOGAF ADM
domain: enterprise-architecture
learning_stage: core
pm_value: high
source_pages: '17'
depends_on:
- 05.1 Preliminary - инициация архитектурной работы
- 02 Архитектура предприятия - базовые понятия
tags:
- technical-product-management
- enterprise-architecture
- togaf
- adm
- review
- review/enterprise-architecture
- review/concepts
study_read: false
study_practiced: false
review_group: TOGAF ADM
review_interval_days: 0
completion_state_auto: not-started
---

# 05.2 Phase A - Architecture Vision

> [!summary]
> Phase A формирует архитектурное видение: зачем меняемся, для кого, с какой ценностью, в каких границах и с какими KPI. Это фаза, где архитектура переводит размытое “надо что-то улучшить” в осмысленное и измеримое направление трансформации.

## Главный вопрос фазы
Почему изменение нужно бизнесу и каким выглядит целевое направление на верхнем уровне?

## Зачем эта фаза критична
Если Phase A сделана слабо, все последующие архитектурные фазы начинают отвечать не на тот вопрос.

Типовые симптомы плохой Phase A:
- обсуждают решение, не договорившись о problem statement;
- в scope смешаны стратегическая трансформация и локальный feature request;
- KPI либо не измеримы, либо не связаны с ценностью;
- stakeholders не выровнены и потом саботируют change на поздних этапах.

Phase A нужна, чтобы:
- определить business rationale;
- сузить scope;
- зафиксировать value proposition;
- понять constraints и readiness;
- согласовать, ради чего вообще будет вестись архитектурная работа.

## Что реально происходит на фазе
### 1. Идентификация драйверов и проблем
Нужно отделить:
- симптомы;
- корневую проблему;
- стратегический драйвер;
- обязательные внешние ограничения.

Примеры драйверов:
- рост бизнеса упёрся в legacy landscape;
- time-to-market слишком медленный;
- дублирование данных мешает продуктовой аналитике;
- compliance требует иного уровня traceability и security.

### 2. Карта стейкхолдеров
Phase A всегда про людей и интересы:
- кто sponsor;
- кто owner результата;
- кто даёт budget;
- кто пострадает от изменения;
- кто блокирует без своей поддержки.

Для техпродакта это особенно важно, потому что многие “архитектурные риски” на практике оказываются stakeholder-risks:
- разные KPI у бизнеса и платформенной команды;
- конфликт между short-term delivery pressure и long-term architecture quality;
- зависимость от внешней функции вроде security, infra, legal, procurement.

### 3. Формирование high-level target state
Architecture Vision — это не детальный design, а ответ на вопрос:
- каким должно стать предприятие, capability или value stream после изменений.

Здесь важно описать:
- target business outcome;
- scope and boundaries;
- high-level capabilities;
- expected value;
- principles and assumptions;
- high-level risks.

### 4. Формирование value proposition
Архитектурное видение без ценности не имеет смысла.

Нужно ответить:
- что выиграет бизнес;
- что выиграют пользователи;
- что выиграет delivery/operations;
- какой долг или ограничение будет снят;
- какой cost of delay, если ничего не делать.

### 5. KPI и success criteria
На этом шаге видение должно стать измеримым.

Примеры:
- сократить time-to-market с 8 недель до 3;
- снизить число ручных reconciliation операций;
- уменьшить стоимость интеграции новых партнёров;
- повысить доступность критического канала;
- убрать дубли master-данных клиента.

KPI должны быть:
- измеримыми;
- связанными с ценностью;
- не путать output и outcome.

## Какие артефакты реально важны
### Architecture Vision
Краткое и связное описание:
- почему change нужен;
- что меняется;
- какие ценности и ограничения;
- какая high-level целевая картина.

### Statement of Architecture Work
Это рамка самой архитектурной работы:
- scope;
- stakeholders;
- deliverables;
- assumptions;
- constraints;
- governance expectations.

### High-level stakeholder map
Нужна не ради формальности, а чтобы later-phase decisions не ломались об организационную реальность.

### Initial risk register
Полезно уже в Phase A фиксировать:
- организационные риски;
- data/integration risks;
- platform constraints;
- migration and adoption risks.

## Основные выходы
- Architecture Vision.
- Statement of Architecture Work.
- Карта стейкхолдеров, KPI и реестр рисков трансформации.

## На что должен смотреть техпродакт
- Согласовать problem statement и measurable outcome до обсуждения solution design.
- Проверить, что ограничения и риски отражены явно, а не всплывут позже в delivery.
- Убедиться, что scope не смешивает стратегическое видение и локальные реализации.
- Развести user value, business value и platform value, чтобы потом не потерять один из слоёв в roadmap.
- Проверить, что vision не обещает больше, чем организация реально может переварить по зрелости, бюджету и change capacity.

## Как Phase A выглядит в реальной инициативе
Представь, что компания хочет сделать “единую цифровую платформу клиента”.

Без Phase A это может звучать красиво, но бессодержательно.

На хорошей Phase A нужно разложить:
- какие customer journeys сейчас разорваны;
- какие системы создают фрагментацию;
- какие каналы наиболее критичны;
- какова business value единого профиля клиента;
- какие команды и системы будут затронуты;
- какие KPI будут доказывать, что трансформация не декоративная.

Только после этого имеет смысл переходить к business, application, data и technology architecture.

## Где ошибаются
- Видение без ценности и KPI.
- Недооценка readiness бизнеса к трансформации.
- Недостаточная проработка заинтересованных сторон.
- Слишком широкий scope: “перестроим всё сразу”.
- Vision превращают в набор solution details и конкретных продуктов вместо описания целевого направления.
- Игнорируют cost of transition и организационную сложность adoption.

## Практические вопросы для самопроверки
- Какой pain или opportunity устраняет инициатива?
- Какая единица ценности в этой трансформации: revenue, speed, quality, cost, compliance?
- Какие группы будут выигрывать, а какие — терять или менять привычный процесс?
- Какие KPI подтвердят, что vision реализовано?
- Где проходит граница между архитектурной трансформацией и обычным delivery backlog?

## Чек-лист качественной Phase A
- Есть ясный problem statement.
- Есть scope boundaries.
- Есть stakeholder map и sponsor.
- Есть measurable outcomes и KPI.
- Есть initial risk register.
- Есть понимание change readiness.
- Есть Statement of Architecture Work, а не только абстрактный vision slide.

## Предпосылки
- [[05.1 Preliminary - инициация архитектурной работы]]
- [[02 Архитектура предприятия - базовые понятия]]

## Инфографика из презентации
![[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/_assets/slides/slide-17.png|900]]

## Связанные заметки
- [[05.3 Phase B - Business Architecture]]
- [[11 Практика техпродакта - как работать с архитектурой]]
