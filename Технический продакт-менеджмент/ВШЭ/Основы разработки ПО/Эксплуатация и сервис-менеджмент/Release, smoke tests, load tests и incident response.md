---
title: 42 Release, smoke tests, load tests и incident response
kind: method
module: Эксплуатация и сервис-менеджмент
domain: software-engineering
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- release_and_incident_runbook.rst
- smoke.sh
- loadtest.sh
depends_on:
- 32 DevOps, CI-CD и операционная готовность
related:
- 40 ITSM и ITIL - сервисное управление и процессы
- 43 Наблюдаемость, health checks и operational signals
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- release
- incident
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Эксплуатация и сервис-менеджмент
review_interval_days: 0
completion_state_auto: not-started
---

# 42 Release, smoke tests, load tests и incident response

> [!summary]
> Здесь собран реальный operational ритм после разработки: что проверить перед релизом, что запустить сразу после выкладки и как действовать в первые 15 минут инцидента.

## Схема release и incident loop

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

rectangle "Release\nchecklist" as Checklist
rectangle "Deploy /\ntag / publish" as Deploy
rectangle "Smoke tests" as Smoke
rectangle "Load /\ncapacity check" as Load
rectangle "Operational\nsignals" as Signals
rectangle "Incident triage" as Triage
rectangle "Rollback /\nmitigation" as Mitigation
rectangle "Postmortem /\ncorrective actions" as Postmortem

Checklist --> Deploy
Deploy --> Smoke
Smoke --> Load
Load --> Signals
Signals --> Triage
Triage --> Mitigation
Mitigation --> Postmortem
@enduml
```

## Release checklist
Из `release_and_incident_runbook.rst`:
1. ветка чистая, CI зелёный;
2. документация собирается без warning;
3. smoke checks проходят;
4. документация публикуется;
5. тег и release фиксируются.

## Команды релиза
```bash
git status --short --branch
python3 scripts/generate_docs.py --clean --skip-html
python3 scripts/smoke.sh
python3 scripts/publish_to_docmost.py

git tag -a vX.Y.Z -m "Release vX.Y.Z"
git push origin main --tags
```

## Что делает `smoke.sh`
Скрипт:
- проверяет, что критичные сервисы running;
- проверяет `/health` и `/api/v2/health`;
- смотрит startup markers в логах consumers;
- фейлится, если ключевые части стека не готовы.

Это хороший паттерн для техпродакта:
- smoke test должен быть лёгким;
- должен ловить именно грубые релизные поломки;
- не должен быть медленным full regression suite.

## Что делает `loadtest.sh`
Скрипт:
- запускает headless Locust;
- настраивается через `USERS`, `SPAWN_RATE`, `DURATION`, `HOST`;
- требует, чтобы `python-app` уже был поднят.

Зачем это полезно:
- smoke отвечает на вопрос `жив ли сервис`;
- load test отвечает на вопрос `выдерживает ли сервис нагрузку`.

## Incident response: первые 15 минут
Из runbook:
1. определить blast radius;
2. собрать доказательства: health, container status, error logs;
3. быстро решить: rollback или mitigation.

## Fast triage commands
```bash
docker compose ps
docker compose logs --tail=200 python-app
docker compose logs --tail=200 kafka-broker1
docker compose logs --tail=200 postgres

curl -i http://localhost:8000/health
curl -i http://localhost:8000/readiness
```

## Kubernetes triage
```bash
kubectl get pods -n mstu
kubectl describe pod <pod-name> -n mstu
kubectl logs --tail=300 <pod-name> -n mstu
```

## Что документировать после инцидента
- что сломалось;
- кто пострадал;
- когда обнаружили;
- как реагировали;
- root cause;
- permanent corrective actions.
