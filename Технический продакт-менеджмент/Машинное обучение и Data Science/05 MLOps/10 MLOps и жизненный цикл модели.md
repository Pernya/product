---
title: 10 MLOps и жизненный цикл модели
kind: process
module: MLOps
domain: ops
learning_stage: core
pm_value: high
source_pages: 6, 8, 10-11, 13-15, 17
source_docs:
- 08 MLOps.pdf
- 12 Самоподготовка к экзамену 2026.pdf
depends_on:
- 08 Scikit-learn и базовый pipeline
- 09 Нейронные сети и deep learning
- 09.3 Инструменты разработки deep learning
tags:
- technical-product-management
- machine-learning
- mlops
- lifecycle
- production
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

# 10 MLOps и жизненный цикл модели

> [!summary]
> MLOps переводит модель из эксперимента в управляемый production lifecycle: разработка, развертывание, мониторинг, переобучение и контроль качества.

## Схема жизненного цикла модели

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

rectangle "Задача /\nданные" as Data
rectangle "Обучение" as Train
rectangle "Оценка" as Eval
rectangle "Registry /\nversioning" as Registry
rectangle "Deploy /\ninference" as Deploy
rectangle "Мониторинг /\ndrift" as Monitor
rectangle "Переобучение" as Retrain

Data --> Train
Train --> Eval
Eval --> Registry
Registry --> Deploy
Deploy --> Monitor
Monitor --> Retrain
Retrain --> Train
@enduml
```

## Зачем это техпродакту
- Без MLOps ML-продукт быстро деградирует: модели устаревают, pipeline ломаются, качество drift'ит, а команда теряет воспроизводимость.
- Это operational backbone для любой модели, которая влияет на пользователей или бизнес-процессы.

## Смысл заметки
- MLOps объединяет data scientists, ML engineers, infra и delivery в единый lifecycle.
- Материалы выделяют инфраструктуру, CI/CD, monitoring/logging, retraining и место MLOps в компании.
- Ключевая идея: production ML - это не просто deploy модели, а непрерывный цикл управления качеством и изменениями.

## От DevOps к MLOps
Бауманка правильно начинает с `DevOps`: если у команды нет культуры поставки, автоматизации и наблюдаемости, то зрелый MLOps-контур почти не из чего строить.

MLOps добавляет к DevOps ещё три больших слоя:
- данные;
- модель;
- experiment history.

То есть поддерживать надо уже не только код, но и dataset, артефакты модели, параметры запуска, мониторинг качества и retraining.

## Жизненный цикл модели как система
Полезная рабочая цепочка:

`задача -> данные -> обучение -> оценка -> регистрация -> развёртывание -> мониторинг -> переобучение`

Это означает, что production ML — не “модель после ноутбука”, а постоянно управляемая система.

## Основные области работы MLOps
Из слайдов можно выделить:
- взаимодействие с data scientists;
- настройку инфраструктуры;
- CI/CD для ML;
- logging/monitoring;
- continuous optimization;
- эксплуатационную поддержку модели.

## MLflow
Это одна из самых прикладных частей курса.

Что даёт `MLflow`:
- tracking runs;
- хранение параметров и метрик;
- сравнение экспериментов;
- артефакты;
- model registry.

Для TPM практический смысл:
- легче понять, какая версия модели и почему была выбрана;
- проще объяснить decision trail;
- можно вести управляемый release process.

## Kubeflow
Вторая важная платформа из бауманского блока.

Что важно:
- notebooks;
- pipelines;
- Katib для hyperparameter tuning;
- model registry;
- связь с Kubernetes.

Это уже уровень, где ML начинает опираться на platform engineering, а не только на локальные эксперименты.

## Monitoring и проблемы эксплуатации
Monitoring должен смотреть не только на “поднялся ли сервис”, но и на:
- входные данные;
- распределение предсказаний;
- drift;
- бизнес-эффект;
- retraining triggers.

## Главные вызовы
- сложность data management;
- инфраструктурная цена;
- compliance и regulation;
- reproducibility;
- ownership после релиза.

## Что обязан спросить TPM
- кто владеет моделью после релиза;
- как версионируются модели и эксперименты;
- где rollback path;
- когда происходит retraining;
- какой monitoring и кто на него смотрит.

## Частые ошибки
- думать, что deploy модели == MLOps;
- не хранить experiment history;
- не различать model issue и data issue;
- не иметь fallback/rollback;
- начинать думать об эксплуатации только после PoC.

## Как применять
- Закладывай MLOps-требования в scope продукта заранее, а не после proof of concept.
- Для production-models фиксируй versioning, rollout strategy, fallback, monitoring, retraining trigger и ownership.
- Оценивай latency, cost, explainability и compliance как first-class requirements.
- Если модель влияет на пользователя, считай MLOps частью продукта, а не внешним сервисом поддержки.

## Артефакты и результаты
- ML lifecycle map.
- Model versioning and release policy.
- Monitoring and retraining plan.
- Ownership matrix для data/model/pipeline/inference.

## Предпосылки
- [[08 Scikit-learn и базовый pipeline]]
- [[09 Нейронные сети и deep learning]]
- [[09.3 Инструменты разработки deep learning]]

## Инфографика и опорные слайды
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/mlops/p-06.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/mlops/p-08.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/mlops/p-10.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/mlops/p-11.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/mlops/p-13.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/mlops/p-14.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/mlops/p-15.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/mlops/p-17.png|900]]

![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/exam/p-13.png|900]]

## Источники
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/_source/08 MLOps.pdf|08 MLOps.pdf]]
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/_source/12 Самоподготовка к экзамену 2026.pdf|12 Самоподготовка к экзамену 2026.pdf]]

## Связанные заметки
- [[10.1 MLflow, CI-CD и monitoring]]
- [[10.3 Kubernetes, deployment и orchestration ML-сервисов]]
- [[10.2 Drift, bias, cold start и мониторинг продуктовых моделей]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/04 Контейнеры и платформы/31 Kubernetes - манифесты, kubectl и эксплуатация]]
- [[12 Экзаменационный контур и CRISP-DM]]
- [[99 Вопросы для повторения]]
