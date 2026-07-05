---
title: 10.1 MLflow, CI-CD и monitoring
kind: tooling
module: MLOps
domain: ops
learning_stage: core
pm_value: high
source_pages: 10-11, 14-15, 23
source_docs:
- 08 MLOps.pdf
depends_on:
- 10 MLOps и жизненный цикл модели
tags:
- technical-product-management
- machine-learning
- mlflow
- monitoring
- ci-cd
- ops
- review
- review/ops
- review/concepts
study_read: false
study_practiced: false
review_group: MLOps
review_interval_days: 0
completion_state_auto: not-started
---

# 10.1 MLflow, CI-CD и monitoring

> [!summary]
> MLflow и смежные MLOps-инструменты нужны для контроля экспериментов, версий моделей, автоматизации delivery и наблюдаемости в production. Главное здесь не “поднять ещё один tool”, а сделать lineage, rollout и rollback модели управляемыми так же дисциплинированно, как обычный software release.

## Схема MLflow delivery loop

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

rectangle "Experiment /\ntraining run" as Run
rectangle "MLflow tracking" as Tracking
rectangle "Model registry" as Registry
rectangle "CI-CD /\napproval / deploy" as Deploy
rectangle "Production\nmonitoring" as Monitor
rectangle "Retrain /\nnew run" as Retrain

Run --> Tracking
Tracking --> Registry
Registry --> Deploy
Deploy --> Monitor
Monitor --> Retrain
Retrain --> Run
@enduml
```

## Зачем это техпродакту
- Это делает ML-разработку управляемой: видно, какая модель была обучена, на каких данных, с какими метриками и когда ушла в production.
- Нужен, чтобы требовать traceability и reproducibility, а не только demo качества модели.

## Что на самом деле закрывает MLflow

| Слой | Что даёт | Что это меняет для продукта |
| --- | --- | --- |
| Experiment tracking | параметры, метрики, artifacts, runs | можно сравнить гипотезы, а не спорить по памяти |
| Lineage | связь model -> data -> code -> run | появляется audit trail и rollback logic |
| Model registry | staging / production кандидаты | релиз модели становится управляемым, а не “залили лучший checkpoint” |
| Serving handoff | packaging и release path | модель можно встроить в CI/CD и rollout discipline |

## Experiment lineage
Самый важный эффект MLflow - не просто хранение метрик, а восстановимость истории:
- какая версия данных использовалась;
- какие hyperparameters стояли;
- какой код обучал модель;
- какой artifact был зарегистрирован;
- почему именно эта версия ушла дальше.

Для TPM это означает, что спор “почему модель стала хуже” можно вести по фактам, а не по воспоминаниям команды.

## Model registry как release gate
Registry полезен, когда у модели есть стадии жизни:
- `candidate`;
- `staging`;
- `approved`;
- `production`;
- `archived`.

Тогда release модели становится похож на software release:
- есть критерии допуска;
- есть owner approval;
- есть release record;
- есть rollback target.

## CI/CD для моделей
Для ML CI/CD - это не просто деплой контейнера.

Нужно проверить:
- собрался ли training/inference artifact;
- проходят ли schema checks;
- не деградировали ли quality metrics относительно baseline;
- совместим ли serving image;
- можно ли безопасно выкатить новую версию.

### Типичные gates
- unit/integration checks;
- data contract validation;
- model metric threshold;
- packaging and image build;
- staging smoke inference;
- approval before production rollout.

## Rollout patterns
Production-model нельзя выкатывать только в режиме “replace and pray”.

### Shadow deployment
Новая модель считает параллельно, но её ответы ещё не влияют на продукт.
Хорошо для:
- проверки latency;
- сравнения предсказаний;
- диагностики drift между old/new model.

### Canary
Новая модель получает небольшую долю трафика.
Нужно, когда:
- есть online risk;
- важно быстро остановить rollout;
- можно сравнить сегменты и business signals.

### Full switch
Допустим только если:
- риск невысок;
- система проста;
- есть понятный rollback;
- эффект модели ограничен.

## Monitoring и alert design
Monitoring должен отвечать не на вопрос “сервис жив?”, а на вопрос “модель всё ещё годится для принятия решения?”.

Минимально полезно иметь:
- service health;
- input drift;
- prediction drift;
- business KPI around model;
- segment-level quality;
- alert thresholds и owner.

### Хороший alert
- привязан к действию;
- имеет owner;
- показывает severity;
- говорит, rollback, threshold-tune или investigate.

Плохой alert просто сообщает, что “что-то не так”, но не встраивается в operating process.

## Ownership model

| Зона | Кто обычно owner | Что нельзя оставлять без владельца |
| --- | --- | --- |
| Data pipeline | data / platform / ML engineer | schema changes, missingness, freshness |
| Experiment tracking | DS / ML engineer | качество run metadata и artifacts |
| Registry and release | ML engineer / platform / TPM | approval logic и stage transitions |
| Online monitoring | platform + ML + product | alert review, escalation, rollback decision |
| Business impact | product / TPM | decision about continue, iterate, stop |

## Что должен спросить TPM
- где хранится lineage от модели до данных и кода;
- кто approves promotion в production;
- какой rollout pattern используется;
- есть ли shadow/canary path;
- как выглядит rollback;
- какие online-alerts реально приводят к действию;
- кто отвечает за business readout после выкатки.

## Как применять
- Требуй, чтобы каждая production-кандидат модель имела trace до эксперимента и метрик.
- Связывай rollout новых моделей с процессом релизов, approval и обратной связью по качеству.
- Уточняй, где хранится feature schema, какие версии данных использованы и как откатывать неудачную модель.

## Типовые ошибки
- registry есть, но никто не использует stages как release gate;
- rollout происходит без shadow/canary там, где риск высокий;
- tracking хранит метрики, но не хранит достаточный context;
- alerting не привязано к owner и действию;
- rollback path теоретически существует, но не проверялся.

## Артефакты и результаты
- Experiment registry.
- Model registry и release log.
- Monitoring dashboards и alert policy.
- Rollout strategy note: shadow / canary / full switch.
- Ownership matrix по data/model/serving/business outcome.

## Предпосылки
- [[10 MLOps и жизненный цикл модели]]

## Инфографика и опорные слайды
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/mlops/p-10.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/mlops/p-11.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/mlops/p-14.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/mlops/p-15.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/mlops/p-23.png|900]]

## Источники
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/_source/08 MLOps.pdf|08 MLOps.pdf]]

## Связанные заметки
- [[10.2 Drift, bias, cold start и мониторинг продуктовых моделей]]
- [[12 Экзаменационный контур и CRISP-DM]]
- [[99 Вопросы для повторения]]
