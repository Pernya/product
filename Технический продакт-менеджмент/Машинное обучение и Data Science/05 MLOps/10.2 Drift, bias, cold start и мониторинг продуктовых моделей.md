---
title: 10.2 Drift, bias, cold start и мониторинг продуктовых моделей
kind: process
module: MLOps
domain: ops
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- 08 MLOps.pdf
- Домашнее задание №3 от 2026.03.10 - ML и Рекур. сети
source_origin: Central University
source_unit: HW03 / target-architecture
depends_on:
- 10 MLOps и жизненный цикл модели
- 10.1 MLflow, CI-CD и monitoring
related:
- 08.4 Бизнес-интерпретация метрик модели - precision, recall, ROC-AUC и цена ошибки
- 09.4 GenAI, LLM, RAG, prompt engineering и fine-tuning
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- machine-learning
- mlops
- drift
- bias
- cold-start
- monitoring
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

# 10.2 Drift, bias, cold start и мониторинг продуктовых моделей

> [!summary]
> Production ML ломается не только из-за плохой модели, а из-за изменения среды, данных, пользователей и самого продукта. Поэтому техпродакту нужно мыслить не моделью в момент релиза, а контуром: training -> rollout -> monitoring -> diagnosis -> retraining -> policy update.

## Какие проблемы здесь живут
### Data drift
Распределение входных данных меняется:
- меняется аудитория;
- меняется сезонность;
- обновился продуктовый сценарий;
- источник данных начал логировать по-другому.

### Concept drift
Связь между признаками и целью изменилась:
- то, что означало churn вчера, перестало означать churn сегодня;
- антифрод-паттерны эволюционировали;
- рынок поменялся;
- пользователи адаптировались к продукту.

### Model bias
Модель систематически хуже работает для части сегментов:
- регионы;
- устройства;
- языки;
- новые vs старые пользователи;
- редкие классы.

### Cold start
Недостаточно сигнала для:
- нового пользователя;
- нового товара;
- нового документа;
- нового сегмента;
- нового рынка.

## Почему это важно техпродакту
Без этого продукта не получится управлять качеством после релиза:
- модель формально “в проде”;
- но реальный эффект падает;
- команда долго не понимает, где проблема;
- бизнес считает, что ML “не работает”.

## Drift на практике
### Признаки drift
- доля классов изменилась;
- важные признаки ушли за training range;
- выросла доля missing values;
- online precision/recall просели;
- calibration ухудшилась;
- бизнес-метрика падает при стабильном offline-score.

### Что мониторить
- input distributions;
- prediction distributions;
- outcome lag;
- calibration;
- segment-level metrics;
- latency and cost;
- alert volume;
- intervention conversion.

## Bias и fairness
Bias нельзя сводить к абстрактной этике. Это ещё и качество продукта:
- одни пользователи получают хуже прогнозы;
- одни продавцы чаще режутся модерацией;
- один сегмент хуже обслуживается рекомендациями.

Техпрод должен понимать:
- по каким сегментам нужна сегментная метрика;
- где допустима разница, а где нет;
- какие признаки запрещены или чувствительны;
- кто принимает решение об acceptable harm.

## Cold start
Очень частая проблема для:
- recommenders;
- ranking;
- churn/LTV;
- marketplace supply;
- GenAI knowledge systems.

Типовые стратегии:
- heuristics fallback;
- popularity prior;
- onboarding questionnaire;
- metadata-based initialization;
- active learning / exploration;
- human-in-the-loop bootstrap.

## Monitoring как product system
Monitoring нужен не только дата-сайентисту. Он должен вести к действию:
- retrain;
- rollback;
- threshold update;
- policy switch;
- сегментный override;
- временный fallback на правила.

Поэтому monitoring plan должен включать:
- owner;
- thresholds;
- review cadence;
- escalation path;
- rollback path.

## Что спрашивать у ML-команды
- какие признаки критичны для drift detection;
- как быстро появляется ground truth;
- какие сегменты мониторятся отдельно;
- какой fallback при деградации;
- как решается cold start;
- как и когда модель retrain-ится;
- где хранится история моделей и rollout decisions.

## Типичные ошибки
- смотреть только на offline metrics;
- не строить segment-level monitoring;
- путать data drift и concept drift;
- не иметь fallback на холодный старт;
- не определять, кто owner monitoring decision;
- считать, что retraining автоматически решает всё.

## Связанные заметки
- [[10 MLOps и жизненный цикл модели]]
- [[10.1 MLflow, CI-CD и monitoring]]
- [[09.4 GenAI, LLM, RAG, prompt engineering и fine-tuning]]
- [[08.4 Бизнес-интерпретация метрик модели - precision, recall, ROC-AUC и цена ошибки]]
