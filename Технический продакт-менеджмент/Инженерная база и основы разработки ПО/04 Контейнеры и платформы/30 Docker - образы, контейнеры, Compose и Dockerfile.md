---
title: 30 Docker - образы, контейнеры, Compose и Dockerfile
kind: concept
module: Контейнеры и платформы
domain: software-engineering
learning_stage: core
pm_value: high
source_pages: ''
source_docs:
- mstu Dockerfile
- mstu docker-compose
- Downloads docker-compose files
- answers-main Dockerfile
depends_on:
- 11 Python-библиотеки и runtime-стек
related:
- 31 Kubernetes - манифесты, kubectl и эксплуатация
- 32 DevOps, CI-CD и операционная готовность
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- docker
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Контейнеры и платформы
review_interval_days: 0
completion_state_auto: not-started
---

# 30 Docker - образы, контейнеры, Compose и Dockerfile

> [!summary]
> Docker отвечает за упаковку приложения и зависимостей в переносимый артефакт. Для техпродакта это язык доставки: что именно входит в контейнер, как сервисы поднимаются вместе и где лежат эксплуатационные риски.

## Базовые сущности
- `Image` — шаблон, из которого запускаются контейнеры.
- `Container` — запущенный экземпляр image.
- `Dockerfile` — инструкция, как собрать image.
- `Docker Compose` — описание многоконтейнерной системы.
- `Volume` — персистентные данные.
- `Network` — как контейнеры общаются между собой.

## Что видно в твоих материалах
### Минимальный учебный стек
В `answers-main`:
- `Flask` приложение;
- `Postgres`;
- необязательный слой observability (`Loki`, `Grafana`).

### Production-like стек
В `mstu` и `Downloads/docker-compose_new.yaml`:
- `Postgres`
- `Redis master/replica/sentinel`
- `Kafka`
- `Docmost`
- `Grafana/Loki`
- API, worker, loadgen, docs automation

Это уже хороший пример реального platform thinking.

## Как читать Dockerfile
В `mstu/Dockerfile` есть важные паттерны:
- `ARG PYTHON_VERSION`
- `FROM python:${PYTHON_VERSION}-slim-bookworm`
- создание non-root пользователя `appuser`
- `COPY requirements.txt` и `pip install`
- `COPY --chown`
- `ENTRYPOINT` и `CMD`
- отдельные stage: `app`, `ocr`, `maintenance`, `docs`

Что это показывает:
- multi-stage build;
- разделение рантаймов под разные задачи;
- безопасность через non-root user;
- подготовка отдельного runtime для OCR и cron.

## Как читать docker-compose
Смотри по порядку:
1. какие сервисы есть;
2. какие зависимости между ними;
3. какие env vars нужны;
4. есть ли healthcheck;
5. где volumes;
6. какие порты проброшены наружу;
7. есть ли profiles для специальных режимов.

## Команды, которые нужно помнить
Из твоего `BASH_COMMANDS.md`:
```bash
docker compose up -d
docker compose up --build
docker compose ps
docker compose logs -f python-app
docker compose restart python-app
docker compose down
docker compose down -v
```

## Практические смыслы для техпродакта
- если сервис не поднимается, надо смотреть `logs`, `env`, `depends_on`, `healthcheck`;
- если данные пропадают, проверяй `volumes`;
- если приложение работает локально, но не в контейнере, почти всегда проблема в окружении, сетях, портах или путях;
- наличие нескольких compose profiles уже говорит о зрелости платформы.

## Что повторять
- `docker build`
- `docker compose up/down/logs/ps`
- `Dockerfile`
- `image / container / volume / network`
- `healthcheck`
- `ENTRYPOINT vs CMD`
