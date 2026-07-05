---
title: 05.5 Phase D - Technology Architecture
kind: phase
module: TOGAF ADM
domain: enterprise-architecture
learning_stage: core
pm_value: high
source_pages: '20'
depends_on:
- 05.4 Phase C - Information Systems Architectures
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

# 05.5 Phase D - Technology Architecture

> [!summary]
> Phase D проектирует технологическую архитектуру: платформы, инфраструктуру и технологические сервисы, на которых держится целевое решение. Это фаза, где целевые приложения и данные получают реальную runtime-среду: сети, вычисления, storage, observability, безопасность, интеграционные каналы и эксплуатационные механизмы.

## Главный вопрос фазы
Какая технологическая платформа обеспечит реализацию целевых приложений и данных с нужным качеством сервиса?

## Почему эта фаза важна
Если business/data/application architecture отвечает на вопрос “что должно существовать”, то technology architecture отвечает на вопрос “на чём и как это будет жить”.

Частые ошибки без нормальной Phase D:
- target applications спроектированы красиво, но не укладываются в platform constraints;
- NFR есть в PRD, но не переведены в конкретные платформенные решения;
- масштабируемость, безопасность, backup, monitoring и resilience всплывают уже после запуска;
- cost envelope оказывается несовместим с выбранным технологическим путём.

## Что реально происходит на фазе
### 1. Описание baseline technology architecture
Нужно понять текущее состояние:
- какие платформы и среды уже есть;
- где облако, где on-prem;
- какие сети, каналы, сегменты и security zones используются;
- как устроены вычисления, storage, middleware, monitoring, IAM, integration runtime.

Без baseline нельзя адекватно оценить разрыв и стоимость перехода.

### 2. Проектирование target technology architecture
На этом шаге описывается:
- какие технологические сервисы нужны;
- какие platform capabilities обязательны;
- какая инфраструктурная модель поддерживает целевые приложения и данные;
- какие runtime patterns будут стандартными.

Здесь обычно обсуждают:
- compute model;
- network and connectivity;
- storage classes;
- backup and disaster recovery;
- observability stack;
- security architecture;
- environments and deployment model;
- integration and messaging patterns.

### 3. Перевод NFR в платформенные решения
Это один из самых важных шагов для техпродакта.

Примеры перевода:
- availability requirement -> redundancy, failover, SLA model;
- security requirement -> segmentation, IAM, secrets management, encryption;
- performance requirement -> cache, horizontal scaling, queueing, resource isolation;
- audit/compliance requirement -> logging, retention, traceability, immutable records;
- scalability requirement -> elastic compute, autoscaling, decoupling.

Если NFR не переведены в технологические решения, они остаются пожеланиями.

### 4. Gap analysis
Нужно сравнить:
- что уже есть;
- что нужно получить;
- что можно reuse;
- что придётся купить, построить или модернизировать.

Gap analysis часто выявляет не только технику, но и организационные ограничения:
- нет нужной облачной компетенции;
- отсутствует зрелый monitoring;
- network/security policies не позволяют нужный integration pattern;
- platform team не может поддержать целевую операционную модель.

## Основные выходы
- Target technology architecture.
- Перечень технологических разрывов и инфраструктурных изменений.
- Вклад в архитектурный roadmap на уровне платформ и infra.

## Какие области обычно входят в Technology Architecture
### Compute
- VM, container, serverless, batch, hybrid;
- как масштабируется runtime;
- какие среды обязательны: dev, test, stage, prod.

### Network and connectivity
- внутренняя связность;
- доступ к внешним партнёрам;
- сегментация;
- ingress/egress;
- требования к latency и надежности каналов.

### Storage
- транзакционные БД;
- аналитические хранилища;
- object storage;
- архивы;
- retention and recovery model.

### Security services
- IAM;
- PKI/keys/certificates;
- secrets management;
- encryption at rest / in transit;
- access governance.

### Observability and operations
- logs;
- metrics;
- tracing;
- alerting;
- health checks;
- runbooks;
- backup/restore procedures.

### Resilience
- HA;
- DR;
- multi-zone/multi-region thinking;
- degradation strategy;
- dependency isolation.

## На что должен смотреть техпродакт
- Убедиться, что NFR переведены в архитектурные решения, а не остались в приложении к PRD.
- Оценить ограничения по облаку, on-prem, безопасности, наблюдаемости, отказоустойчивости и cost envelope.
- Сопоставить масштабы продукта с реальными платформенными возможностями компании.
- Понять, что из целевой картины поддерживается стандартной платформой компании, а что создаёт новый платформенный долг.
- Проверить, где выбранное решение усиливает vendor lock-in, а где даёт разумную стандартизацию.

## Как эта фаза выглядит на практике
Представь продукт с:
- web и mobile channels;
- real-time orders;
- shared customer profile;
- data pipeline в аналитическое хранилище;
- high availability requirement.

В Phase D нужно ответить:
- где живёт core transactional runtime;
- как приложения общаются друг с другом;
- как устроен failover;
- как проходят observability and support signals;
- как защищаются данные клиента;
- как выглядят backup and restore;
- что произойдёт при росте нагрузки в 5 раз.

Это уже не разговор “какой framework нравится команде”, а проектирование platform capability.

## Где ошибаются
- Технологический дизайн без бизнес-критериев качества сервиса.
- Слишком ранняя привязка к конкретному продукту или вендору.
- Неформализованные NFR и скрытые эксплуатационные ограничения.
- Смещение фокуса в low-level детали до согласования platform principles.
- Выбор технологического стека по моде, а не по enterprise constraints.
- Отсутствие observability, supportability и DR в target architecture.

## Практические вопросы на этой фазе
- Какие NFR реально критичны для этой capability?
- Какой уровень доступности и восстановления нужен бизнесу?
- Где сейчас основные platform bottlenecks?
- Какие стандартные platform services уже есть в компании?
- Где изменение создаёт новый operational burden?
- Какая часть стоимости решения — это не feature-delivery, а platform enablement?

## Чек-лист качества
- Есть baseline и target technology architecture.
- Каждый критичный NFR переведён в технологические решения.
- Есть gap analysis по платформе, инфраструктуре и operations.
- Понятны зависимости от platform/security/network teams.
- Учтены observability, resilience, recovery и supportability.
- Видно, какие изменения пойдут в roadmap как platform work packages.

## Предпосылки
- [[05.4 Phase C - Information Systems Architectures]]

## Инфографика из презентации
![[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/_assets/slides/slide-20.png|900]]

## Связанные заметки
- [[05.6 Phase E - Opportunities and Solutions]]
- [[09 Домен приложений]]
- [[10.2 Хранение данных]]
