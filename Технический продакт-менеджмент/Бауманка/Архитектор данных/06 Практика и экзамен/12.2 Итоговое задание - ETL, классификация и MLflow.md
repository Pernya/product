---
title: 12.2 Итоговое задание - ETL, классификация и MLflow
kind: practice
module: Практика и экзамен
domain: ml
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- итоговое-задание-по-курсу.pdf
source_origin: BMSTU LMS
source_unit: Архитектор данных (Data Architect Pro)
depends_on:
- 06 Подготовка выборки и качество данных
- 08.2 Классификация и метрики
- 10 MLOps и жизненный цикл модели
- 10.1 MLflow, CI-CD и monitoring
- 12 Экзаменационный контур и CRISP-DM
related:
- 12.1 Практикум по classical ML, RNN и lifecycle моделей
status: draft
mastery: skimmed
date_created: 2026-07-03
tags:
- technical-product-management
- machine-learning
- practice
- exam
- etl
- mlflow
- classification
- bmstu
- review
- review/ml
- review/concepts
study_read: false
study_practiced: false
review_group: Практика и экзамен
review_interval_days: 0
completion_state_auto: not-started
---

# 12.2 Итоговое задание - ETL, классификация и MLflow

> [!summary]
> Этот draft переводит итоговое задание Бауманки из формулировки `объединить модули` в понятный capstone contract: собрать единый `ETL + ML` пайплайн, вести данные через `staging` и `dwh`, обучить классификатор по `order_status`, зарегистрировать модель в `MLflow`, записать предсказания в БД и описать всё это в документации.

## Схема итогового пайплайна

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

rectangle "Raw source\n data" as Raw
rectangle "Web parsing /\nexternal data" as Web
rectangle "Staging DB" as Staging
rectangle "DWH tables" as Dwh
rectangle "Feature dataset" as Features
rectangle "Train/Test split" as Split
rectangle "Training + metrics" as Train
rectangle "MLflow\nModel Registry" as Registry
rectangle "Batch inference" as Infer
rectangle "Predictions DB" as Pred
rectangle "Docs /\nrunbook" as Docs

Raw --> Staging
Web --> Staging
Staging --> Dwh
Dwh --> Features
Features --> Split
Split --> Train
Train --> Registry
Registry --> Infer
Split --> Infer
Infer --> Pred
Dwh --> Docs
Registry --> Docs
@enduml
```

## Что реально требует задание
- собрать отдельные упражнения курса в одну воспроизводимую систему, а не оставить их набором разрозненных модулей;
- зафиксировать основной target как `order_status`, то есть делать именно задачу классификации;
- сохранить промежуточные и финальные результаты в базе, а не только в ноутбуке или локальных файлах;
- использовать тот стек, который уже был в предыдущих заданиях курса;
- приложить документацию не как формальность, а как часть solution handoff.

## Функциональные требования
- загрузить исходные данные в БД и создать `staging`-слой;
- обработать данные и сохранить результат в БД с префиксом `dwh`;
- спарсить данные со страниц сайта и записать их в БД;
- разделить данные на `train` и `test`;
- обучить классификационную модель на `train`;
- снять метрики и зарегистрировать модель в `MLflow Model Registry`;
- взять модель из `MLflow`, сделать предсказания на тестовых данных и записать результат в БД;
- подготовить документацию по архитектуре, запуску и troubleshooting.

## Нефункциональные требования
- опираться на уже использованные язык и инструменты, чтобы решение было совместимо с course stack;
- обеспечить надёжную и эффективную обработку данных;
- предусмотреть работу с внешними сервисами, если они нужны для web-parsing или интеграции;
- оставить систему воспроизводимой: понятный запуск, понятный lineage, понятные точки отказа;
- не терять операционный контур: документация и способ восстановления после типовых проблем входят в определение готовности.

## Архитектурный контракт по слоям
| Слой | Что должен делать | Артефакт готовности |
| --- | --- | --- |
| Source + staging | принять исходные и внешние данные без потери traceability | raw/staging-таблицы, схема загрузки |
| Transformation + `dwh` | очистить и привести данные к устойчивому аналитическому виду | `dwh_*` таблицы или витрины |
| Feature / training | подготовить dataset, разделить на `train/test`, обучить модель | reproducible training script/notebook и отчёт по метрикам |
| Registry / inference | зарегистрировать модель и использовать версионированный artifact для предсказаний | запись в `MLflow Model Registry`, prediction table |
| Documentation | описать архитектуру, запуск и типовые сбои | README, схема пайплайна, troubleshooting section |

## Что отсюда должен понять техпродакт
- `capstone` проверяет не только знание ML-алгоритма, а способность собрать data engineering, ML и operational documentation в один delivery contour;
- `MLflow` здесь важен как release gate и traceability point, а не как декоративный tool;
- отдельные слои `staging` и `dwh` нужны, чтобы разграничить raw intake и business/analytic-ready state;
- критерий зрелости решения - не просто accuracy, а воспроизводимость, целостность пайплайна и читаемый handoff.

## Типовые риски и ошибки
- смешать `train` и `test` после feature engineering и получить leakage;
- не разделить raw/staging и `dwh`, из-за чего ломается lineage и повторный прогон;
- сохранять модель локально без registry и без понятной версии для inference;
- считать метрики, но не зафиксировать policy: какая модель допускается дальше;
- описать архитектуру компонентов, но не описать порядок запуска, входы/выходы и шаги восстановления после сбоя.

## Практический Q&A
### Вопрос
Почему `order_status` автоматически тянет за собой задачу классификации?

### Ответ
Потому что source прямо задаёт `order_status` как target column и отдельно требует `обучить модель классификации`. Значит речь идёт о предсказании дискретного статуса заказа, а не непрерывной величины.

### Вопрос
Зачем в задании одновременно `staging` и `dwh`?

### Ответ
Чтобы разделить raw-ingest и нормализованный аналитический слой. Это снижает хаос в пайплайне, помогает отлаживать преобразования и делает повторный запуск управляемым.

### Вопрос
Почему `MLflow Registry` нужен даже если предсказание делается только на `test`?

### Ответ
Registry здесь фиксирует reproducible handoff между train и inference. Иначе модель останется "той самой локальной версией", которую сложно повторить, сравнить и защитить на сдаче.

### Вопрос
Что остаётся недоопределённым в самом source?

### Ответ
Не заданы точные схемы таблиц, набор метрик, пороги качества, конкретный orchestration stack и список внешних страниц для парсинга. Это уже зона проектного решения исполнителя.

## Чеклист сдачи
- есть схема `raw -> staging -> dwh -> features -> model -> registry -> predictions`;
- исходные и внешние данные загружаются в БД;
- для `order_status` есть `train/test` split и отчёт по метрикам;
- модель зарегистрирована в `MLflow`, а не просто сохранена локально;
- предсказания тестового контура записываются обратно в БД;
- документация описывает архитектуру, запуск и типовые сбои.

## Источники
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/07 Capture Drafts/2026/07/material raw - итоговая-аттестация-итоговое-задание-файл|BMSTU raw capture: итоговое задание]]
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/_source/lectures/bmstu-data-arch/2026/07/итоговая-аттестация-итоговое-задание-файл/итоговое-задание-по-курсу.pdf|итоговое-задание-по-курсу.pdf]]

## Связанные заметки
- [[06 Подготовка выборки и качество данных]]
- [[08.2 Классификация и метрики]]
- [[10 MLOps и жизненный цикл модели]]
- [[10.1 MLflow, CI-CD и monitoring]]
- [[12 Экзаменационный контур и CRISP-DM]]
- [[12.1 Практикум по classical ML, RNN и lifecycle моделей]]
