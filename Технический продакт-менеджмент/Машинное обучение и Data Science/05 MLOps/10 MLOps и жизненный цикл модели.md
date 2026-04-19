---
title: "10 MLOps и жизненный цикл модели"
kind: "process"
module: "MLOps"
domain: "ops"
learning_stage: "core"
pm_value: "high"
source_pages: "6, 8, 10-11, 13-15, 17"
source_docs:
  - "08 MLOps.pdf"
  - "12 Самоподготовка к экзамену 2026.pdf"
depends_on:
  - "08 Scikit-learn и базовый pipeline"
  - "09 Нейронные сети и deep learning"
  - "09.3 Инструменты разработки deep learning"
tags:
  - "technical-product-management"
  - "machine-learning"
  - "mlops"
  - "lifecycle"
  - "production"
---

# 10 MLOps и жизненный цикл модели

> [!summary]
> MLOps переводит модель из эксперимента в управляемый production lifecycle: разработка, развертывание, мониторинг, переобучение и контроль качества.

## Зачем это техпродакту
- Без MLOps ML-продукт быстро деградирует: модели устаревают, pipeline ломаются, качество drift'ит, а команда теряет воспроизводимость.
- Это operational backbone для любой модели, которая влияет на пользователей или бизнес-процессы.

## Смысл заметки
- MLOps объединяет data scientists, ML engineers, infra и delivery в единый lifecycle.
- Материалы выделяют инфраструктуру, CI/CD, monitoring/logging, retraining и место MLOps в компании.
- Ключевая идея: production ML - это не просто deploy модели, а непрерывный цикл управления качеством и изменениями.

## Как применять
- Закладывай MLOps-требования в scope продукта заранее, а не после proof of concept.
- Для production-models фиксируй versioning, rollout strategy, fallback, monitoring, retraining trigger и ownership.
- Оценивай latency, cost, explainability и compliance как first-class requirements.

## Артефакты и результаты
- ML lifecycle map.
- Model versioning and release policy.
- Monitoring and retraining plan.
- Ownership matrix для data/model/pipeline/inference.

## Предпосылки
- [[08 Scikit-learn и базовый pipeline]]
- [[09 Нейронные сети и deep learning]]
- [[09.3 Инструменты разработки deep learning]]

## Инфографика и опорные слайды
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/mlops/p-06.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/mlops/p-08.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/mlops/p-10.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/mlops/p-11.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/mlops/p-13.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/mlops/p-14.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/mlops/p-15.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/mlops/p-17.png|900]]

![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/exam/p-13.png|900]]

## Источники
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/_source/08 MLOps.pdf|08 MLOps.pdf]]
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/_source/12 Самоподготовка к экзамену 2026.pdf|12 Самоподготовка к экзамену 2026.pdf]]

## Связанные заметки
- [[10.1 MLflow, CI-CD и monitoring]]
- [[12 Экзаменационный контур и CRISP-DM]]
- [[99 Вопросы для повторения]]
