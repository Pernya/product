---
title: 05.6 Phase E - Opportunities and Solutions
kind: phase
module: TOGAF ADM
domain: enterprise-architecture
learning_stage: core
pm_value: high
source_pages: '21'
depends_on:
- 05.4 Phase C - Information Systems Architectures
- 05.5 Phase D - Technology Architecture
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

# 05.6 Phase E - Opportunities and Solutions

> [!summary]
> Phase E связывает результаты gap analysis с пакетами работ, переходными архитектурами и первоначальной дорожной картой реализации. Здесь архитектура впервые начинает говорить языком change portfolio, вариантов решения и управляемых переходов, а не только целевого состояния.

## Главный вопрос фазы
Какими блоками решений и в какой логике мы будем двигаться к target architecture?

## Зачем нужна эта фаза
После [[05.4 Phase C - Information Systems Architectures]] и [[05.5 Phase D - Technology Architecture]] у команды уже есть понимание target state и ключевых разрывов. Но само по себе это ещё не план изменений. Между “знаем, как должно быть” и “понимаем, как туда прийти” лежит Phase E.

Она нужна, чтобы:
- собрать разрывы из разных доменов в осмысленные change initiatives;
- определить варианты реализации;
- сгруппировать работу в пакеты, которые можно финансировать и доставлять;
- выделить transition architectures, без которых target недостижим.

Phase E особенно важен там, где нельзя просто выключить старую систему и включить новую в один день.

## Что реально происходит на фазе
### 1. Консолидация разрывов по всем доменам
На предыдущих фазах разрывы обнаруживаются отдельно:
- в бизнес-процессах;
- в приложениях и данных;
- в технологии и платформе.

Phase E собирает их в единую change picture. Это момент, когда команда видит, что одна и та же инициатива может одновременно требовать:
- нового business capability;
- интеграционной платформы;
- migration of master-data;
- изменений в безопасности и observability.

### 2. Формирование work packages
Work package - это не просто группа задач в бэклоге. Это управляемый блок изменений, который:
- создаёт понятный результат;
- имеет границы;
- зависит от других блоков предсказуемым образом;
- может быть включён в roadmap и инвестиционный контур.

Хороший work package строится вокруг value и dependency logic, а не вокруг оргструктуры.

### 3. Поиск solution options
На этом шаге обсуждают альтернативы:
- reuse существующего компонента;
- buy внешнее решение;
- build новый контур;
- временный transitional workaround;
- последовательная миграция вместо big bang.

Это критичная часть, потому что target architecture редко диктует единственный путь реализации. Phase E сравнивает варианты по:
- риску;
- срокам;
- стоимости;
- зависимости на другие команды;
- совместимости с target principles.

### 4. Выделение transition architectures
Если путь к target state длинный, нужны промежуточные состояния, которые сами по себе архитектурно осмысленны.

Transition architecture отвечает на вопрос:
- в каком временном состоянии система может стабильно жить между шагами миграции.

Это не “полуготовая система”, а осознанный временный дизайн:
- допустимый;
- ограниченный по времени;
- понятный с точки зрения рисков и debt;
- связанный с roadmap.

### 5. Подготовка initial roadmap
Roadmap в этой фазе пока ещё не финальный migration plan, а архитектурная логика изменений:
- что должно быть сделано раньше;
- что зависит от foundation capabilities;
- какие work packages критичны для снижения риска;
- что можно временно отложить.

## Основные выходы
- Черновик architecture roadmap.
- Пакеты работ и их зависимости.
- Переходные архитектуры и стратегия миграции.

## Какие артефакты особенно важны
### Solution building blocks и ABB/SBB-логика
Команда должна понимать, какие building blocks уже существуют и что можно использовать повторно.

### Work package model
Показывает структуру изменений и крупные deliverables.

### Transition architectures
Фиксируют промежуточные состояния, которые допустимы между baseline и target.

### Initial roadmap
Это архитектурный каркас будущего migration plan.

## На что должен смотреть техпродакт
- Проверить, что roadmap строится от зависимостей и business value, а не от удобства отдельных команд.
- Фиксировать архитектурные компромиссы по каждой transition architecture.
- Смотреть на ABB/SBB и reuse, а не только на greenfield options.

Также важно:
- не смешивать work packages и sprint backlog;
- понимать, какой пакет является foundation, а какой user-facing;
- явно видеть временные компромиссы и срок их жизни;
- не обещать эффект от финального target state, если roadmap пока ведёт только к transition state.

## Как фаза выглядит в реальной инициативе
Представь миграцию на единый identity platform в группе цифровых сервисов. После анализа становится ясно:
- несколько приложений используют разные механизмы логина;
- consent и профиль клиента лежат в разных контурах;
- legacy-каналы не готовы быстро перейти на новый identity service;
- безопасность требует MFA и traceability.

Phase E здесь формирует не “один проект логина”, а набор work packages:
- central identity core;
- migration adapters для legacy;
- unified consent store;
- SDK и standards для новых приложений;
- transition architecture, в которой часть каналов уже использует новый контур, а часть ещё живёт через совместимый bridge.

Без этой фазы roadmap почти всегда получается либо наивно-big-bang, либо раздробленным на несвязанные локальные задачи.

## Где ошибаются
- Roadmap без зависимостей между work packages.
- Скачок сразу в target state без переходных состояний.
- Игнорирование readiness бизнеса и совместимости решений.

Ещё типовые ошибки:
- группировка работ по командам вместо архитектурной логики;
- недооценка foundation capabilities, которые не видны пользователю, но блокируют всё остальное;
- отсутствие выбора между вариантами решения и implicit bias в сторону build;
- временный workaround без срока удаления превращается в постоянный долг.

## Хорошие вопросы на фазе
- Какие разрывы можно закрыть одним work package, а какие требуют разных потоков работ?
- Какие building blocks можно reuse, а какие придётся создавать?
- Какие transition states допустимы и насколько долго?
- Какой пакет несёт главный риск и должен быть проверен раньше?
- Что из roadmap создаёт immediate business value, а что является enabling investment?

## Чек-лист качества
- Разрывы из всех доменов сведены в общую change model.
- Есть варианты решения, а не только один путь по умолчанию.
- Определены work packages с понятными границами.
- Есть transition architectures и зафиксированные компромиссы.
- Initial roadmap учитывает зависимости и readiness.
- Есть материал для перехода к [[05.7 Phase F - Migration Planning]].

## Предпосылки
- [[05.4 Phase C - Information Systems Architectures]]
- [[05.5 Phase D - Technology Architecture]]

## Инфографика из презентации
![[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/_assets/slides/slide-21.png|900]]

## Связанные заметки
- [[05.7 Phase F - Migration Planning]]
- [[06 Architecture Repository и Enterprise Continuum]]
- [[07 Переходная архитектура и roadmap изменений]]
