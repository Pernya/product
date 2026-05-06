---
title: "Roadmap ML for TPM"
kind: "roadmap"
module: "Навигация"
domain: "machine-learning"
learning_stage: "core"
pm_value: "high"
status: "evergreen"
source_docs:
  - "ML package notes"
depends_on:
  - "00 Карта темы"
related:
  - "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/03 Эксперименты и причинность/30 A-B тесты для продукта"
tags:
  - technical-product-management
  - machine-learning
  - roadmap
---

# Roadmap ML for TPM

> [!summary]
> Дорожная карта не делает из техпродакта research scientist. Она показывает, какой уровень глубины нужен, чтобы уверенно разговаривать с data-командой, принимать продуктовые решения и не путать ML с магией.

## PlantUML схема roadmap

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

rectangle "Phase 1\nFoundations" as P1
rectangle "Phase 2\nMath + Statistics" as P2
rectangle "Phase 3\nData Layer" as P3
rectangle "Phase 4\nClassical ML" as P4
rectangle "Phase 5\nDeep Learning" as P5
rectangle "Phase 6\nMLOps + Lifecycle" as P6
rectangle "Phase 7\nPractice / Exam" as P7
rectangle "Product Analytics bridge" as PA

P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> P7
P2 ..> PA
P4 ..> PA
P6 ..> PA
@enduml
```

## Phase 1. Foundations
- Цель: понять язык домена и роли.
- Читать: [[02 AI, Big Data и роли в Data Science]], [[03 Языки, среды выполнения и ML-стек]]
- Результат: различаешь AI, ML, DS, DE, MLOps и понимаешь место ML в продукте.

## Phase 2. Math & Statistics Backbone
- Цель: не бояться формул и понимать смысл моделей.
- Читать: [[03.1 Математика для Machine Learning - карта]] -> [[03.5 Продвинутая математическая траектория и книги]]
- Затем: [[11 Статистика и EDA - практический контур]] -> [[11.7 A-B тесты и экспериментальный дизайн]]
- Для рабочего прохождения: [[95 Статистика - Sprint board]] -> [[93 Статистика - чеклисты EDA, критериев, регрессии и A-B]] -> [[94 Статистика - Recall Deck]]
- Результат: понимаешь признаки, ошибки, тесты, корреляцию, причинность и дизайн эксперимента.

## Phase 3. Data Layer
- Цель: понять, что происходит до обучения модели.
- Читать: [[06 Подготовка выборки и качество данных]], [[05 Визуализация данных и BI]]
- Результат: видишь, как качество данных и выборка влияют на всё downstream.

## Phase 4. Classical ML
- Цель: освоить рабочий словарь задач и метрик.
- Читать: [[07 Классический ML - карта методов]], [[08 Scikit-learn и базовый pipeline]], [[08.1 Регрессия и ошибки модели]], [[08.2 Классификация и метрики]]
- Результат: можешь обсуждать baseline, feature space, метрики качества и trade-offs модели.

## Phase 5. Deep Learning
- Цель: понимать, когда нужен DL и чем он дороже.
- Читать: [[09 Нейронные сети и deep learning]] и подглавы.
- Результат: отличаешь классический ML от DL и понимаешь operational cost.

## Phase 6. MLOps & Lifecycle
- Цель: увидеть production reality.
- Читать: [[10 MLOps и жизненный цикл модели]], [[10.1 MLflow, CI-CD и monitoring]]
- Результат: понимаешь, что модель живет не в ноутбуке, а в системе с versioning, monitoring и drift.

## Phase 7. Exam / Practical Consolidation
- Цель: закрепить материал в задачах и контрольных вопросах.
- Читать: [[11.1 Тренажёры по статистике]], [[11.2 Семинары и лекции в ipynb]], [[12 Экзаменационный контур и CRISP-DM]], [[99 Вопросы для повторения]]
- Повторение статистики добивать через [[94 Статистика - Recall Deck]] и [[93 Статистика - чеклисты EDA, критериев, регрессии и A-B]].
- Результат: переход от чтения к повторению и объяснению.

## Как использовать roadmap техпродакту
- Если работаешь с аналитикой и экспериментами — углубляй `Phase 2-4`.
- Если строишь ML-feature в продукте — добавляй `Phase 5-6`.
- Если задача про delivery и принятие решений — свяжи этот roadmap с [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/00 Навигация/Product Analytics Overview|Product Analytics Overview]].
