---
title: 66 Практикум по clean architecture, threat modeling и identity
kind: practice
module: Практика и повторение
domain: software-engineering
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- Домашнее задание №4 от 2026.03.21 - Чистая архитектура
- Домашнее задание №8 18.04.2026 - модель угроз
source_origin: Central University
source_unit: HW04 / HW08
depends_on:
- 05 Чистая архитектура, слои, use cases и границы системы
- 41 Моделирование угроз для веб-сервиса
- 46 Аутентификация, авторизация, OAuth 2.0, OIDC, JWT, SAML, SSO
related:
- 65 Tech Recall Deck - Python, Postgres, Docker, Kubernetes
status: evergreen
mastery: learning
date_created: 2026-04-19
tags:
- technical-product-management
- practice
- clean-architecture
- threat-modeling
- identity
- software-engineering
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Практика и повторение
review_interval_days: 0
completion_state_auto: not-started
---

# 66 Практикум по clean architecture, threat modeling и identity

> [!summary]
> Этот практикум переводит CU-домашние задания в рабочие кейсы техпродакта: как читать layered-структуру, как быстро строить threat model и как выбирать identity-подход под продукт.

## Схема практического разбора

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

rectangle "Clean architecture:\nслои / boundaries /\nuse cases" as Clean
rectangle "Identity:\nOIDC / OAuth2 /\nRBAC / SAML" as Identity
rectangle "Threat model:\nassets / entry points /\nrisks" as Threat
rectangle "Controls /\nrelease risk" as Controls

Clean --> Identity
Identity --> Threat
Threat --> Controls
@enduml
```

## Кейс 1. Разобрать сервис объявлений из `HW04`
### Условие
Есть учебный сервис объявлений с папками `entities`, `services`, `usecases`, `repository`, `controllers`.

### Что нужно сделать
- найти core business rules;
- отделить application layer от adapters;
- указать, где нарушается dependency rule;
- назвать три риска production-уровня.

### Решение
Core business rules:
- регистрация пользователя;
- публикация объявления;
- покупка объявления.

Application layer:
- `UserUsecase`;
- `ItemUsecase`.

Adapters:
- репозитории;
- контроллеры.

Нарушение:
- SQL строится через f-string;
- persistence detail протекает в небезопасную реализацию;
- boundary есть, но quality control слабый.

Риски:
- SQL injection;
- слабая testability use case при росте логики;
- сложность замены persistence layer без перепроверки всех сценариев.

## Кейс 2. Выбрать identity-подход для B2B SaaS
### Сценарий
Продукт продаётся в mid-market и enterprise. Нужны:
- web app;
- mobile app;
- internal admin;
- в enterprise-сделках регулярно спрашивают SSO.

### Вопрос
Что выбирать как минимальный целевой стек?

### Решение
- пользовательский логин: `OIDC`;
- modern external IdP integration: `Authorization Code + PKCE`;
- service-to-service: `OAuth2 Client Credentials`;
- enterprise SSO: `SAML` как enterprise option, `OIDC` как preferred modern protocol;
- access model: `RBAC`, с возможностью расширения в `ABAC` для сложных клиентов.

Почему не “просто JWT”:
- JWT не решает identity architecture сам по себе;
- нужно проектировать revoke, scopes, rotation, audit.

## Кейс 3. Построить быструю threat model для сервиса опросов из `HW08`
### Активы
- аккаунты;
- пользовательские ответы;
- база данных;
- контейнеры;
- доступы админа и разработчиков.

### Точки входа
- web;
- auth flow;
- admin access;
- SSH;
- network ports;
- Docker runtime.

### Главные угрозы
- credential stuffing;
- SQL injection;
- слабое управление секретами;
- привилегированный удалённый доступ;
- утечка БД;
- DoS.

### Что делать дальше
- уточнить access model;
- вынести секреты из небезопасных конфигов;
- ограничить порты;
- настроить audit trail;
- определить backup/restore и patch policy.

## Вопросы для самопроверки
- Где заканчивается use case и начинается adapter?
- Почему identity нельзя сводить к одному JWT?
- Чем SAML полезен в B2B, несмотря на старость?
- Почему threat model должен включать не только код, но и admin access?

## Связанные заметки
- [[05 Чистая архитектура, слои, use cases и границы системы]]
- [[41 Моделирование угроз для веб-сервиса]]
- [[46 Аутентификация, авторизация, OAuth 2.0, OIDC, JWT, SAML, SSO]]
- [[47 Комплаенс и требования - GDPR, HIPAA, SOC 2]]
