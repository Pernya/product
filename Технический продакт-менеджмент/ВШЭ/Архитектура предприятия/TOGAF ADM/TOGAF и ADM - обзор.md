---
title: 05 TOGAF и ADM - обзор
kind: framework
module: TOGAF ADM
domain: enterprise-architecture
learning_stage: core
pm_value: high
source_pages: 9-10, 14-15
depends_on:
- 04 Домены, слои и уровни архитектуры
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

# 05 TOGAF и ADM - обзор

> [!summary]
> TOGAF полезен не как догма, а как настраиваемая платформа для системной разработки архитектуры и управления её изменением через ADM-цикл. Для техпродакта это способ перевести большой change из набора хотелок и технических споров в управляемую цепочку: vision -> business design -> systems -> technology -> roadmap -> governance -> lifecycle.

## Зачем это техпродакту
- Даёт предсказуемый маршрут: от видения и бизнес-архитектуры до миграции, governance и change management.
- Позволяет увязать продуктовые инициативы с портфельным управлением, delivery и эксплуатацией.
- Помогает не путать три разных вопроса: зачем меняем систему, как именно она должна работать в target state и в какой последовательности реально можно туда прийти.

## Что такое TOGAF в рабочем смысле
TOGAF часто ошибочно воспринимают либо как слишком тяжёлый корпоративный стандарт, либо как набор красивых схем для архитекторов. На практике он полезен, когда его используют как управленческий каркас.

TOGAF даёт организации:
- vocabulary для разговора о бизнес-, data-, application- и technology-архитектуре;
- шаблон мышления о baseline, target, gap и migration;
- набор принципов для architecture governance;
- репозиторий артефактов и паттернов, чтобы решения не исчезали после проекта;
- ADM как цикл, который связывает стратегию, delivery и эксплуатацию.

Для техпродакта ценность здесь не в том, чтобы “делать TOGAF”, а в том, чтобы:
- не терять связь между бизнес-целями и системными решениями;
- видеть зависимости раньше, чем они срывают roadmap;
- понимать, где решение ещё концептуально, а где уже требует конкретных work packages и governance.

## Смысл заметки
- TOGAF появился как архитектурная платформа, а ADM - её основной циклический метод разработки архитектуры.
- Стандарт предполагает частичное применение: организация адаптирует только те элементы, которые нужны её масштабу и зрелости.
- Слайд с Venn-диаграммой показывает, что ADM живёт на пересечении portfolio/program management, solution development и operations management.

Это важный момент. Архитектура предприятия не живёт “сама по себе”. Если она оторвана:
- от portfolio management, то не влияет на инвестиционные решения;
- от solution development, то не влияет на дизайн и delivery;
- от operations, то быстро устаревает после релиза.

ADM нужен именно для того, чтобы архитектура не была статичной схемой. Он превращает её в цикл управляемых решений.

## Как устроен ADM как процесс
Полезно читать ADM не как список фаз, а как путь от смысла к управлению последствиями.

### Preliminary
Организация определяет правила игры:
- кто принимает архитектурные решения;
- где живут артефакты;
- какие принципы обязательны;
- как устроен governance.

### Phase A
Формируется Architecture Vision:
- зачем запускается change;
- какие у него бизнес-драйверы;
- какой target outcome нужен;
- какие ограничения нельзя игнорировать.

### Phase B
Стратегия переводится в operating model:
- capability;
- процессы;
- роли;
- value streams;
- организационные изменения.

### Phase C
Бизнес-изменения переводятся в data и application design:
- какие системы нужны;
- как они взаимодействуют;
- где владелец данных;
- какие интеграции критичны.

### Phase D
Становится ясно, какая технологическая платформа вообще может поддержать target state:
- инфраструктура;
- runtime;
- network;
- security;
- observability;
- resilience.

### Phase E
Результаты gap analysis конвертируются в варианты решений, work packages и transition architectures.

### Phase F
Из набора решений строится реалистичный migration plan:
- порядок;
- зависимости;
- риски;
- economics;
- readiness.

### Phase G
Во время реализации architecture governance не даёт delivery “размыть” target state под давлением сроков и локальных компромиссов.

### Phase H
После внедрения архитектура не заканчивается: её нужно адаптировать к новым нагрузкам, требованиям и сигналам из эксплуатации.

### Requirements Management
Это сквозной контур, который связывает все фазы общим набором требований и traceability.

## Почему TOGAF не надо применять буквально
Стандарт даёт много элементов, но не требует одинаковой тяжести для каждой организации. У зрелой платформенной компании и у быстрорастущего продукта будут разные масштабы применения.

Здоровая адаптация TOGAF означает:
- использовать только те артефакты, которые реально помогают принимать решения;
- не документировать одно и то же в пяти местах;
- различать enterprise-wide concerns и локальный design;
- выбирать глубину описания по масштабу изменения.

Например:
- для маленькой feature-команды ADM в полном виде избыточен;
- для запуска новой платформы идентификации, перестройки аналитического контура или миграции core-системы без него почти гарантирован хаос.

## Как применять
- Используй TOGAF как skeleton для принятия решений, а не как требование документировать всё подряд.
- Для крупной инициативы заранее определяй: какие фазы ADM реально нужны, какие deliverables обязательны, что можно упростить.
- Привязывай продуктовый roadmap к архитектурному roadmap и transition architectures.

Практически это означает:
- до старта крупной инициативы определить, что является baseline и что считается target state;
- не начинать системное проектирование, пока не ясен бизнес-контекст;
- не обещать сроки миграции, пока не сделаны dependency map и transition architectures;
- не считать релиз концом работы, пока не понятен lifecycle после запуска.

## Артефакты и результаты
- Architecture Vision и Statement of Architecture Work.
- Baseline/Target descriptions по доменам.
- Gap analysis, roadmap, migration plan.
- Architecture compliance и change requests.

Если смотреть как техпродакт, то ADM производит не “документы ради документов”, а конкретные классы решений:
- что меняем и зачем;
- что является допустимым target state;
- какие зависимости и ограничения критичны;
- какими порциями можно безопасно доставлять change;
- как контролировать отклонения;
- когда нужно инициировать новый виток архитектурного цикла.

## Где TOGAF особенно полезен
- Когда продуктовая инициатива затрагивает несколько доменов и команд.
- Когда есть legacy, интеграции и высокий риск скрытых зависимостей.
- Когда нужен переход через несколько промежуточных состояний, а не один “большой релиз”.
- Когда требования к security, compliance, SLA и auditability так же важны, как и функциональность.

## Типовые ошибки при использовании TOGAF
- Превращать TOGAF в обязательный ритуал без связи с реальными решениями.
- Сразу прыгать в application или technology design без Architecture Vision и business architecture.
- Считать migration roadmap простой сортировкой задач по кварталам.
- Отделять архитектуру от delivery и operations.
- Пытаться описать всю организацию одинаково подробно, вместо работы с приоритетными change initiatives.

## Как читать блок ADM как mini-book
- Сначала пойми, как запускается архитектурная функция: [[05.1 Preliminary - инициация архитектурной работы]].
- Затем разберись, как формируется смысл change: [[05.2 Phase A - Architecture Vision]].
- Потом последовательно проходи layers решения: [[05.3 Phase B - Business Architecture]], [[05.4 Phase C - Information Systems Architectures]], [[05.5 Phase D - Technology Architecture]].
- После этого переходи к delivery economics и sequencing: [[05.6 Phase E - Opportunities and Solutions]], [[05.7 Phase F - Migration Planning]].
- В конце обязательно прочитай governance и lifecycle: [[05.8 Phase G - Implementation Governance]], [[05.9 Phase H - Architecture Change Management]], [[05.10 Requirements Management]].

## Экзаменационный срез из тестов

- В цикле ADM считают 8 фаз: `A-H`.
- `Preliminary` предшествует `Phase A / Architecture Vision`, но не является одной из фаз A-H.
- `Requirements Management` - сквозной контур, а не ответ на вопрос "какая фаза перед Phase A".
- Экзаменационная ловушка: если спрашивают "сколько фаз в цикле ADM", отвечай `8`, не добавляй Preliminary и Requirements Management к числу фаз.

## Контрольные вопросы
- Где в текущей инициативе заканчивается product discovery и начинается architecture work?
- Какие ADM-фазы для неё обязательны, а какие можно упростить?
- Какие артефакты нужны, чтобы не потерять traceability от business driver до технического компромисса?
- На каком шаге твоя команда обычно ошибается: vision, dependency analysis, migration sequencing или governance?

## Предпосылки
- [[04 Домены, слои и уровни архитектуры]]

## Инфографика из презентации
![[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/_assets/slides/slide-09.png|900]]
![[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/_assets/slides/slide-10.png|900]]
![[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/_assets/slides/slide-14.png|900]]
![[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/_assets/slides/slide-15.png|900]]

## Связанные заметки
- [[05.1 Preliminary - инициация архитектурной работы]]
- [[05.2 Phase A - Architecture Vision]]
- [[05.3 Phase B - Business Architecture]]
- [[05.4 Phase C - Information Systems Architectures]]
- [[05.5 Phase D - Technology Architecture]]
- [[05.6 Phase E - Opportunities and Solutions]]
- [[05.7 Phase F - Migration Planning]]
- [[05.8 Phase G - Implementation Governance]]
- [[05.9 Phase H - Architecture Change Management]]
- [[05.10 Requirements Management]]
- [[13 Разбор тестов - ADM, Repository, ArchiMate и Data]]
