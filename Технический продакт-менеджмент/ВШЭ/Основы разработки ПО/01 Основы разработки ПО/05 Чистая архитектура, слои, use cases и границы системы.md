---
title: 05 Чистая архитектура, слои, use cases и границы системы
kind: architecture
module: Основы разработки ПО
domain: software-engineering
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- Домашнее задание №4 от 2026.03.21 - Чистая архитектура
- ДЗ__АВИТО__Хайретдинов.ipynb
source_origin: Central University
source_unit: HW04
depends_on:
- 01 SDLC - жизненный цикл разработки ПО
- 03 Архитектура систем - Монолит, Микросервисы, SOA
- 04 Архитектура API и интеграций - REST, GraphQL, gRPC
related:
- Технический продакт-менеджмент/Архитектура предприятия/04 Представления и домены/09.1 Solution architecture, clean architecture и bounded contexts
- 41 Моделирование угроз для веб-сервиса
- 66 Практикум по clean architecture, threat modeling и identity
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- clean-architecture
- ddd
- boundaries
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Основы разработки ПО
review_interval_days: 0
completion_state_auto: not-started
---

# 05 Чистая архитектура, слои, use cases и границы системы

> [!summary]
> Чистая архитектура нужна не для академической красоты, а чтобы держать систему управляемой по мере роста продукта. Для техпродакта это язык разговора о границах ответственности: где живёт бизнес-правило, где адаптер, где внешняя зависимость, где use case, а где технический шум, который не должен ломать логику продукта.

## Схема слоёв clean architecture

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

rectangle "Entities /\ncore domain" as Entities
rectangle "Use cases /\napplication rules" as UseCases
rectangle "Interface adapters:\ncontrollers / presenters /\nrepositories" as Adapters
rectangle "Frameworks & drivers:\nweb / DB / queue /\nfilesystem / HTTP" as Frameworks

Frameworks --> Adapters
Adapters --> UseCases
UseCases --> Entities
@enduml
```

## Откуда взят материал
Домашнее задание `HW04` по Central University было построено вокруг сервиса объявлений, где структура проекта явно разложена на:
- `domain/entities`;
- `domain/services`;
- `domain/usecases`;
- `adapters/repository`;
- `controllers`;
- `main.py`.

Это хороший учебный кейс, потому что он показывает не только правильный каркас, но и типичные слабые места:
- бизнес-логика начинает утекать в репозитории;
- SQL может писатьcя прямо строками через f-string;
- граница между application layer и delivery layer быстро размывается;
- use case начинает зависеть от инфраструктуры.

## Что такое clean architecture по сути
Clean architecture говорит: зависимости должны смотреть внутрь, к более устойчивым правилам системы.

Порядок слоёв обычно такой:
1. `Entities` и доменные модели.
2. `Use cases` и application rules.
3. `Interface adapters`: controllers, presenters, repositories.
4. `Frameworks and drivers`: веб-фреймворк, БД, очереди, файловая система, HTTP-клиенты.

Чем выше риск изменения, тем дальше слой должен находиться от core business rules.

### Главный принцип
Если завтра поменялась БД, HTTP-фреймворк или способ доставки, бизнес-правила не должны переписываться.

### Что это значит для PM
Техпродакту важно не просто знать термин, а уметь увидеть, где архитектура начинает разрушать скорость доставки:
- изменение маленькой бизнес-логики требует переписывать контроллеры, SQL и тесты сразу;
- команда не может изолированно проверить use case;
- любое новое интеграционное требование течёт по всему коду;
- невозможно отделить дефект бизнес-логики от дефекта инфраструктуры.

## Разбор по слоям
### 1. Entities
Это самые устойчивые понятия домена:
- пользователь;
- объявление;
- заказ;
- подписка;
- счёт;
- лимит;
- право доступа.

В `HW04` это были `User` и `Item`.

Хорошая entity:
- выражает инварианты;
- не знает про HTTP, ORM и таблицы;
- не зависит от Flask, FastAPI, Django, SQLite, PostgreSQL;
- описывает бизнес-смысл, а не transport format.

Плохой признак:
- entity содержит SQL;
- entity знает про request/response объекты;
- entity хранит флаги UI или технические поля доставки, которые не являются частью бизнес-сущности.

### 2. Use cases
Use case отвечает на вопрос: какое бизнес-действие выполняет система?

Примеры:
- регистрация пользователя;
- публикация объявления;
- покупка объявления;
- подтверждение оплаты;
- выдача роли;
- пересчёт тарифа.

В `HW04` были `login`, `register`, `make_advert`, `buy_item`.

Именно здесь фиксируется:
- входной контекст;
- бизнес-проверки;
- последовательность шагов;
- результат и ошибки.

Use case не должен решать:
- как именно открыть соединение с БД;
- как сериализовать JSON;
- как устроен HTTP endpoint;
- какие детали есть у Flask router.

### 3. Interface adapters
Здесь система соприкасается с внешним миром:
- controller принимает HTTP-запрос;
- repository переводит доменную операцию в запрос к БД;
- presenter собирает ответ для API или UI;
- consumer читает событие из очереди;
- gateway вызывает внешнюю систему.

Это переводчик между core-логикой и внешней средой.

Именно здесь живут:
- DTO;
- ORM models;
- SQL;
- mapping domain -> transport;
- mapping domain -> persistence.

### 4. Frameworks and drivers
Самый внешний слой:
- Flask / FastAPI / Django;
- PostgreSQL / SQLite / Redis;
- Kafka / RabbitMQ;
- Docker / Kubernetes;
- файловая система;
- облачные сервисы.

Это самый шумный и самый быстро меняющийся слой.

## Как читать кейс `HW04`
В домашнем задании структура уже была разложена правильно по папкам, но в самих репозиториях виден типичный риск: SQL строится через f-string.

Почему это важно:
- это путь к SQL injection;
- это смешение persistence detail и небезопасной string interpolation;
- это значит, что boundary есть, но quality boundary слабый.

Техпродакт должен видеть тут не только security issue, но и архитектурный smell:
- команда как будто знает про clean architecture;
- но интерфейсная граница ещё не доведена до production-grade дисциплины.

## Dependency rule
Главное правило:
- внутренние слои ничего не знают о внешних;
- внешние слои знают о внутренних.

То есть:
- controller может вызывать use case;
- repository реализует интерфейс, ожидаемый use case;
- use case не импортирует Flask app;
- entity не импортирует repository.

Если зависимость течёт обратно наружу, система становится хрупкой.

### Практическая формула
`Domain <- Application <- Adapters <- Frameworks`

## Границы системы и bounded contexts
Clean architecture полезна внутри отдельного сервиса, но техпродакту важно думать шире: как этот сервис вписан в общий ландшафт.

Надо различать:
- границы модулей внутри сервиса;
- границы сервисов между собой;
- границы доменов и bounded contexts.

Например:
- каталог объявлений;
- пользователи и identity;
- платежи;
- сообщения;
- аналитика.

Если команда пытается в одном сервисе держать все эти зоны без явных границ, то даже “чисто разложенный” код внутри папок не спасёт.

## Где именно clean architecture помогает продакту
### 1. Декомпозиция roadmap
Когда фича приходит в delivery, можно спросить:
- какие use cases меняются;
- какие сущности затронуты;
- нужны ли новые adapters;
- трогается ли инфраструктурный слой;
- какие контракты между модулями меняются.

### 2. Оценка влияния
Если изменение затрагивает только use case и не меняет adapters, риск ниже.
Если изменение тащит за собой новый persistence pattern, новые внешние интеграции и изменение delivery layer, риск выше.

### 3. Code review на уровне структуры
Даже без глубокого кодинга можно увидеть:
- всё смешано в одном controller;
- use case отсутствует;
- SQL живёт прямо в endpoint;
- в entity зашита логика инфраструктуры;
- тесты покрывают только e2e и не проверяют core rules отдельно.

## Типовые анти-паттерны
### Transaction script masquerading as architecture
Папки называются красиво, но внутри вся логика в контроллере или одном service-классе.

### God service
Один `UserService` начинает:
- регистрировать пользователя;
- выдавать токен;
- отправлять email;
- создавать billing profile;
- писать audit log.

### Shared database as false boundary
Сервисы формально разделены, но все читают и пишут одни и те же таблицы.

### Infrastructure leaks
Use case зависит от ORM model, конкретной таблицы, SQL dialect или HTTP exception.

## Что должен требовать техпродакт
Минимальный набор вопросов:
- где находятся use cases и как они отделены от delivery layer;
- какая entity и какой инвариант здесь ключевые;
- какой repository interface ожидает application layer;
- какие внешние зависимости можно поменять без переписывания core logic;
- как покрываются тестами use cases отдельно от инфраструктуры;
- где проходит граница между модульным монолитом и будущим сервисом.

## Когда этого достаточно, а когда нет
Чистая архитектура не требует сразу микросервисов.

Часто лучший путь:
- начать с модульного монолита;
- выделить domain boundaries;
- держать use cases и adapters отдельно;
- только потом выносить домены в отдельные сервисы, если это реально даёт выгоду.

Это гораздо лучше, чем “сразу микросервисы без дисциплины”.

## Артефакты
- context map модулей и bounded contexts;
- схема зависимостей слоёв;
- список use cases;
- repository contracts;
- quality checklist для security и testability.

## Связанные заметки
- [[03 Архитектура систем - Монолит, Микросервисы, SOA]]
- [[04 Архитектура API и интеграций - REST, GraphQL, gRPC]]
- [[41 Моделирование угроз для веб-сервиса]]
- [[Технический продакт-менеджмент/Архитектура предприятия/04 Представления и домены/09.1 Solution architecture, clean architecture и bounded contexts]]
- [[66 Практикум по clean architecture, threat modeling и identity]]
