---
title: "79.P1 Практика и домашние задания - DS use cases"
kind: "practice"
module: "Наука о данных для бизнеса"
domain: "product-analytics"
learning_stage: "applied"
pm_value: "high"
status: "active"
generated_by: "codex-practice-sync-2026-06-25"
tags:
  - technical-product-management
  - data-science
  - homework
  - business-impact
study_read: false
study_practiced: false
study_repeated: false
practice_done: false
review_count: 0
completion_state_auto: "not-started"
---

# 79.P1 Практика и домашние задания - DS use cases

> [!summary]
> Практика дисциплины: не просто построить модель, а доказать, что DS-решение меняет бизнес-процесс, снижает ошибку решения или повышает экономический результат.

## Найденные артефакты пользователя
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Наука о данных для бизнеса/02 Практика/Артефакты ДЗ/Анализ_отклика_клиентов_банка_на_маркетинговую_кампанию_НоД26.pdf|Анализ_отклика_клиентов_банка_на_маркетинговую_кампанию_НоД26.pdf]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Наука о данных для бизнеса/02 Практика/Артефакты ДЗ/Кто купит новый продукт НоД.pdf|Кто купит новый продукт НоД.pdf]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Наука о данных для бизнеса/02 Практика/Артефакты ДЗ/Проект НоД 2026.pdf|Проект НоД 2026.pdf]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Наука о данных для бизнеса/02 Практика/Артефакты ДЗ/НОД.docx|НОД.docx]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Наука о данных для бизнеса/02 Практика/Артефакты ДЗ/НоД ДЗ1.ows|НоД ДЗ1.ows]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Наука о данных для бизнеса/02 Практика/Артефакты ДЗ/NOD_Team_Homework_2.ows|NOD_Team_Homework_2.ows]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Наука о данных для бизнеса/02 Практика/Артефакты ДЗ/НодФинал.ows|НодФинал.ows]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Наука о данных для бизнеса/02 Практика/Артефакты ДЗ/Команда_53_ДЗ2_ВалМарГ_БутДарА_КюкАльЧ.xlsx|Команда_53_ДЗ2_ВалМарГ_БутДарА_КюкАльЧ.xlsx]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Наука о данных для бизнеса/02 Практика/Артефакты ДЗ/Задание сегментация.zip|Задание сегментация.zip]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Наука о данных для бизнеса/02 Практика/Артефакты ДЗ/задание_кластеризация_ds.pdf|задание_кластеризация_ds.pdf]]

## Как разбирать DS homework
- бизнесовая задача и decision workflow;
- целевая переменная или action policy;
- качество данных и риски смещения;
- baseline без ML;
- модель / сегментация / прогноз;
- метрика качества модели и бизнесовая метрика;
- план внедрения и monitoring.

## DS homework canvas

| Block | Fill |
|---|---|
| Business decision | какое решение меняется после анализа или модели |
| Current baseline | как решение принимается сейчас |
| Dataset | источник, период, grain, ключевые поля |
| Target / label | что прогнозируем или сегментируем |
| Action policy | что делаем с прогнозом, score или сегментом |
| Model metric | ROC-AUC, precision/recall, lift, RMSE, silhouette, etc. |
| Business metric | revenue, churn, conversion, cost, SLA, risk |
| Guardrail | fairness, support load, false positive cost, privacy, latency |
| Monitoring | drift, quality, data freshness, business impact |

## Case patterns

| Artifact | Likely task | Output |
|---|---|---|
| [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Наука о данных для бизнеса/02 Практика/79.P2 Boston housing - EDA, regression и MAE|79.P2 Boston housing]] | regression / model comparison | EDA + baseline + nonlinear/interactions + test `MAE` + outlier-cleaning verdict |
| `Кто купит новый продукт` | propensity / classification | target segment + threshold + expected conversion lift |
| `Анализ отклика клиентов банка` | response modeling / campaign targeting | top-k audience + false positive/negative trade-off |
| `задание_кластеризация_ds` | segmentation | actionable segments + product/marketing policy per segment |
| `Проект НоД 2026` | end-to-end DS project | business case + model + impact narrative |

## Finish checklist for any DS assignment

- [ ] В начале есть business question, а не только описание датасета.
- [ ] Назван baseline без модели.
- [ ] Метрика модели связана с бизнес-метрикой.
- [ ] Ошибки модели разобраны через стоимость.
- [ ] Есть рекомендация: ship / pilot / do more data work / do not use.
- [ ] Есть monitoring plan после внедрения.

## Связанные notes

- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Наука о данных для бизнеса/01 Концепты/79.1 Data science for business - use case economics, model risk и impact|79.1 DS for business]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Наука о данных для бизнеса/02 Практика/79.P2 Boston housing - EDA, regression и MAE|79.P2 Boston housing]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Эксперименты и причинность/31.2 Product ML, uplift и policy layer|31.2 Product ML]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Метрики и аналитика/12 Decision architecture - metric charter, OEC и guardrails|12 Decision architecture]]

## 2-minute start

1. Выбери один артефакт из списка.
2. Напиши business decision одним предложением.
3. Назови target или segmentation objective.
4. Назови одну цену ошибки.
