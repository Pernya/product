---
title: "08 Автоматизация intake лекций - registry, sync и filing"
kind: "service"
domain: "vault"
status: "evergreen"
tags:
  - automation
  - lecture-capture
  - mts-link
  - moodle
  - codex
related:
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/06 Архитектура Automation Queue для n8n и Codex|06 Архитектура Automation Queue для n8n и Codex]]"
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/07 Конвейер извлечения лекций в текст - MTS Link, Moodle HSE и Бауманка|07 Конвейер извлечения лекций в текст - MTS Link, Moodle HSE и Бауманка]]"
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/09 Kanban - lecture intake|09 Kanban - lecture intake]]"
---

# 08 Автоматизация intake лекций - registry, sync и filing

> [!summary]
> Канонический путь теперь такой: `registry -> lecture_sync.py -> _source + Capture Drafts -> automation/inbox -> Codex enrichment`. Это позволяет не ждать ручного разбора после каждого нового вебинара или лекции.

> [!note]
> Для пакетного разового intake по HSE/BMSTU теперь есть и отдельный pro-runner: `Scripts/study/lecture_pipeline_batch_vault.py` + `Scripts/study/lecture_pipeline_batch_config.json`. Он не заменяет `lecture_sync.py`, а закрывает bulk backfill и route-aware filing в `Capture Drafts`.

## Что уже автоматизировано
- discovery новых lecture items из inventory-страницы или локального watch-folder;
- staging артефактов в доменный `_source`;
- создание raw lecture note в `07/09/06 Capture Drafts`;
- постановка `Codex`-задачи в `automation/inbox` для controlled decomposition;
- локальный deterministic fallback `lecture_material_normalizer.py`: если agent/Codex падает или упирается в лимиты, PDF/DOC/PPT raw text всё равно раскладывается в `01 Концепты`, `02 Практика`, `03 Повторение` и `00 Навигация` без расхода агентных токенов.

## Ключевые артефакты
- registry: `Scripts/automation/lecture_sources.toml`
- sync: `Scripts/automation/lecture_sync.py`
- local normalizer: `Scripts/automation/lecture_material_normalizer.py`
- batch backfill: `Scripts/study/lecture_pipeline_batch_vault.py`
- batch routing: `Scripts/study/lecture_pipeline_batch_config.json`
- queue worker: `Scripts/automation/codex_queue_worker.py`
- state: `automation/state/lecture_sync_state.json`

## Режимы источника
### `html_url`
- для страниц курса или списка записей, которые можно опрашивать напрямую;
- доступ можно дать через `cookie_env`, `headers_env` или через локальный Chrome profile (`browser_profile_dir`).
- если нужно сохранить сырой HTML для разбора и отладки, используйте `inventory_snapshot_path`.
- для `hse.ispringlearn.ru` простой HTML-разбор недостаточен: `lecture_sync.py` открывает `/app/user-portal/courses`, достаёт `csrf-token`, забирает список курсов из `/api/user_portal/courses` и `/api/user_portal/courses/completed`, а затем для learning-path курсов опускается в `/content/info/<course_id>/get_learning_path_structure` и `/content/get_info`; после этого через `view_content_item_ajax` выбирается лучший конечный ref: `redirect_url` для внешних лекций, `download_url` для файлов и `view_url` для HTML5-презентаций.

### `ispring_learning_path`
- для дисциплин, которые не видны отдельной карточкой на `/app/user-portal/courses`, а вложены в learning track;
- source указывает `ispring_content_id` дочерней дисциплины и `ispring_parent_id` родительской траектории;
- режим напрямую вызывает `/api/content/learning-track/<parent_id>` и затем структуру дочернего learning path, поэтому не теряет PDF/longread/записи, спрятанные на внутренних страницах track.

### `local_html`
- для случаев, когда страница закрыта и проще периодически сохранять HTML из авторизованной сессии;
- sync обрабатывает сохранённый export как inventory source.

### `directory_scan`
- самый практичный режим для `MTS Link`, если запись/слайды скачиваются локально;
- достаточно указать `watch_folders`, и новые `txt/html/pptx/pdf/mp4` будут подхватываться автоматически.

## Что умеет извлекаться в raw text
- `txt`, `md`, `html`, `srt`, `vtt` — сразу;
- `pptx` — через встроенный text extraction по слайдам;
- `pdf` — если в системе есть `pdftotext`;
- `mp4/mp3/wav/...` — если есть локальный runtime для `faster-whisper` и при необходимости `ffmpeg`.

Если нужного runtime нет, sync всё равно создаёт note-скелет и сохраняет артефакт в vault, чтобы материал не терялся.

## Операционная схема
```plantuml
@startuml
top to bottom direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 16
skinparam linetype ortho
skinparam rectangle {
  BackgroundColor #F8FAFC
  BorderColor #0F172A
  FontColor #0F172A
}

rectangle "MTS Link / Moodle /\nBMSTU LMS" as A
rectangle "lecture_sources.toml" as B
rectangle "lecture_sync.py run" as C
rectangle "_source/<lectures>" as D
rectangle "Capture Drafts\nraw notes" as E
rectangle "automation/inbox\ntask-*.json" as F
rectangle "Codex queue worker" as G
rectangle "domain drafts /\ncanonical notes /\nsource maps" as H

A --> B
B --> C
C --> D
C --> E
E --> F
F --> G
G --> H
@enduml
```

## Как включать новый источник
1. Добавить новый `[[source]]` в `Scripts/automation/lecture_sources.toml`.
2. Указать `raw_note_folder` и `source_folder` внутри нужного домена.
3. Выбрать один из режимов: `html_url`, `local_html` или `directory_scan`.
4. Для закрытых платформ привязать `cookie_env` или завести `watch_folders`.
5. Включить `enabled = true`.
6. Прогнать `Scripts/automation/run_lecture_sync.sh run`.

## Минимальный рабочий набор для закрытых платформ
### HSE Moodle
- inventory page по cookie или прямо через ваш `Chrome Profile`;
- если это `iSpring`-портал `hse.ispringlearn.ru`, canonical inventory URL лучше держать на `/app/user-portal/courses`, а не на старом `/courses`;
- локальная папка, куда попадают `pptx/pdf/video`;
- target folder в соответствующем домене.

### MTS Link
- чаще всего практичнее `directory_scan`;
- sync подхватывает локально сохранённые `mp4`, `html`, captions или chat exports;
- после этого `Codex` уже разбирает raw note и раскладывает материал по домену.

### Бауманка LMS
- если список вебинаров доступен по HTML, используйте `html_url`;
- если нет, сохраняйте inventory page локально и переключайте источник в `local_html`.

## Команды
```bash
Scripts/automation/run_lecture_sync.sh status
Scripts/automation/run_lecture_sync.sh run
python3 Scripts/automation/lecture_material_normalizer.py --all
```

## Что ещё остаётся ручным
- первичное подключение cookies или headers для закрытых страниц;
- OCR для сложных PDF без `pdftotext`;
- локальный STT runtime, если нужно поднимать полные видео в таймкодированный текст.

## Защита от падений агентов
- `codex_queue_worker.py` теперь сначала обрабатывает `lecture-sync` задачи через локальный normalizer.
- Это не заменяет глубокий LLM-разбор, но закрывает первый слой: summary, source map, practice checklist, flashcards и kanban появляются даже при сбоях Codex/MCP.
- Если нужен ручной глубокий разбор конкретной темы, брать его из generated kanban и запускать отдельной задачей, а не массовым worker-прогоном на 100+ задач.

## Связанные заметки
- [[Технический продакт-менеджмент/90 Сервисные материалы/06 Архитектура Automation Queue для n8n и Codex]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/07 Конвейер извлечения лекций в текст - MTS Link, Moodle HSE и Бауманка]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/09 Kanban - lecture intake]]
