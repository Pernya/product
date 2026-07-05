---
title: 10.3 Kubernetes, deployment и orchestration ML-сервисов
kind: tooling
module: MLOps
domain: ops
learning_stage: advanced
pm_value: high
source_pages: '4-23'
source_docs:
- 7-kubernetes.pdf
source_origin: BMSTU LMS
source_unit: Архитектор данных (Data Architect Pro)
depends_on:
- 10 MLOps и жизненный цикл модели
- 10.1 MLflow, CI-CD и monitoring
related:
- 10.2 Drift, bias, cold start и мониторинг продуктовых моделей
- Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/Контейнеры и платформы/31 Kubernetes - манифесты, kubectl и эксплуатация
status: draft
mastery: skimmed
date_created: 2026-07-03
tags:
- technical-product-management
- machine-learning
- mlops
- kubernetes
- orchestration
- serving
- bmstu
- review
- review/ops
- review/concepts
study_read: false
study_practiced: false
review_group: MLOps
review_interval_days: 0
completion_state_auto: not-started
---

# 10.3 Kubernetes, deployment и orchestration ML-сервисов

> [!summary]
> Kubernetes становится нужен в MLOps в тот момент, когда модель или связанный сервис выходят за пределы одного контейнера на одной машине. Он даёт orchestration-слой: rollout, scaling, self-healing, service discovery, config/secret separation и подключение persistent storage.

## Схема runtime-слоя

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

rectangle "Control plane\nAPI Server\nScheduler\nController Manager\netcd" as CP
rectangle "Deployment" as D
rectangle "ReplicaSet" as RS
rectangle "Pods" as P
rectangle "Service" as S
rectangle "Ingress" as I
rectangle "ConfigMap /\nSecret" as C
rectangle "PVC /\nPV" as V
rectangle "Worker node\nkubelet\nkube-proxy\ncontainer runtime" as W

CP --> D
CP --> W
D --> RS
RS --> P
W --> P
S --> P
I --> S
C --> P
V --> P
@enduml
```

## Где Kubernetes стоит в MLOps
- `MLflow` и registry отвечают на вопрос, какую версию модели мы выпускаем; Kubernetes отвечает на вопрос, как этот контейнеризированный сервис живёт в runtime.
- Он нужен, когда сервису недостаточно локального `Docker`: появились реплики, внешний трафик, конфигурация по окружениям, rollout без заметного простоя и устойчивость к падениям.
- Это execution substrate для inference API, platform-services и более высоких систем вроде `Kubeflow`, о котором уже говорится в [[10 MLOps и жизненный цикл модели]].

## Control plane и worker nodes
### Control plane
- `API Server` принимает команды и меняет состояние кластера.
- `Scheduler` решает, на какую ноду посадить под.
- `Controller Manager` следит, чтобы фактическое состояние совпадало с желаемым.
- `etcd` хранит cluster state.

### Worker node
- `kubelet` запускает и обслуживает поды на конкретной ноде.
- `kube-proxy` ведёт сетевой трафик к сервисам.
- `container runtime` реально стартует контейнеры.

Практический смысл: control plane формулирует и удерживает desired state, а worker nodes исполняют этот контракт.

## Объекты, которые важно не путать

| Объект | Что делает | Что это значит для TPM |
| --- | --- | --- |
| `Pod` | минимальная единица развертывания, внутри которой живут один или несколько контейнеров | под не равен приложению целиком; это runtime-unit |
| `ReplicaSet` | поддерживает нужное число одинаковых подов | это базовый слой отказоустойчивости и scale-out |
| `Deployment` | декларативно управляет rollout и rollback | именно здесь живёт версия сервиса и число реплик |
| `Service` | даёт стабильный адрес и балансирует трафик между подами | без него адреса подов эфемерны и неудобны для integration |
| `Ingress` | публикует внешний HTTP/HTTPS-доступ и маршрутизацию | это слой входа трафика в приложение |
| `ConfigMap` / `Secret` | отделяют конфигурацию и чувствительные данные от образа | конфиг не должен быть жёстко запечён в контейнер |
| `Volume` / `PV` / `PVC` | добавляют persistent storage поверх эфемерных подов | состояние и данные нельзя оставлять только в файловой системе контейнера |
| `Namespace` | изолирует ресурсы по логическим контурам | помогает разводить окружения, команды и права доступа, хотя в source этот слой раскрыт поверхностно |

## Практический путь из source
Source даёт простой operational flow:

```text
Minikube / kubeadm / managed cluster
  -> pod.yaml
  -> kubectl apply -f pod.yaml
  -> kubectl get pods
  -> deployment.yaml (replicas = n)
  -> service.yaml
  -> ingress.yaml
  -> pvc + pod-with-pvc.yaml
```

Это не полный production-manual, но хороший базовый каркас:
- сначала поднимается кластер;
- затем описывается workload в YAML;
- потом добавляются scaling, stable networking и storage.

## Почему это важно техпродакту
- rollout новой версии модели или inference API перестаёт быть ручной операцией на одном сервере;
- появляется управляемое масштабирование по репликам и более предсказуемая отказоустойчивость;
- конфиги, секреты и storage становятся отдельными архитектурными решениями, а не случайным набором env vars и локальных файлов;
- Kubernetes хорошо показывает, где заканчивается "модель в ноутбуке" и начинается реальный production runtime.

## Что обязан спросить TPM
- какой именно объект считается unit of release: `Pod`, `Deployment` или platform-pipeline поверх них;
- как сервис публикуется наружу и где проходит граница `Service` / `Ingress`;
- что должно переживать рестарт пода и где лежит persistent storage;
- какие параметры вынесены в `ConfigMap`, а какие в `Secret`;
- как выглядит rollback и кто запускает его при проблемном релизе;
- масштабирование здесь ручное через `replicas` или есть отдельная policy/metrics-layer.

## Границы этого source
- OCR почти не раскрыл содержимое слайда `Namespaces`;
- обзорная архитектурная схема упомянута, но не детализирована текстом;
- нет YAML-примеров на уровне полей;
- не обсуждаются `probes`, `requests/limits`, `RBAC`, `NetworkPolicy` и наблюдаемость.

Поэтому эту заметку лучше читать как MLOps-facing обзор кластера, а низкоуровневую эксплуатацию добирать через [[Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/Контейнеры и платформы/31 Kubernetes - манифесты, kubectl и эксплуатация]].

## Источники
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/07 Capture Drafts/2026/07/material raw - презентации-преподаватель-мизгирев-лс-kubernetes-файл|BMSTU raw capture: Kubernetes]]
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/_source/lectures/bmstu-data-arch/2026/07/презентации-преподаватель-мизгирев-лс-kubernetes-файл/7-kubernetes.pdf|7-kubernetes.pdf]]

## Связанные заметки
- [[10 MLOps и жизненный цикл модели]]
- [[10.1 MLflow, CI-CD и monitoring]]
- [[10.2 Drift, bias, cold start и мониторинг продуктовых моделей]]
- [[Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/Контейнеры и платформы/31 Kubernetes - манифесты, kubectl и эксплуатация]]
