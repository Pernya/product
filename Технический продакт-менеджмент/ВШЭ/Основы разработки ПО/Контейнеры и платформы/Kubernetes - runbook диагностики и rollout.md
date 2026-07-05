---
title: 34 Kubernetes - runbook диагностики и rollout
kind: method
module: Контейнеры и платформы
domain: software-engineering
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- kubernetes_runbook.rst
- mstu k8s README.md
depends_on:
- 31 Kubernetes - манифесты, kubectl и эксплуатация
related:
- 42 Release, smoke tests, load tests и incident response
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- kubernetes
- runbook
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Контейнеры и платформы
review_interval_days: 0
completion_state_auto: not-started
---

# 34 Kubernetes - runbook диагностики и rollout

> [!summary]
> Эта заметка превращает `kubectl`-команды в управляемую последовательность действий: bootstrap -> apply -> status -> logs -> networking -> rollout -> rollback.

## Схема диагностического runbook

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

rectangle "Bootstrap /\nnamespace / context" as Bootstrap
rectangle "Apply manifests" as Apply
rectangle "Status checks" as Status
rectangle "Describe /\nlogs" as Logs
rectangle "Networking /\nhealth" as Network
rectangle "Rollout decision" as Decision
rectangle "Continue rollout" as Continue
rectangle "Rollback" as Rollback

Bootstrap --> Apply
Apply --> Status
Status --> Logs
Logs --> Network
Network --> Decision
Decision --> Continue
Decision --> Rollback
@enduml
```

## Bootstrap
```bash
kubectl create namespace mstu --dry-run=client -o yaml | kubectl apply -f -
kubectl config set-context --current --namespace=mstu
```

## Apply по слоям
### Инфраструктура
```bash
kubectl apply -f k8s/infra-postgres.yaml
kubectl apply -f k8s/infra-redis.yaml
kubectl apply -f k8s/infra-kafka.yaml
```

### Приложение
```bash
kubectl apply -f k8s/api.yaml
kubectl apply -f k8s/workers.yaml
kubectl apply -f k8s/loadgen.yaml
```

### Альтернатива через kustomize
```bash
kubectl apply -k k8s
```

## Status checks
```bash
kubectl get pods -A
kubectl get svc -A
kubectl get deploy,sts,ds,job,cronjob -A
```

## Детальная диагностика
```bash
kubectl describe pod <pod-name> -n mstu
kubectl logs -f deploy/mstu-api -n mstu
kubectl logs -f <pod-name> -c <container-name> -n mstu
```

## Проверка сетевого доступа
```bash
kubectl port-forward svc/mstu-api 8000:80 -n mstu
curl -fsS http://localhost:8000/health
```

## Rollout и rollback
```bash
kubectl rollout status deploy/mstu-api -n mstu
kubectl rollout history deploy/mstu-api -n mstu
kubectl rollout undo deploy/mstu-api -n mstu
```

## Как думать во время инцидента
### Если pod не стартует
- смотри `describe`;
- проверь events;
- проверь initContainers;
- проверь секреты и config map.

### Если pod стартует, но не ready
- смотри probes;
- смотри зависимости: Kafka, Redis, Postgres;
- смотри env vars и network path.

### Если rollout завис
- смотри readiness;
- смотри image;
- смотри ресурсные лимиты;
- смотри несовместимость схемы/конфига.

## Главный навык
Для техпродакта важно не memorise все kubectl-команды, а держать порядок расследования: `status -> describe -> logs -> networking -> rollout decision`.
