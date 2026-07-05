---
title: "79.P2 Boston housing - EDA, regression и MAE"
kind: "practice"
module: "Наука о данных для бизнеса"
domain: "product-analytics"
course: "Наука о данных для бизнеса"
learning_stage: "applied"
pm_value: "high"
status: "active"
generated_by: "codex-capture-integration-2026-07-04"
source_origin: "HSE iSpring"
source_unit: "Boston housing seminar assignment"
source_docs:
  - "Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/09 Capture Drafts/2026/07/material raw - дополнительные-материалы-boston-housing2-rupdf.md"
  - "Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/09 Capture Drafts/2026/07/material raw - задания-задание-для-семинара-4-boston-housing.md"
tags:
  - technical-product-management
  - hse
  - data-science
  - regression
  - homework
  - product-analytics
study_read: false
study_practiced: false
study_repeated: false
practice_done: false
review_count: 0
completion_state_auto: "not-started"
---

# 79.P2 Boston housing - EDA, regression и MAE

> [!summary]
> `Boston housing` в этом курсе нужен как компактный end-to-end кейс по регрессии: от `EDA` и проверки линейности до сравнения нескольких моделей по `MAE` на тесте и отдельной оценки влияния выбросов на train.

## Навигация
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Наука о данных для бизнеса/00 Навигация/79 ВШЭ - Наука о данных для бизнеса|79 ВШЭ - DS для бизнеса]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Наука о данных для бизнеса/01 Концепты/79.2 Regression for business - model quality, overfitting, feature design и regularization|79.2 Regression for business]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Наука о данных для бизнеса/02 Практика/79.P1 Практика и домашние задания - DS use cases|79.P1 DS use cases]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/09 Capture Drafts/2026/07/material raw - дополнительные-материалы-boston-housing2-rupdf|raw capture Boston housing]]
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/Практика и экзамен/11.6 Корреляция, регрессия и метрики модели|11.6 Корреляция, регрессия и метрики модели]]

## Case at a glance

| Block | What is fixed by the assignment |
|---|---|
| Dataset | `boston_housing.xlsx` |
| Grain | одна строка = один `census tract` в Бостоне |
| Target | `MEDV` — медианная стоимость частного дома в районе |
| Main metric | `MAE` на тестовой выборке |
| Required work | `EDA`, сравнение нескольких моделей, проверка нелинейностей и взаимодействий |
| Separate experiment | очистка выбросов только в train и повторная проверка на исходном test |

## Output contract

| Deliverable block | What must be present |
|---|---|
| Data audit | пропуски, выбросы, подозрительные распределения, оговорки по качеству данных |
| Dependence analysis | графики и количественные проверки связи предикторов с `MEDV` |
| Modeling options | несколько моделей с разными признаками, формой зависимости или алгоритмом |
| Selection rule | почему выбрана именно эта модель, а не самая сложная |
| Final evaluation | `MAE` на test в исходной шкале `MEDV` |
| Outlier comparison | изменился ли `MAE` после очистки train от выбросов |

## Work sequence

### 1. Audit the data first
- проверить пропуски, экстремальные значения и распределения;
- зафиксировать, какие признаки выглядят линейными, а какие нет;
- не начинать подбор модели до понимания качества данных.

### 2. Build a defensible baseline
- начать с простой регрессионной модели;
- выбрать небольшой логичный набор признаков;
- зафиксировать baseline `MAE`, чтобы было с чем сравнивать усложнение.

### 3. Expand only with a reason
- добавлять нелинейности, если графики или остатки показывают излом;
- добавлять interaction terms, если эффект одного признака меняется в зависимости от другого;
- сравнивать модели не по красоте формулы, а по способности улучшить test `MAE`.

### 4. Keep evaluation honest
- train/test split делается до финального выбора модели;
- если target трансформирован, прогноз возвращается к исходной шкале до расчета `MAE`;
- test set не используется для очистки, отбора выбросов или ручной подстройки.

### 5. Run the outlier pass separately
- выбросы удаляются или корректируются только в обучающей части;
- затем модель обучается заново;
- эффект считается полезным только если test `MAE` реально улучшился.

## Questions this case should answer
- Какие признаки сильнее всего связаны с `MEDV`, и линейна ли эта связь?
- Дают ли взаимодействия и нелинейности выигрыш против baseline?
- Не переобучается ли более сложная модель на train?
- Помогает ли очистка выбросов, или она лишь улучшает картинку на обучении?
- Сохраняется ли качество после возврата target в исходную шкалу?

## Common traps
- выбирать модель по train `R^2`, а не по test `MAE`;
- забыть сделать inverse transform target перед сравнением;
- очищать выбросы в test и тем самым искажать честную проверку;
- сравнивать модели без зафиксированного baseline;
- не объяснять, почему конкретные признаки или взаимодействия вообще попали в модель.

## 2-minute start

1. Назови `MEDV` target и зафиксируй grain датасета.
2. Сделай `EDA` и выпиши 2-3 главных риска качества данных.
3. Построй baseline regression и сохрани его test `MAE`.
4. Добавь один осмысленный nonlinear или interaction вариант и сравни результат.

## Finish checklist

- [ ] Есть `EDA` с пропусками, выбросами и формой зависимостей.
- [ ] Есть baseline и хотя бы несколько альтернативных моделей.
- [ ] Лучшая модель выбрана по test `MAE`, а не по train fit.
- [ ] Если target преобразовывался, `MAE` посчитан после обратного преобразования.
- [ ] Очистка выбросов затронула только train.
- [ ] Есть вывод: помогла ли более сложная модель и помогла ли очистка данных.
