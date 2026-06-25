---
title: "08.2 Motivation layer - stakeholders, drivers, goals, requirements и KPI"
kind: framework
module: "Представления и домены"
domain: enterprise-architecture
learning_stage: core
pm_value: high
source_pages: "ArchiMate excerpt, HSE seminars 2026-05-16 and 2026-06-15"
depends_on:
  - "08.1 ArchiMate - нотация, слои и отношения"
  - "05.2 Phase A - Architecture Vision"
tags:
  - technical-product-management
  - enterprise-architecture
  - archimate
  - motivation
  - kpi
  - review
  - review/enterprise-architecture
  - review/concepts
study_read: false
study_practiced: false
review_group: "Представления и домены"
review_interval_days: 0
completion_state_auto: not-started
---

# 08.2 Motivation layer - stakeholders, drivers, goals, requirements и KPI

> [!summary]
> Motivation layer отвечает на вопрос "зачем вообще нужна архитектурная трансформация". Он связывает заинтересованных лиц, драйверы, оценки текущего состояния, цели, требования, ограничения и измеримые результаты. Без него модель превращается в набор систем и процессов без причины изменения.

## Базовая цепочка смысла

```plantuml
@startuml
left to right direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 16
skinparam linetype ortho
skinparam rectangle {
  BackgroundColor #F8FAFC
  BorderColor #0F172A
  FontColor #0F172A
}

rectangle "Stakeholder\nкто заинтересован" as Stakeholder
rectangle "Driver\nчто давит на организацию" as Driver
rectangle "Assessment\nчто плохо или важно сейчас" as Assessment
rectangle "Goal\nкакого состояния хотим" as Goal
rectangle "Requirement\nчто должно быть выполнено" as Requirement
rectangle "Constraint\nчто ограничивает решение" as Constraint
rectangle "Outcome / KPI\nкак поймём, что сработало" as Outcome

Stakeholder --> Driver : association
Driver --> Assessment : association
Assessment --> Goal : influence
Requirement --> Goal : realization
Constraint --> Requirement : specialization
Goal --> Outcome : realization
@enduml
```

## Элементы motivation layer

| Элемент | Что означает | Как применять в модели |
| --- | --- | --- |
| Stakeholder | Роль или группа, заинтересованная в результате архитектуры. | Клиент, операционный директор, CIO, CDO, служба ИБ, регулятор. |
| Driver | Внутреннее или внешнее условие, которое заставляет менять архитектуру. | Рост онлайн-канала, регуляторное требование, рост ошибок в данных, конкуренция. |
| Assessment | Оценка текущего состояния относительно драйвера. | "Медленная обработка заявок", "нет единого клиентского профиля", "данные расходятся между системами". |
| Goal | Желаемое состояние. | "Сократить срок обработки заявки", "создать единый профиль клиента", "повысить прозрачность SLA". |
| Outcome | Достигнутый измеримый результат. | "95% заявок обработаны за N часов", "доля дублей снижена", "SLA соблюдён". |
| Principle | Качественный архитектурный принцип. | "Единый источник истины", "privacy by design", "API-first". |
| Requirement | Требование, которое должно быть выполнено архитектурой. | "Все заявки должны иметь сквозной идентификатор", "профиль клиента обновляется не реже X". |
| Constraint | Ограничение, уточняющее или сужающее требование. | Закон, бюджет, срок, legacy-система, on-prem constraint, запрет на передачу данных. |

## Где здесь KPI

В ArchiMate KPI обычно не является отдельным "магическим" элементом. Его можно моделировать как:
- `Outcome`, если это измеримый результат;
- часть `Assessment`, если KPI описывает текущее состояние;
- атрибут/описание у `Goal`, если KPI задаёт критерий достижения цели;
- связанный measurement artifact, если нужна отдельная техническая фиксация.

Главное: KPI должен быть связан с целью и stakeholder concern. KPI без цели - просто число.

## Правило для ДЗ

Для мотивационной модели достаточно показать не всё предприятие, а причинную цепочку:

1. кто заинтересован;
2. какой драйвер создаёт необходимость изменения;
3. какая проблема или возможность зафиксирована assessment;
4. какие цели ставятся;
5. какие требования и ограничения выводятся;
6. как будет измерен результат.

## Пример для кейса доставки

| Уровень | Пример |
| --- | --- |
| Stakeholder | Клиент, операционный директор, курьерская служба, служба поддержки |
| Driver | Рост онлайн-заказов и ожидание прозрачного статуса доставки |
| Assessment | Заявки обрабатываются вручную, клиент не видит актуальный статус |
| Goal | Сократить время обработки заявки и повысить прозрачность доставки |
| Requirement | Онлайн-заявка должна автоматически попадать в обработку и маршрут |
| Constraint | Нужно учитывать персональные данные, SLA, доступность мобильного канала |
| Outcome / KPI | Доля заявок с автоматическим статусом, время до назначения курьера, снижение обращений в поддержку |

## Как связать motivation с capability

```plantuml
@startuml
left to right direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 16
skinparam linetype ortho
skinparam rectangle {
  BackgroundColor #F8FAFC
  BorderColor #0F172A
  FontColor #0F172A
}

rectangle "Driver:\nрост онлайн-заказов" as D
rectangle "Goal:\nпрозрачная доставка" as G
rectangle "Capability:\nуправление онлайн-заявками" as C
rectangle "Course of Action:\nвнедрить e-commerce контур" as A
rectangle "Outcome:\nзаявки обрабатываются быстрее" as O

D --> G : influence
C --> A : enables
A --> O : influence
O --> G : realization
@enduml
```

## Частые ошибки

- Рисовать цель как процесс: "обработка заявки" вместо "сократить время обработки заявки".
- Рисовать KPI без связи с goal или outcome.
- Смешивать constraint и requirement: constraint ограничивает, requirement требует выполнения.
- Делать stakeholder слишком техническим: "CRM" не stakeholder, это приложение.
- Не показывать assessment: без оценки текущего состояния непонятно, почему goal вообще нужен.

## Хорошие вопросы для самопроверки

- Кто будет оценивать успех архитектуры?
- Какой драйвер заставляет менять текущее состояние?
- Что именно плохо в baseline?
- Какая цель является состоянием, а не действием?
- Какой KPI докажет, что цель достигнута?
- Какие ограничения нельзя нарушить даже ради красивого target state?

## Связанные заметки

- [[08.1 ArchiMate - нотация, слои и отношения]]
- [[08.3 Business capabilities, value streams и capability map]]
- [[05.2 Phase A - Architecture Vision]]
- [[05.3 Phase B - Business Architecture]]
- [[12 Практика ДЗ и экзамена - ArchiMate модели, отчёт и защита]]
