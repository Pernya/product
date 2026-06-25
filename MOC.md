---
title: "MOC"
kind: "index"
domain: "vault"
status: "support"
canonical_entry: "[[Home]]"
entry_role: "cross-domain-map"
tags:
  - technical-product-management
  - moc
  - cross-domain
---

# MOC

> [!warning] Не стартовая страница
> Главный вход в vault - [[Home]]. Эта заметка оставлена только как междоменная карта. Для ежедневного выполнения задач используй [[Технический продакт-менеджмент/00 Учебный cockpit|Учебный cockpit]], для правил структуры - [[Технический продакт-менеджмент/90 Сервисные материалы/18 Архитектура vault - жесткие границы|Архитектура vault - жесткие границы]].

> [!summary]
> Глобальная карта всего vault: архитектура, ML, продуктовая аналитика и инженерная база. Смысл MOC - быстро переходить между доменами и видеть, где именно знания сцепляются.
>
> Для ежедневной работы используй [[Технический продакт-менеджмент/00 Учебный cockpit|Учебный cockpit]]. Эта страница нужна не для выполнения задач, а для ориентации в системе знаний.

## PlantUML карта доменов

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
skinparam database {
  BackgroundColor #EFF6FF
  BorderColor #1D4ED8
}
skinparam cloud {
  BackgroundColor #FFF7ED
  BorderColor #C2410C
}

rectangle "Enterprise Architecture" as EA
rectangle "Software Engineering" as SE
rectangle "ML / Data Science" as ML
rectangle "Product Analytics" as PA
database "Service layer\nmaps, taxonomy, roadmap" as SRV
cloud "HSE / BMSTU\ncourse layer" as EDU
rectangle "Study cockpit\nread -> practice -> review" as COCKPIT

EA --> SE : concepts -> runtime
SE --> ML : execution layer
SE --> PA : events and delivery
ML --> PA : statistics and policy
PA --> EA : constraints and target state
COCKPIT --> SRV : daily route
SRV --> EA
SRV --> SE
SRV --> ML
SRV --> PA
EDU --> EA
EDU --> SE
EDU --> ML
EDU --> PA
@enduml
```



## Главные мосты
- `Архитектура -> Инженерная база`
  - домены данных и приложений становятся конкретными через БД, контейнеры, CI/CD и эксплуатацию.
- `Инженерная база -> ML`
  - Python runtime, Docker, Kubernetes, очереди и хранилища составляют execution layer для ML/MLOps.
- `Инженерная база -> Product Analytics`
  - SQL, события, логи, схемы данных и release management определяют, как реально живёт аналитика и A/B.
- `ML -> Product Analytics`
  - статистика, причинность и эксперименты питают продуктовые решения.
  - MLOps и monitoring становятся bridge к product ML policy, holdout и drift-aware rollout.

## Мостовые заметки
- [[Технический продакт-менеджмент/Архитектура предприятия/04 Представления и домены/10 Домен данных - обзор|EA: Домен данных]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/03 Данные и хранилища/20 PostgreSQL и SQL для техпродакта|SE: PostgreSQL и SQL]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/04 Контейнеры и платформы/30 Docker - образы, контейнеры, Compose и Dockerfile|SE: Docker]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/04 Контейнеры и платформы/31 Kubernetes - манифесты, kubectl и эксплуатация|SE: Kubernetes]]
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/05 MLOps/10 MLOps и жизненный цикл модели|ML: MLOps]]
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/04 Deep Learning/09.4 GenAI, LLM, RAG, prompt engineering и fine-tuning|ML: GenAI и RAG]]
- [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/03 Эксперименты и причинность/30 A-B тесты для продукта|Product: A/B тесты]]
- [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/02 Метрики и аналитика/14.2 Semantic layer, marts и metric governance|Product: Semantic layer и marts]]
- [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/03 Эксперименты и причинность/31.2 Product ML, uplift и policy layer|Product: ML, uplift и policy layer]]

## Сервисный слой
- [[Технический продакт-менеджмент/00 Учебный cockpit|Учебный cockpit]] - ежедневный рабочий экран: очередь чтения, практика, карточки, новые материалы.
- [[Технический продакт-менеджмент/_bases/Учебный pipeline.base|Учебный pipeline]] - Base-представления для чтения, практики, capture и колод.
- [[Технический продакт-менеджмент/90 Сервисные материалы/01 Tag Taxonomy|Tag taxonomy]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/02 Междоменная навигация|Cross-domain navigation]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/03 Покрытие материалов Central University|Central University coverage]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/04 Покрытие материалов Бауманка и ВШЭ|Бауманка и ВШЭ coverage]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/97 Аудит UX vault и учебного pipeline|Аудит UX vault и учебного pipeline]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/98 Синхронизация лекций и источников|Синхронизация лекций и источников]]
- [[Технический продакт-менеджмент/00 Учебный Roadmap (Kanban)|Учебный Roadmap]]
- [[Технический продакт-менеджмент/00 Трекер прогресса|Трекер прогресса]]

## Учебные мосты
- HSE product cluster -> [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/00 Навигация/74 Траектория магистратуры ВШЭ - карта дисциплин и связей|траектория ВШЭ]]
- HSE digital business models -> [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/00 Навигация/83 ВШЭ - Цифровые бизнес-модели: карта курса и соответствие notes|карта курса]], [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/02 Практика/65 Практикум по цифровым бизнес-моделям|практикум]], [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/03 Повторение/95 Термины - Цифровые бизнес-модели|карточки]]
- HSE engineering entry -> [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/00 Навигация/03 ВШЭ - Основы разработки ПО: карта курса и связи|Основы разработки ПО]]
- BMSTU data/ML bridge -> [[Технический продакт-менеджмент/Машинное обучение и Data Science/00 Навигация/02 Бауманка - Архитектор данных (Data Architect Pro): карта курса|Бауманка / Data Architect Pro]]
