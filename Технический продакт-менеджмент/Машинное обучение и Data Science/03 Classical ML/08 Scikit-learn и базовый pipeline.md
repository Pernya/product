---
title: "08 Scikit-learn и базовый pipeline"
kind: "tooling"
module: "Classical ML"
domain: "ml"
learning_stage: "core"
pm_value: "high"
source_pages: "4-5, 8-13"
source_docs:
  - "06 Scikit-learn.pdf"
depends_on:
  - "07 Классический ML - карта методов"
  - "04 Python-библиотеки для анализа данных и ML"
  - "06 Подготовка выборки и качество данных"
tags:
  - "technical-product-management"
  - "machine-learning"
  - "sklearn"
  - "pipeline"
---

# 08 Scikit-learn и базовый pipeline

> [!summary]
> Scikit-learn - это рабочий конвейер классического ML в Python: datasets -> preprocessing -> train/test split -> model -> metrics -> ensembles/cluster/decomposition.

## Зачем это техпродакту
- Нужен для понимания базового machine learning workflow и артефактов, которые команда должна показывать на каждом шаге.
- Позволяет читать кодовые прототипы и правильно задавать вопросы про split, metric, baseline и reproducibility.

## Смысл заметки
- sklearn собирает типовой pipeline: подготовка данных, разбиение, обучение, оценка и сравнение моделей.
- В материалах отдельно выделены datasets, preprocessing, model_selection, linear models, metrics, ensembles, clustering, PCA.
- Для TPM главное не запомнить API, а понимать, какой этап за что отвечает и где рождаются продуктовые риски.

## Как применять
- На review модели спрашивай: как делался split, какая baseline, какие метрики, какие допущения в preprocessing.
- Требуй воспроизводимый pipeline, а не разрозненные notebook-ячейки.
- Если модель сравнивается с другими, должна быть единая схема данных, split и метрик.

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
- [[10 MLOps и жизненный цикл модели]]
