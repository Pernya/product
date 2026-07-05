---
title: "06 Architecture Repository и Enterprise Continuum"
kind: "reference"
module: "Репозиторий и изменения"
domain: "cross-domain"
learning_stage: "advanced"
pm_value: "high"
source_pages: "26-27"
depends_on:
  - "05 TOGAF и ADM - обзор"
  - "05.10 Requirements Management"
tags:
  - "technical-product-management"
  - "enterprise-architecture"
  - "repository"
  - "continuum"
---

# 06 Architecture Repository и Enterprise Continuum

> [!summary]
> Architecture Repository и Enterprise Continuum делают архитектуру управляемой: один отвечает за хранение и контроль артефактов, второй - за движение от общих building blocks к конкретным решениям. Без этого каждая инициатива снова и снова придумывает уже существующие паттерны и повторяет старые ошибки.

## Схема repository и continuum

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

rectangle "Standards /\nreference library" as Standards
rectangle "Architecture\nRepository" as Repository
rectangle "Architecture\nContinuum /\nABB" as ABB
rectangle "Solutions\nContinuum /\nSBB" as SBB
rectangle "Landscape /\nreview /\nexceptions" as Governance
rectangle "Initiative /\nsolution choice" as Initiative

Standards --> Repository
ABB --> Repository
SBB --> Repository
Governance --> Repository
Repository --> Initiative
ABB --> SBB
@enduml
```

## Зачем это техпродакту
- Без repository знания живут в презентациях и чатах, а не в контуре принятия решений.
- Continuum помогает быстро видеть, что можно reuse, а что действительно нужно строить заново.

## Почему недостаточно просто иметь wiki
Confluence, Notion и таск-трекер сами по себе не образуют architecture repository. Repository нужен, когда организация может ответить:
- где лежат действующие стандарты;
- где искать approved patterns;
- где видны exceptions и change requests;
- где хранится актуальный landscape;
- как решения связаны с требованиями и roadmap.

Если этого нет, архитектурная память компании становится персональной памятью нескольких людей.

## Что входит в Architecture Repository
### Standards и reference library
Там живут:
- принципы;
- стандарты;
- reference architectures;
- approved patterns;
- требования к governance.

### Architecture landscape
Показывает:
- что существует сейчас;
- что считается target;
- что мигрирует;
- что устаревает.

### Governance log
Здесь фиксируются:
- результаты review;
- exceptions;
- change requests;
- post-implementation findings.

### Requirements repository
Служит точкой связи между stakeholder concerns, NFR и архитектурными решениями.

## Экзаменационный срез из тестов

В PDF в состав Architecture Repository входят:
- `Architecture Landscape` - представление архитектурных активов предприятия на конкретный момент времени;
- `Content Metamodel` - метамодель архитектурного содержания, адаптированная под организацию;
- `Governance Log` - журнал операций архитектурного управления;
- `Reference Library` - библиотека рекомендаций, шаблонов, моделей и справочных материалов.

Ловушка: "стратегия с дорожной картой развития архитектурных подходов и инструментов" в этом вопросе не отмечена как элемент repository.

## Enterprise Continuum на практике
Continuum нужен, чтобы не путать абстрактный architectural knowledge и конкретные решения.

### Architecture Continuum
Работает с ABB - Architecture Building Blocks. Это абстракции:
- паттерны;
- capability;
- reference approaches;
- типовые integration/security/data решения.

### Solutions Continuum
Работает с SBB - Solution Building Blocks. Это уже конкретные реализации:
- готовые платформенные сервисы;
- внедрённые решения;
- реальные технологические компоненты;
- существующие шаблоны в компании.

Для техпродакта важно не смешивать эти уровни. ABB отвечает на вопрос “какой подход нам подходит”, SBB - “что у нас уже реально есть и что можно reuse”.

В экзаменационном ключе Enterprise Continuum описан как связка `Architecture Building Blocks` и `Solution Building Blocks`, предназначенная для описания и контроля реализации архитектуры от базового/general уровня до специфического и применимого к конкретной организации.

## Пример
Компания запускает новую notification-platform.

ABB могут быть такими:
- event-driven delivery;
- template management;
- channel abstraction;
- observability capability.

SBB - это уже конкретика:
- существующий message broker;
- выбранный template-engine;
- current logging stack;
- имеющийся SMS/email provider layer.

Без такого различения команда либо изобретает заново то, что уже существует, либо пытается притянуть неподходящий старый компонент только потому, что он уже есть.

## Как это использовать в инициативе
- До архитектурного review проверяй, какие ABB и SBB уже существуют.
- Фиксируй exceptions и новые решения в repository, а не только в артефактах проекта.
- Обновляй landscape после delivery, иначе repository быстро устаревает.
- Связывай roadmap, требования и решения через repository, а не через устные договорённости.

## Артефакты и результаты
- Architecture Repository как рабочая точка правды.
- Reference library и standards.
- Каталог ABB и SBB.
- Governance log и traceability решений.

## Где ошибаются
- Делают repository складом документов без владельцев.
- Не различают ABB и SBB.
- Не обновляют repository после реализации.
- Ссылаются на “стандарты”, которых никто не может найти.
- Хранят exceptions устно или локально в проекте.

## Хорошие вопросы
- Где master-source архитектурных стандартов?
- Какие ABB/SBB уже существуют под эту инициативу?
- Какой артефакт должен быть обновлён после review?
- Где видно срок жизни exception?
- Кто отвечает за актуальность landscape?

## Чек-лист качества
- Repository структурирован и имеет owners.
- Standards, decisions и exceptions связаны.
- Видны reusable ABB/SBB.
- Review реально опирается на repository.
- Landscape обновляется после изменений.

## Предпосылки
- [[05 TOGAF и ADM - обзор]]
- [[05.10 Requirements Management]]

## Инфографика из презентации
![[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/_assets/slides/slide-26.png|900]]
![[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/_assets/slides/slide-27.png|900]]

## Связанные заметки
- [[07 Переходная архитектура и roadmap изменений]]
- [[11 Практика техпродакта - как работать с архитектурой]]
- [[92 Навигатор по слайдам]]
- [[13 Разбор тестов - ADM, Repository, ArchiMate и Data]]
