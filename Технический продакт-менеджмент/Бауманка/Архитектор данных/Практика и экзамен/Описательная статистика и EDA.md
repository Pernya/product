---
title: 11.3 Описательная статистика и EDA
kind: method
module: Практика и экзамен
domain: data
learning_stage: core
pm_value: high
source_pages: лекции 1-45; семинары 214; exam 2
source_docs:
- 10 Семинары ipynb по статистике.pdf
- 11 Лекции ipynb по статистике.pdf
- 12 Самоподготовка к экзамену 2026.pdf
depends_on:
- 05 Визуализация данных и BI
- 06 Подготовка выборки и качество данных
- 11 Статистика и EDA - практический контур
tags:
- technical-product-management
- machine-learning
- statistics
- eda
- descriptive-statistics
- data
- review
- review/data
- review/concepts
study_read: false
study_practiced: false
review_group: Практика и экзамен
review_interval_days: 0
completion_state_auto: not-started
---

# 11.3 Описательная статистика и EDA

> [!summary]
> Описательная статистика и EDA отвечают на первый обязательный вопрос: что вообще происходит в данных до любой модели, метрики и гипотезы.

## Схема EDA-потока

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

rectangle "Dataset profile:\nтипы / размер /\ngrain" as Profile
rectangle "Quality checks:\nmissing / duplicates /\nanomalies" as Quality
rectangle "Distributions /\noutliers /\nsegments" as Distribution
rectangle "EDA findings /\ndata risks" as Findings
rectangle "Next step:\nfeature engineering /\nmodeling / measurement fix" as Next

Profile --> Quality
Quality --> Distribution
Distribution --> Findings
Findings --> Next
@enduml
```

## Зачем это техпродакту
- Это минимальный слой для принятия решений о данных: репрезентативность, пропуски, выбросы, перекосы, форма распределений.
- Без EDA нельзя корректно интерпретировать ни regression/classification метрики, ни результаты A/B.

## Смысл заметки
- Лекционный блок даёт базу: выборка, шкалы, средние, медиана, квартили, гистограммы и boxplot.
- Семинарный слой показывает, как выбросы и структура данных влияют на реальные продуктовые выводы.
- Exam prep фиксирует EDA как одну из центральных зон проверки перед моделированием.

## Как применять
- Начинай любой ML-кейс с профиля набора данных: типы полей, пропуски, распределения, выбросы, дубли, аномалии.
- Разделяй визуализации для анализа и визуализации для коммуникации: analyst view и stakeholder view решают разные задачи.
- Делай отдельную заметку о найденных рисках данных до старта feature engineering.

## Артефакты и результаты
- EDA checklist.
- Профиль набора данных и проблемных признаков.
- Короткий список гипотез о качестве данных и аномалиях.

## Предпосылки
- [[05 Визуализация данных и BI]]
- [[06 Подготовка выборки и качество данных]]
- [[11 Статистика и EDA - практический контур]]

## Инфографика и опорные слайды
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/lectures/p-03.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/seminars/p-214.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/exam/p-02.png|900]]

## Источники
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/_source/10 Семинары ipynb по статистике.pdf|10 Семинары ipynb по статистике.pdf]]
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/_source/11 Лекции ipynb по статистике.pdf|11 Лекции ipynb по статистике.pdf]]
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/_source/12 Самоподготовка к экзамену 2026.pdf|12 Самоподготовка к экзамену 2026.pdf]]

## Связанные заметки
- [[11.4 Вероятность, распределения и оценивание]]
- [[11.6 Корреляция, регрессия и метрики модели]]
- [[11.2 Семинары и лекции в ipynb]]
- [[05 Визуализация данных и BI]]
