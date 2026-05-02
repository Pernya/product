---
title: 36 Docker и Kubernetes - типовые ошибки, анти-паттерны и разбор инцидентов
kind: practice
module: Контейнеры и платформы
domain: software-engineering
learning_stage: review
pm_value: high
source_pages: ''
source_docs:
- mstu Dockerfile
- mstu docker-compose
- mstu/k8s
- release_and_incident_runbook.rst
depends_on:
- 30 Docker - образы, контейнеры, Compose и Dockerfile
- 31 Kubernetes - манифесты, kubectl и эксплуатация
- 42 Release, smoke tests, load tests и incident response
related:
- 33 Docker Compose - runbook и диагностика
- 34 Kubernetes - runbook диагностики и rollout
status: review
mastery: practiced
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- docker
- kubernetes
- practice
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Контейнеры и платформы
review_interval_days: 0
completion_state_auto: not-started
---

# 36 Docker и Kubernetes - типовые ошибки, анти-паттерны и разбор инцидентов

> [!summary]
> Эта заметка нужна, чтобы видеть не только “как должно быть”, но и “как обычно ломается”: плохой Dockerfile, проброс секретов, отсутствие probes, проблемный rollout, несогласованные миграции и диагностика инцидента по слоям.

## Анти-паттерны в Docker
### 1. Запуск от `root`
Проблема:
- контейнер работает с повышенными правами;
- blast radius инцидента выше.

Лучше:
- отдельный пользователь вроде `appuser`;
- минимальные права на файлы и процессы.

### 2. Секреты baked into image
Проблема:
- пароль, токен или `.env` попали внутрь образа;
- их невозможно безопасно ротировать без rebuild;
- утечка образа == утечка секрета.

Лучше:
- передавать секреты через runtime-конфигурацию;
- в Kubernetes использовать `Secret`, а не hardcoded values.

### 3. Огромный image
Сигналы:
- медленная сборка;
- долгий pull;
- лишние пакеты;
- повышенная поверхность атаки.

Причины:
- нет multi-stage;
- не чистятся build-зависимости;
- копируется весь репозиторий без `.dockerignore`.

### 4. Нет `healthcheck`
Проблема:
- контейнер процессом жив, но сервис фактически мёртв;
- orchestration не умеет отличить “запущено” от “готово”.

### 5. Состояние хранится внутри контейнера
Проблема:
- при пересоздании контейнера теряются данные;
- среда становится неповторяемой.

Лучше:
- данные в volumes, object storage, БД, внешние сервисы.

## Анти-паттерны в Kubernetes
### 1. Использование `latest`
Проблема:
- невозможно однозначно понять, что именно выкатили;
- rollback становится неуправляемым.

Лучше:
- versioned tags или digest-pinned image.

### 2. Нет `readinessProbe`
Проблема:
- pod ещё не готов, но уже получает трафик;
- пользователи видят ошибки сразу после rollout.

### 3. Нет `requests` и `limits`
Проблема:
- scheduler не понимает реальный профиль ресурса;
- соседние сервисы начинают конкурировать хаотично;
- отладка деградаций становится грязной.

### 4. Схема БД несовместима с rollout
Проблема:
- новая версия приложения уже ждёт новый столбец;
- старая версия ещё работает по старому контракту.

Лучше:
- backward-compatible миграции;
- двухшаговые schema changes;
- отдельный migration plan в релизе.

### 5. Нет явного rollback-плана
Проблема:
- команда знает, как деплоить, но не знает, как быстро откатиться.

## Как диагностировать инцидент по слоям
### Шаг 1. Определи слой поломки
- приложение не стартует;
- стартует, но не готово;
- готово, но не отвечает наружу;
- отвечает, но логика ломается;
- отвечает, но система деградирует под нагрузкой.

### Шаг 2. Если это Docker/Compose
Смотри по порядку:
- `docker compose ps`
- `docker compose logs -f <service>`
- env vars;
- доступность зависимостей;
- volume mounts;
- открытые порты.

### Шаг 3. Если это Kubernetes
Смотри по порядку:
- `kubectl get pods -n mstu`
- `kubectl describe pod ...`
- `kubectl logs ...`
- `kubectl get events -n mstu`
- `kubectl rollout status deploy/...`

### Шаг 4. Если это не инфраструктура
Переходи к:
- миграциям;
- соединениям с БД;
- внешним API;
- бизнес-логике и данным.

## Короткие инцидентные кейсы
### Кейс 1. Pod Running, но сервис не работает
Симптом:
- `kubectl get pods` показывает `Running`;
- пользователи всё равно получают 503.

Вероятная причина:
- нет корректной `readinessProbe`, либо сервис не проходит health endpoint.

Как мыслить:
- Running != Ready;
- orchestration дал неверный operational signal.

### Кейс 2. После rollout начались ошибки в API
Симптом:
- rollout завершился;
- часть запросов падает на SQL-ошибках.

Вероятная причина:
- код уже использует новую схему, а миграция не применена или несовместима.

Вывод:
- релиз надо смотреть как `app + schema + config`, а не только как новый image.

### Кейс 3. Compose-стек локально работает у одного инженера и не работает у другого
Симптом:
- один запускает без проблем;
- второй ловит connection errors или missing file.

Вероятные причины:
- разные env vars;
- volume paths;
- локальные файлы не смонтированы;
- порт занят другим сервисом.

### Кейс 4. Автоскейлинг не помогает
Симптом:
- HPA добавляет pod, но latency не падает.

Возможные причины:
- bottleneck в БД;
- горячий shared resource;
- внешняя зависимость;
- приложение масштабируется горизонтально, а stateful слой нет.

## Красные флаги, которые техпродакт должен видеть
- “Секреты пока положили прямо в compose, потом поправим”
- “Тег образа всегда latest”
- “Проб нет, мы просто подождём пару минут после деплоя”
- “Миграция тяжёлая, но попробуем прямо в прайм-тайм”
- “Rollback не нужен, если что быстро поправим”

## Что повторять
- non-root container
- healthcheck / readiness / liveness
- versioned image tags
- requests / limits
- migration compatibility
- rollout / rollback
- incident by layers: image -> container -> pod -> service -> app -> DB
