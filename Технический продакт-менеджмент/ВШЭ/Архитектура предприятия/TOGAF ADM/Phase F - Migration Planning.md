---
title: 05.7 Phase F - Migration Planning
kind: phase
module: TOGAF ADM
domain: enterprise-architecture
learning_stage: core
pm_value: high
source_pages: '22'
depends_on:
- 05.6 Phase E - Opportunities and Solutions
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

# 05.7 Phase F - Migration Planning

> [!summary]
> Phase F превращает roadmap в реалистичный план миграции: приоритеты, ресурсы, стоимость, сроки, переходные состояния и ожидаемую ценность. Здесь архитектура перестаёт быть “картиною будущего” и становится программой реальных изменений.

## Главный вопрос фазы
Как именно мы будем реализовывать переход, в каком порядке и с какими затратами и эффектом?

## Почему фаза сложная
До Phase F организация может соглашаться с target architecture на словах. Но именно здесь становится видно:
- сколько это стоит;
- сколько времени займёт;
- какие зависимости нельзя обойти;
- какие временные компромиссы неизбежны;
- какой архитектурный долг будет создан на переходе.

Это обычно самая болезненная фаза для техпродакта и программы изменений, потому что здесь встречаются:
- архитектурная логика;
- портфельные ограничения;
- реальные команды и бюджеты;
- политические приоритеты;
- необходимость жить в transition state.

## Что реально происходит на фазе
### 1. Разбиение на work packages
Target architecture почти никогда не реализуется одним проектом.

Нужно разложить её на work packages:
- platform enablement;
- data migration;
- integration changes;
- application modernization;
- process changes;
- control and governance updates.

Хороший work package:
- ограничен по scope;
- имеет owner;
- имеет dependencies;
- имеет measurable outcome;
- понятен с точки зрения стоимости и ресурсов.

### 2. Определение transition architectures
Переход почти всегда проходит через промежуточные состояния.

Например:
- часть систем уже работает по новому интеграционному паттерну, часть ещё нет;
- данные уже частично переехали, но старый источник всё ещё жив;
- новые каналы уже используют target platform, legacy ещё держится на старой.

Если transition architecture не описана явно, программа изменений начинает “течь”:
- появляются скрытые зависимости;
- команды не понимают, на каком состоянии они работают;
- временные решения становятся постоянными.

### 3. Оценка стоимости, ценности и риска
На этом шаге work packages нужно сравнить по нескольким осям:
- business value;
- architectural necessity;
- dependency criticality;
- cost;
- risk;
- availability of teams and budget.

Ошибка — ранжировать только по business visibility. Некоторые work packages почти не заметны пользователю, но без них невозможно безопасно перейти к целевому состоянию.

### 4. Sequencing
Нужно определить порядок:
- какие шаги unlock следующие;
- что можно делать параллельно;
- где обязательна последовательность;
- где есть hard dependencies по данным, платформе или интеграциям.

Это особенно важно для техпродакта:
- roadmap feature delivery не должен ломать migration sequence;
- инвестиционный цикл должен учитывать не только visible features, но и enabling work.

### 5. Формирование Implementation and Migration Plan
План должен отвечать:
- какие волны изменений будут;
- какие команды участвуют;
- где контрольные точки;
- какие риски на каждой волне;
- какие KPI подтверждают успех перехода;
- какие transition states допустимы и сколько они могут жить.

## Основные выходы
- Финальный migration plan.
- Подтверждённый roadmap и приоритеты работ.
- Оценка затрат, выгод, рисков и доступности ресурсов.

## Что должно быть видно в хорошем migration plan
### Волны изменений
Например:
- wave 1: platform foundation;
- wave 2: critical data migration;
- wave 3: channel onboarding;
- wave 4: legacy retirement.

### Transition states
Явное описание:
- какие временные схемы допустимы;
- какие дубли или ручные обходы будут жить ограниченное время;
- какой deadline на погашение transition debt.

### Resource view
Не только бюджет, но и:
- availability ключевых команд;
- узкие специалисты;
- платформа/security/data bottlenecks.

### Risk view
Для каждой волны полезно понимать:
- риск для бизнеса;
- риск для delivery;
- риск для operations;
- риск для adoption.

## На что должен смотреть техпродакт
- Увязать migration plan с портфелем, инвестиционным циклом и ресурсным планом.
- Проверить, что sequence delivery совместим с архитектурными зависимостями.
- Явно обозначить, где допустим временный архитектурный долг и когда он должен быть погашен.
- Отделить “business-visible releases” от обязательных enabling changes, которые не дают мгновенной пользовательской ценности, но являются структурным unlock.
- Следить, чтобы product roadmap не обещал фичи раньше, чем будут готовы архитектурные предусловия.

## Как Phase F выглядит в реальной программе
Возьмём переход к единой платформе клиентских данных.

Target state может быть всем понятен, но на практике нужно решить:
- когда поднимается master profile;
- в какой момент старые системы перестают быть source of truth;
- как синхронизируются каналы в переходном состоянии;
- какие data quality controls нужны до cutover;
- можно ли двигать мобильный и web-канал параллельно;
- когда и как выключается legacy.

На этом этапе техпродакт перестаёт мыслить только feature backlog и начинает мыслить migration economics и dependency management.

## Где ошибаются
- Приоритизация по политической важности без учёта архитектурных зависимостей.
- Неявная стоимость переходных состояний.
- Несинхронность архитектурного roadmap и product/program roadmap.
- Отсутствие явных transition architectures.
- Поглощение enabling work срочными feature requests.
- Подмена migration plan календарным списком проектов без dependency logic.
- Недооценка стоимости adoption, обучения и операционной перестройки.

## Практические вопросы
- Какие work packages реально критичны для перехода?
- Где hard dependency, а где просто удобный порядок?
- Какие transition states бизнес готов терпеть и как долго?
- Какие волны изменений можно обосновать ценностью, а какие — архитектурной необходимостью?
- Где есть риск, что временное решение станет permanent architecture debt?

## Чек-лист хорошей Phase F
- Target state разложен на work packages.
- Описаны transition architectures.
- Порядок реализации отражает реальные зависимости.
- Есть оценка cost, value, risk and resources.
- Product roadmap и migration roadmap синхронизированы.
- Для временного долга есть owner и sunset criteria.

## Предпосылки
- [[05.6 Phase E - Opportunities and Solutions]]

## Инфографика из презентации
![[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/_assets/slides/slide-22.png|900]]

## Связанные заметки
- [[05.8 Phase G - Implementation Governance]]
- [[07 Переходная архитектура и roadmap изменений]]
- [[11 Практика техпродакта - как работать с архитектурой]]
