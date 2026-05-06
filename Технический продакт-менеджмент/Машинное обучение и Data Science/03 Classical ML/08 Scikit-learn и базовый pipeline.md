---
title: 08 Scikit-learn и базовый pipeline
kind: tooling
module: Classical ML
domain: ml
learning_stage: core
pm_value: high
source_pages: 4-5, 8-13
source_docs:
- 06 Scikit-learn.pdf
depends_on:
- 07 Классический ML - карта методов
- 04 Python-библиотеки для анализа данных и ML
- 06 Подготовка выборки и качество данных
tags:
- technical-product-management
- machine-learning
- sklearn
- pipeline
- ml
- review
- review/ml
- review/concepts
study_read: false
study_practiced: false
review_group: Classical ML
review_interval_days: 0
completion_state_auto: not-started
---

# 08 Scikit-learn и базовый pipeline

> [!summary]
> Scikit-learn - это рабочий конвейер классического ML в Python: datasets -> preprocessing -> train/test split -> model -> metrics -> ensembles/cluster/decomposition.

## Схема sklearn pipeline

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

rectangle "Dataset" as Dataset
rectangle "Preprocessing" as Prep
rectangle "Train / test split" as Split
rectangle "Model fit" as Fit
rectangle "Metrics" as Metrics
rectangle "Baseline /\ncomparison" as Compare

Dataset --> Prep
Prep --> Split
Split --> Fit
Fit --> Metrics
Metrics --> Compare
@enduml
```

## Зачем это техпродакту
- Нужен для понимания базового machine learning workflow и артефактов, которые команда должна показывать на каждом шаге.
- Позволяет читать кодовые прототипы и правильно задавать вопросы про split, metric, baseline и reproducibility.

## Смысл заметки
- sklearn собирает типовой pipeline: подготовка данных, разбиение, обучение, оценка и сравнение моделей.
- В материалах отдельно выделены datasets, preprocessing, model_selection, linear models, metrics, ensembles, clustering, PCA.
- Для TPM главное не запомнить API, а понимать, какой этап за что отвечает и где рождаются продуктовые риски.

## Почему scikit-learn важен как стандарт
`scikit-learn` полезен не только как библиотека, а как дисциплина.

Он заставляет мыслить через последовательность:
- dataset;
- preprocessing;
- split;
- fit;
- evaluate;
- compare;
- reuse.

Это почти идеальный язык для общения TPM с data scientist на уровне baseline-моделей.

## Основные модули
### datasets
Нужен для загрузки готовых и учебных наборов данных, а также для стандартизированного старта эксперимента.

### preprocessing
Это слой масштабирования, кодирования, нормализации и приведения признаков к рабочему виду.

### model_selection
Один из самых критичных модулей, потому что именно здесь лежат:
- `train_test_split`;
- cross-validation;
- выбор параметров;
- честное сравнение моделей.

### metrics
Без него “модель работает” ничего не значит.

### ensembles, clustering, decomposition
Показывают, что classical ML — это не только линейная регрессия, а широкий класс методов для supervised и unsupervised задач.

## Как читать типичный sklearn workflow
1. Загружаем данные.
2. Приводим признаки к нужной форме.
3. Разделяем train/test.
4. Учим модель.
5. Считаем метрики.
6. Сравниваем с baseline.

Если хотя бы один из этих шагов скрыт в хаотичных notebook-ячейках, риск ошибки резко растёт.

## Что должен спрашивать TPM
- где baseline;
- как делался split;
- нет ли leakage;
- одинаковы ли правила сравнения моделей;
- как зафиксирован preprocessing;
- можно ли воспроизвести запуск.

## Частые ошибки
- считать качество на тех же данных, на которых учили модель;
- применять preprocessing так, что данные из test косвенно влияют на train;
- сравнивать модели на разных наборах;
- показывать только “лучшее число” без baseline.

## Как применять
- На review модели спрашивай: как делался split, какая baseline, какие метрики, какие допущения в preprocessing.
- Требуй воспроизводимый pipeline, а не разрозненные notebook-ячейки.
- Если модель сравнивается с другими, должна быть единая схема данных, split и метрик.
- Проси команду отдельно показать, что из прототипа уже похоже на production-ready pipeline, а что ещё чисто исследовательское.

## Артефакты и результаты
- Experiment notebook или pipeline.
- Train/test split spec.
- Baseline comparison table.
- Model evaluation report.

## Предпосылки
- [[07 Классический ML - карта методов]]
- [[04 Python-библиотеки для анализа данных и ML]]
- [[06 Подготовка выборки и качество данных]]

## Инфографика и опорные слайды
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/sklearn/p-04.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/sklearn/p-05.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/sklearn/p-08.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/sklearn/p-09.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/sklearn/p-10.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/sklearn/p-11.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/sklearn/p-12.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/sklearn/p-13.png|900]]

## Источники
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/_source/06 Scikit-learn.pdf|06 Scikit-learn.pdf]]

## Связанные заметки
- [[08.1 Регрессия и ошибки модели]]
- [[08.2 Классификация и метрики]]
- [[08.3 Кластеризация и уменьшение размерности]]
- [[08.4 Бизнес-интерпретация метрик модели - precision, recall, ROC-AUC и цена ошибки]]
- [[10 MLOps и жизненный цикл модели]]
