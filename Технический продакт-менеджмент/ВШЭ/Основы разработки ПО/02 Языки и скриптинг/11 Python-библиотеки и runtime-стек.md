---
title: "11 Python-библиотеки и runtime-стек"
kind: "resource"
module: "Языки и скриптинг"
domain: "software-engineering"
learning_stage: "core"
pm_value: "high"
source_pages: ""
source_docs:
  - "mstu requirements.txt"
  - "mstu app imports"
depends_on:
  - "10 Python - синтаксис, функции, классы, тесты"
related:
  - "30 Docker - образы, контейнеры, Compose и Dockerfile"
  - "32 DevOps, CI-CD и операционная готовность"
status: "evergreen"
mastery: "understood"
date_created: 2026-04-19
tags:
  - technical-product-management
  - software-engineering
  - python
  - resource
---

# 11 Python-библиотеки и runtime-стек

> [!summary]
> Реальный Python-стек техпродукта надо понимать на уровне ролей библиотек: web framework, ASGI server, ORM, DB driver, cache client, queue client, auth, config, files, OCR и background jobs.

## Production-стек из `mstu`
В `requirements.txt` и реальных импортах проекта встречаются:
- `fastapi`
- `uvicorn`
- `sqlalchemy[asyncio]`
- `asyncpg`
- `alembic`
- `pydantic`
- `pydantic-settings`
- `redis`
- `aiokafka`
- `aiohttp`
- `jinja2`
- `firebase_admin`
- `python-jose`
- `passlib`
- `python-multipart`
- `aiofiles`
- в OCR-контуре: `pytesseract`, `opencv-python-headless`, `numpy`

## Как это разложить по ролям
### Web/API
- `FastAPI` — framework для API.
- `Uvicorn` — ASGI server, который реально поднимает приложение.

Связка:
`FastAPI` описывает маршруты и бизнес-логику, `Uvicorn` принимает HTTP-запросы.

### Данные
- `SQLAlchemy` — ORM / SQL toolkit.
- `asyncpg` — драйвер для PostgreSQL.
- `Alembic` — миграции схемы базы данных.

Смысл для техпродакта:
- если меняется модель данных, это почти всегда тянет миграции;
- миграции становятся частью release процесса.

### Конфигурация и модели
- `Pydantic` — валидация данных и схемы.
- `pydantic-settings` — конфиг из env vars и settings objects.

### Cache и messaging
- `redis` — кэш, очереди, временные данные, locks.
- `aiokafka` — асинхронная работа с Kafka.

### Auth и безопасность
- `passlib` — хеширование паролей.
- `python-jose` — работа с JWT и криптографией.
- `firebase_admin` — внешняя аутентификация/интеграция.

### Файлы и интеграции
- `aiofiles` — асинхронная работа с файлами.
- `python-multipart` — загрузка файлов через формы.
- `aiohttp` / `httpx` — внешние HTTP-запросы.
- `jinja2` — шаблоны.

### OCR и CV
- `pytesseract`, `opencv`, `numpy`, `paddleocr` — отдельный специализированный runtime для извлечения текста и обработки изображений.

## Как читать requirements.txt техпродакту
Смотри не на каждую строку отдельно, а на группы:
- как приложение принимает запрос;
- где хранит данные;
- чем кэширует;
- чем общается с очередью;
- как делает auth;
- где управляет конфигом;
- что понадобится контейнеру и CI/CD.

## Практический вывод
Если видишь в проекте одновременно `FastAPI + SQLAlchemy + Redis + Kafka + OCR`, значит:
- это уже не учебный pet-project;
- у системы есть API-контур, хранилище, кэш, события и фоновая обработка;
- требования к Docker/Kubernetes/observability здесь будут серьёзнее.

## Что повторять
- framework vs server
- ORM vs driver
- migration tool
- validation/config
- cache/broker
- auth libraries
- file/OCR stack
