---
title: 31 Kubernetes - манифесты, kubectl и эксплуатация
kind: concept
module: Контейнеры и платформы
domain: software-engineering
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- mstu/k8s
- mstu/BASH_COMMANDS.md
depends_on:
- 30 Docker - образы, контейнеры, Compose и Dockerfile
related:
- 32 DevOps, CI-CD и операционная готовность
- 41 Моделирование угроз для веб-сервиса
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- kubernetes
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Контейнеры и платформы
review_interval_days: 0
completion_state_auto: not-started
---

# 31 Kubernetes - манифесты, kubectl и эксплуатация

> [!summary]
> Kubernetes нужен, когда одного контейнера уже мало и требуется управляемый runtime для множества сервисов: деплой, масштабирование, service discovery, rolling updates, probes, secrets, config, cron jobs.

## Что есть в `mstu/k8s`
- `namespace.yaml`
- `configmap.yaml`
- `secret.yaml`
- `infra-postgres.yaml`
- `infra-redis.yaml`
- `infra-kafka.yaml`
- `api.yaml`
- `workers.yaml`
- `ingress.yaml`
- `hpa-api.yaml`
- `maintenance-cronjob.yaml`
- `kustomization.yaml`
- `kafka-init-job.yaml`

Это уже полноценный operational stack.

## Ключевые сущности Kubernetes
### Namespace
Изолирует контур ресурсов. У тебя это `mstu`.

### Deployment
Управляет replica set и rollout приложений. В `api.yaml` описан `mstu-api`.

### Service
Даёт стабильную точку доступа к подам внутри кластера. У тебя `ClusterIP` сервис `mstu-api`.

### Ingress
Публикует HTTP-маршруты наружу. В `ingress.yaml` трафик на `mstu.local` идёт в сервис `mstu-api`.

### HPA
`HorizontalPodAutoscaler` масштабирует deployment по CPU/Memory.

### ConfigMap / Secret
Разделяют конфиг и чувствительные данные.

### Job / CronJob
- `kafka-init-job` — единоразовая инициализация;
- `maintenance-cronjob` — периодические задачи.

## Что особенно важно видеть в манифестах
### Probes
В `api.yaml` есть:
- `startupProbe`
- `readinessProbe`
- `livenessProbe`

Смысл:
- `startup` — контейнер вообще поднялся;
- `readiness` — уже готов принимать трафик;
- `liveness` — не завис ли процесс.

### Resources
Есть `requests` и `limits`. Это язык переговоров о ресурсах между приложением и кластером.

### Init containers
У тебя есть `wait-for-kafka-redis`, который ждёт внешние зависимости до старта API.

### HPA
В `hpa-api.yaml` задано авто-масштабирование от `1` до `5` реплик по CPU и памяти.

## Базовые команды
Из твоих локальных материалов:
```bash
kubectl apply -k k8s
kubectl apply -f k8s/kafka-init-job.yaml
kubectl get pods -A
kubectl get svc -A
kubectl logs -f deploy/mstu-api -n mstu
kubectl rollout status deploy/mstu-api -n mstu
kubectl rollout undo deploy/mstu-api -n mstu
```

## Когда техпродакту это критично
- релиз не проходит и нужно понять, на каком слое проблема;
- сервис запущен, но не готов принимать трафик;
- система плохо масштабируется;
- меняются env vars / secrets / конфиги;
- нужно понять, как rollout, rollback и autoscaling влияют на delivery risk.

## Что повторять
- `Deployment`
- `Service`
- `Ingress`
- `ConfigMap`
- `Secret`
- `HPA`
- `Job / CronJob`
- `kubectl apply/get/logs/rollout`
