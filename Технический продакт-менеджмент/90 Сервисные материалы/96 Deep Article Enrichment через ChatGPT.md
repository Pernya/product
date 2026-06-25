---
title: 96 Deep Article Enrichment через ChatGPT
kind: workflow
module: Сервисные материалы
domain: cross-domain
learning_stage: advanced
pm_value: high
tags:
  - technical-product-management
  - workflow
  - writing
  - study-system
  - review
  - review/cross-domain
  - review/concepts
study_read: false
study_practiced: false
review_group: Сервисные материалы
review_interval_days: 0
completion_state_auto: not-started
---

# 96 Deep Article Enrichment через ChatGPT

> [!summary]
> Этот workflow нужен, когда note уже собрана, но пока слишком плоская: не хватает механики, anti-patterns, кейсов, PM-оптики и связки с соседними темами. Процесс отделяет три шага: `собрать контекст -> отдать в ChatGPT на глубокую редактуру -> безопасно импортировать обратно в vault`.

## Схема workflow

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

rectangle "Target note" as Note
rectangle "Build prompt pack:\ncurrent note + context" as Pack
rectangle "ChatGPT:\ndeepen / rewrite /\nadd examples / anti-patterns" as GPT
rectangle "Saved response" as Response
rectangle "Import back\nto vault" as Import

Note --> Pack
Pack --> GPT
GPT --> Response
Response --> Import
@enduml
```

## Когда использовать

- note понятна, но поверхностна;
- не хватает примеров, failure modes и distinctions;
- нужна более сильная учебная статья для студента;
- нужно превратить краткий конспект в полноценную опорную note.

## Когда не использовать

- note в основном состоит из flashcards или recall-deck;
- note уже достаточно подробная, а проблема только в навигации;
- материал требует новых внешних источников, которых в vault пока нет.

## Что именно улучшать

- причинно-следственную логику;
- trade-offs и ограничения;
- anti-patterns и типовые ошибки команды;
- operational questions для техпродакта;
- короткие кейсы и concrete examples;
- distinctions между похожими терминами;
- более сильные вопросы для повторения.

## Build prompt pack

```bash
python3 Scripts/study/build_article_enrichment_pack.py \
  "Технический продакт-менеджмент/Машинное обучение и Data Science/06 Практика и экзамен/11.7 A-B тесты и экспериментальный дизайн.md"
```

Скрипт:
- забирает текущую note целиком;
- подтягивает `depends_on` и `related`;
- если явного контекста мало, добирает соседние notes из того же модуля;
- собирает prompt-pack для ChatGPT;
- кладёт его в `Scripts/study/article_enrichment_queue/prompts/`;
- заранее создаёт `responses/` и `backups/` для обратного хода.

## Почему это пока не завязано на API

Сейчас workflow сделан как безопасный `copy/paste roundtrip`. Это сознательно:
- в текущем окружении не настроен `OPENAI_API_KEY`;
- ручной проход даёт тебе шанс глазами проверить prompt и ответ до импорта;
- импорт уже умеет делать backup исходной note, так что риск испортить статью ниже.

Когда появится ключ, можно будет поверх этого же контракта добавить автоматический API-runner, но базовый формат обмена уже стабилен.

## Что вставлять в ChatGPT

Вставляй prompt-pack целиком. Он уже содержит:
- текущую заметку;
- контекстные notes;
- quality bar;
- формат ответа;
- `TARGET_PATH`, чтобы потом безопасно загрузить результат обратно.

## Как сохранить ответ

Сохрани ответ ChatGPT в `.md` файл. Формат должен быть такой:

```text
TARGET_PATH: /absolute/path/to/note.md
```markdown
<full improved note with frontmatter>
```
```

## Import обратно в vault

```bash
python3 Scripts/study/import_article_enrichment.py \
  "Scripts/study/article_enrichment_queue/responses/ab-tests-response.md"
```

Для безопасной проверки:

```bash
python3 Scripts/study/import_article_enrichment.py \
  "Scripts/study/article_enrichment_queue/responses/ab-tests-response.md" \
  --dry-run
```

## Что важно контролировать

- не подменять provided context выдуманными источниками;
- не терять wikilinks и frontmatter;
- не раздувать note водой;
- не заменять точные distinctions общими словами;
- не выбрасывать PlantUML и учебные вопросы без причины.
- перед overwrite понимать, что importer сохранит backup в `Scripts/study/article_enrichment_queue/backups/`.

## Рекомендуемый quality bar для ответа ChatGPT

- note стала глубже, а не просто длиннее;
- добавлены anti-patterns, PM-questions и short case;
- сохранён Obsidian-friendly стиль;
- логика заметки стала понятнее студенту;
- материал можно использовать и для чтения, и для повторения.

## Хорошие кандидаты на глубокую доработку

- [[Технический продакт-менеджмент/Машинное обучение и Data Science/04 Deep Learning/09.1 CNN и работа с изображениями]]
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/04 Deep Learning/09.2 RNN, GAN и трансформеры]]
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/04 Deep Learning/09.3 Инструменты разработки deep learning]]
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/05 MLOps/10.1 MLflow, CI-CD и monitoring]]
- [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Инновационное лидерство/00 Навигация/72 Инновационное лидерство, культура стартапа и корпоративный рост]]

## Связанные инструменты

- [build_article_enrichment_pack.py](/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/study/build_article_enrichment_pack.py)
- [import_article_enrichment.py](/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/study/import_article_enrichment.py)
- [[94 Система повторения и mastery]]
- [[92 Учебный хаб и порядок заметок]]
