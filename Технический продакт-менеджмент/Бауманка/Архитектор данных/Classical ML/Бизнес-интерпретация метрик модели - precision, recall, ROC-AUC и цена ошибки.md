---
title: 08.4 Бизнес-интерпретация метрик модели - precision, recall, ROC-AUC и цена ошибки
kind: method
module: Classical ML
domain: ml
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- Домашнее задание №3 от 2026.03.10 - ML и Рекур. сети
- Radaev_Классика_ДЗ.ipynb
- 06 Scikit-learn.pdf
source_origin: Central University
source_unit: HW03
depends_on:
- 08.2 Классификация и метрики
- 11.6 Корреляция, регрессия и метрики модели
related:
- 12.1 Практикум по classical ML, RNN и lifecycle моделей
- Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Эксперименты и причинность/31.2 Product ML, uplift и policy layer
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- machine-learning
- classification
- metrics
- business-impact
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

# 08.4 Бизнес-интерпретация метрик модели - precision, recall, ROC-AUC и цена ошибки

> [!summary]
> Модель почти никогда не внедряется ради самой метрики. Для техпродакта ключевой вопрос звучит так: как перевести quality metric модели в цену ошибок, пользовательский опыт, объём ручной работы и бизнес-эффект. Именно здесь ML перестаёт быть “моделькой в ноутбуке” и становится продуктовым решением.

## Откуда взят кейс
В `HW03` по classical ML использовался churn dataset:
- есть задача классификации;
- строятся модели вроде Logistic Regression и Random Forest;
- считаются accuracy, precision, recall, F1, confusion matrix.

Это хороший реальный учебный кейс, потому что churn-предсказание почти всегда требует бизнес-интерпретации:
- какой класс считаем positive;
- кого будем удерживать;
- сколько стоит интервенция;
- какую ошибку мы готовы принять.

## Confusion matrix как бизнес-объект
Любая бинарная классификация раскладывается на:
- `TP` — верно нашли положительный кейс;
- `FP` — ошибочно решили, что кейс положительный;
- `FN` — пропустили положительный кейс;
- `TN` — верно исключили отрицательный кейс.

Сама матрица нужна не ради матрицы, а чтобы понять последствия.

### Для churn-модели
Если positive class = “клиент уйдёт”:
- `TP`: мы правильно нашли клиента в риске;
- `FP`: мы зря потратили retention-акцию на того, кто и так бы остался;
- `FN`: мы не вмешались и потеряли клиента;
- `TN`: всё хорошо, ресурсы не потрачены.

## Precision
\[
Precision = \\frac{TP}{TP + FP}
\]

Показывает: насколько много ложных тревог среди тех, кого модель отметила как “positive”.

Важно, когда:
- интервенция дорогая;
- manual review ограничен;
- ошибка ложноположительного срабатывания стоит заметно.

Примеры:
- fraud review;
- expensive retention offer;
- premium moderation;
- ручная проверка заявки.

## Recall
\[
Recall = \\frac{TP}{TP + FN}
\]

Показывает: какую долю реально важных кейсов мы вообще находим.

Важно, когда:
- пропуск критичен;
- цена FN выше FP.

Примеры:
- medical risk;
- abuse detection;
- churn prevention при дорогом оттоке;
- аварийное обнаружение проблемы.

## F1-score
\[
F1 = 2 \\cdot \\frac{Precision \\cdot Recall}{Precision + Recall}
\]

Это компромисс между precision и recall, но он полезен только когда действительно нужны обе стороны.

Ограничение:
F1 не знает цену ошибки. Два продукта с разной экономикой могут иметь одинаковый F1, но противоположные оптимальные threshold policy.

## ROC-AUC
ROC-кривая показывает trade-off между:
- true positive rate;
- false positive rate.

`ROC-AUC` полезен как ranking-quality metric:
- насколько модель в среднем отделяет positive от negative.

Но ROC-AUC сам по себе не говорит:
- какой threshold выбрать;
- сколько реально будет ошибок при данном operating point;
- какой объём интервенции будет у команды.

## Precision-Recall curve
При сильном class imbalance часто полезнее думать именно через PR-кривую, потому что она ближе к operational reality:
- сколько тревог поднимем;
- сколько важного поймаем.

## Threshold как управленческий рычаг
Модель часто отдаёт вероятность, а не действие. Действие возникает только после threshold decision.

Например:
- `p(churn) > 0.7` -> дать retention offer;
- `0.4 < p(churn) <= 0.7` -> показать мягкий nudging;
- `p(churn) <= 0.4` -> не вмешиваться.

Это уже policy layer, а не “чистая ML-метрика”.

## Перевод в бизнес-экономику
Чтобы интерпретировать модель правильно, нужно оценить expected value:
\[
EV = TP \\cdot Value_{save} - FP \\cdot Cost_{action} - FN \\cdot Cost_{miss}
\]

Если модель улучшает AUC, но приводит к слишком дорогому объёму FP, она может быть хуже для бизнеса.

## Что должен делать техпрод
- зафиксировать positive class;
- оценить цену FP и FN;
- понять, есть ли capacity constraint на ручную обработку;
- договориться, какой threshold соответствует бизнес-решению;
- отделить offline ranking quality от реального policy impact.

## Типичные ошибки
- выбирать accuracy на несбалансированных данных;
- обсуждать AUC как будто это бизнес KPI;
- не фиксировать threshold policy;
- сравнивать модели без cost model;
- забывать про calibration: вероятность 0.8 может быть плохо калибрована.

## Хорошие вопросы к ML-команде
- что positive class означает в продукте;
- какой threshold предлагается и почему;
- сколько кейсов попадёт в intervention queue;
- сколько стоит FP и FN;
- есть ли calibration check;
- как модель будет оцениваться online, а не только offline.

## Связанные заметки
- [[08.2 Классификация и метрики]]
- [[12.1 Практикум по classical ML, RNN и lifecycle моделей]]
- [[10 MLOps и жизненный цикл модели]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Эксперименты и причинность/31.2 Product ML, uplift и policy layer]]
