---
title: 12.1 Практикум по classical ML, RNN и lifecycle моделей
kind: practice
module: Практика и экзамен
domain: ml
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- Домашнее задание №3 от 2026.03.10 - ML и Рекур. сети
- Radaev_Классика_ДЗ.ipynb
- 2026-03-10_гр.16540_Семенова Дарья_Рекуррентные_сети_.ipynb
source_origin: Central University
source_unit: HW03
depends_on:
- 08.4 Бизнес-интерпретация метрик модели - precision, recall, ROC-AUC и цена ошибки
- 09.2 RNN, GAN и трансформеры
- 10.2 Drift, bias, cold start и мониторинг продуктовых моделей
related:
- 12 Экзаменационный контур и CRISP-DM
status: evergreen
mastery: learning
date_created: 2026-04-19
tags:
- technical-product-management
- machine-learning
- practice
- classical-ml
- rnn
- lifecycle
- ml
- review
- review/ml
- review/concepts
study_read: false
study_practiced: false
review_group: Практика и экзамен
review_interval_days: 0
completion_state_auto: not-started
---

# 12.1 Практикум по classical ML, RNN и lifecycle моделей

> [!summary]
> Этот практикум связывает CU-homework с реальным PM-thinking: не просто обучить модель, а понять, какую задачу она решает, как её метрики переводятся в продукт, и что нужно сделать, чтобы модель пережила релиз.

## Схема ML-practice loop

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

rectangle "Task /\ntarget /\npolicy question" as Task
rectangle "Offline model:\nsplit / metrics /\nthreshold" as Offline
rectangle "Online policy:\naction / cost /\nowner" as Policy
rectangle "Deploy /\nmonitoring" as Deploy
rectangle "Drift /\nretrain /\nrollback" as Drift

Task --> Offline
Offline --> Policy
Policy --> Deploy
Deploy --> Drift
Drift --> Task
@enduml
```

## Кейс 1. Churn classification из `HW03`
### Что было в ноутбуке
- подготовка churn dataset;
- очистка `TotalCharges`;
- train/test split;
- Logistic Regression и Random Forest;
- accuracy / precision / recall / F1 / confusion matrix.

### Что должен понять техпрод
- цель не в том, чтобы “получить лучший accuracy”;
- цель в том, чтобы определить policy: кого и как удерживать.

### Задание
Сформулируй:
1. кто positive class;
2. что дороже: FP или FN;
3. какой threshold имеет смысл;
4. что будет online-success metric.

### Решение
Positive class: клиент, который уйдёт.

Чаще всего:
- `FN` дорогой, потому что мы теряем клиента;
- `FP` тоже стоит денег, если retention offer дорогой.

Значит:
- threshold выбирается не по максимальному accuracy, а по expected value;
- online metric может быть uplift в retained revenue или saved churn.

## Кейс 2. RNN для временного ряда
### Что было в ноутбуке
- загрузка исторических цен `GOOGL`;
- нормализация;
- окно `WINDOW = 60`;
- LSTM + Dropout;
- предсказание цены закрытия.

### Что должен понять техпрод
- последовательностная модель требует дисциплины по окну, горизонту и lag;
- даже красивый график не гарантирует продуктовую полезность;
- для торгового или финансового продукта важна не только ошибка прогноза, но и decision policy.

### Вопросы
- что является target variable;
- какова частота обновления;
- как быстро стареет модель;
- кто и как будет использовать прогноз.

## Кейс 3. Lifecycle после релиза
### Сценарий
Модель churn запущена, но через 2 месяца retention-кампании перестали давать прошлый результат.

### Что делать
- проверить data drift;
- сравнить сегменты новых и старых пользователей;
- проверить calibration;
- посмотреть, не изменилась ли сама бизнес-логика retention offer;
- решить: threshold update, retrain или rollback.

## Мини-чеклист
- задача и target сформулированы;
- метрика модели переведена в policy;
- offline и online quality разделены;
- описан monitoring plan;
- есть owner и fallback.

## Связанные заметки
- [[08.4 Бизнес-интерпретация метрик модели - precision, recall, ROC-AUC и цена ошибки]]
- [[09.2 RNN, GAN и трансформеры]]
- [[10.2 Drift, bias, cold start и мониторинг продуктовых моделей]]
- [[12 Экзаменационный контур и CRISP-DM]]
