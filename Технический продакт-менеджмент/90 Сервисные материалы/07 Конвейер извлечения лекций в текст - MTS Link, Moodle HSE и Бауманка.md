---
title: "07 Конвейер извлечения лекций в текст - MTS Link, Moodle HSE и Бауманка"
kind: "service"
domain: "cross-domain"
status: "evergreen"
source_origin: "MTS Link / Moodle HSE / BMSTU LMS"
source_unit: "lecture capture and transcription workflow"
tags:
  - technical-product-management
  - transcription
  - lecture-capture
  - mts-link
  - moodle
  - hse
  - bmstu
related:
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/04 Покрытие материалов Бауманка и ВШЭ|04 Покрытие материалов Бауманка и ВШЭ]]"
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/05 Архитектура Capture для Obsidian|05 Архитектура Capture для Obsidian]]"
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/08 Автоматизация intake лекций - registry, sync и filing|08 Автоматизация intake лекций - registry, sync и filing]]"
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/23 HSE STT backlog - sync-state handoff|23 HSE STT backlog - sync-state handoff]]"
---

# 07 Конвейер извлечения лекций в текст - MTS Link, Moodle HSE и Бауманка

> [!summary]
> Цель этой заметки - превратить закрытые учебные платформы в searchable text layer внутри vault. Идея простая: из любой лекции нужно получать не только `mp4` или `pdf`, а нормализованный текст, таймкоды, список терминов, задачи и ссылки на итоговые доменные notes.

## Зачем нужен отдельный конвейер
- Видео и вебинары быстро превращаются в «слепое пятно»: материал есть, а переиспользовать его нельзя.
- Для магистратуры и Бауманки это особенно критично: часть знаний лежит в вебинарах, часть в `Moodle`, часть в презентациях и embedded-роликах.
- Хороший конвейер должен давать не просто расшифровку, а операционный артефакт: `raw transcript -> cleaned note -> domain integration`.

## Что должно получаться на выходе
| Слой | Что хранить | Где это должно жить |
| --- | --- | --- |
| Raw asset | `mp4`, `wav`, `pdf`, `pptx`, html-export, chat | в `_source` домена или во временном intake-каталоге |
| Raw transcript | полный текст с таймкодами и пометкой speakers | `Inbox` или `07 Capture Drafts` соответствующего домена |
| Cleaned lecture note | структурированный конспект с выводами и ссылками | в тематическом домене |
| Coverage trace | отметка, что источник разобран и куда интегрирован | в `90 Сервисные материалы` и картах покрытия |

## Быстрый shortcut через Google Colab
- Для one-off извлечения текста из `pdf`, `docx`, `pptx`, `html`, captions и public `kinescope.io` можно использовать [[Scripts/study/lecture_extractor_colab.ipynb|lecture_extractor_colab.ipynb]].
- Предпочтительный one-off вариант теперь — [[Scripts/study/lecture_extractor_colab_pro.ipynb|lecture_extractor_colab_pro.ipynb]]: там уже встроен более сильный engine с audit/manifests и лучшей обработкой discovery.
- Для batch intake по списку источников используйте [[Scripts/study/lecture_batch_pipeline_colab_pro.ipynb|lecture_batch_pipeline_colab_pro.ipynb]].
- Для локальных прогонов вне Colab канонический entrypoint теперь — `Scripts/study/lecture_pipeline_pro.py`.
- Notebook пишет markdown-отчёт в colab-папку `lecture_output/reports`, после чего этот raw note можно перенести в нужный `Capture Drafts`.
- Для `MTS Link` notebook тоже полезен как fallback, но если URL отдаёт только shell-страницу, сначала нужен реальный media artifact или ручной export.
- Для локального bulk intake в vault теперь есть `Scripts/study/lecture_pipeline_batch_vault.py`, который использует `lecture_pipeline_pro.py` как engine, берёт cookies из `Chrome Profile 9` для `HSE`, создаёт raw notes по доменам и оставляет `BMSTU MTS Link` в `inventory_only`, если прямого артефакта нет.

## Гибридный режим: локальный intake + Colab для STT
- Для длинного `Kinescope`-хвоста выгоднее не транскрибировать всё локально, а выносить `STT` в `Google Colab`.
- Локальный bridge теперь такой:
  - `Scripts/study/lecture_colab_stt_sync.py export` собирает оставшиеся `needs-stt-runtime` notes, сортирует их по длительности и пишет handoff-manifest в `Scripts/study/output/lecture_pipeline_pro_vault/manifests/colab_stt`.
  - `Scripts/study/build_lecture_stt_colab_retry_notebook.py` генерирует notebook `Scripts/study/lecture_kinescope_retry_colab.ipynb`.
  - В Colab загружается `colab_stt_jobs_remaining.json` или один из `quickstart/quick-XX.json` / `batches/batch-XX.json`, после чего notebook сам скачивает `audio_only` поток из `Kinescope`.
  - Новый crash-resumable режим пишет состояние в Google Drive: `MyDrive/lecture_stt_queue/queue.json`, результаты по одному видео в `outbox/<job_id>.result.json`, агрегат для импорта в `outbox/colab_stt_results.json`.
  - Локально `Scripts/study/lecture_colab_stt_sync.py import --results-manifest ...` переписывает raw notes в vault и обновляет прогресс video-tail.
- Для быстрого прогресса сначала используйте `quickstart`-manifest-ы: они отсортированы от коротких записей к более длинным.
- Для новых iSpring nested routes использовать не только `export`, но и `export-sync-state`: этот режим берет Kinescope directly из `automation/state/lecture_sync_state.json`, включая `metadata_only` записи, которые ещё не попадали в старый batch summary.
- Для локального CPU не использовать `next_quick_batch.json` напрямую. Сначала готовить ограниченный local-manifest: `Scripts/automation/.venv/bin/python Scripts/study/lecture_local_stt_queue.py prepare-local-batch --max-duration-minutes 30 --max-jobs 1 --batch-id local-auto-next --update-micro-alias`. Если статус `no_eligible_jobs`, длинный хвост уходит в Colab/GPU.
- `lecture_local_stt_queue.py cycle` теперь безопасен для n8n: без explicit `--batch-manifest` он сначала вызывает local selector и не ставит задачу, если коротких материалов нет.
- Текущий durable backlog и команды продолжения зафиксированы в [[Технический продакт-менеджмент/90 Сервисные материалы/23 HSE STT backlog - sync-state handoff|23 HSE STT backlog - sync-state handoff]].

## Канонический пайплайн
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

rectangle "Lecture page on\nMTS Link / Moodle" as A
rectangle "Download or capture\nsource artifact" as B
rectangle "Extract audio / save slides /\nexport page text" as C
rectangle "Transcribe or OCR" as D
rectangle "Normalize transcript\ninto markdown" as E
rectangle "Split into topics, tasks,\nterms, formulas" as F
rectangle "Create draft note in\ndomain capture folder" as G
rectangle "Promote into canonical\ndomain notes" as H
rectangle "Update coverage /\nsource maps" as I

A --> B
B --> C
C --> D
D --> E
E --> F
F --> G
G --> H
H --> I
@enduml
```

## Источники по платформам
### MTS Link
Что может быть доступно:
- запись вебинара;
- экспорт или просмотр чата;
- презентация, которую показывал спикер;
- иногда авто-субтитры или captions, если они включены организатором.

Рабочая стратегия:
1. Если есть нативная запись или экспорт - брать её как primary source.
2. Если записи нет, но есть повторный просмотр, использовать локальное воспроизведение из вашей авторизованной сессии и отдельно сохранить системный звук.
3. Если у вебинара есть чат или загруженная презентация, сохранять их как отдельные артефакты, а не смешивать с транскриптом.

### Moodle HSE
Типовые сущности:
- страница курса;
- встроенный плеер или ссылка на внешний вебинар;
- прикреплённые `pdf`, `pptx`, задания и html-описания;
- форумы, комментарии и инструкции.

Рабочая стратегия:
1. Сначала собрать inventory страницы: что является видео, что слайдами, что методичкой.
2. Для текстовых страниц сразу сохранять markdown или `pdf`.
3. Для видео переходить в ветку транскриба, для презентаций - в ветку OCR и extraction структуры.

### Бауманка / BMSTU LMS
Типовые сущности:
- библиотека презентаций;
- вебинары;
- итоговые инструкции и методички;
- крупные блоки, где теория в презентации, а практика - в видео.

Рабочая стратегия:
1. Презентации использовать как semantic anchor: по ним легче размечать темы и термины.
2. Вебинар обрабатывать как источник комментариев, примеров и устных пояснений к слайдам.
3. После расшифровки всегда делать merge: `slides structure + transcript detail`.

## Ветки обработки
### Сценарий 1. Есть скачиваемое видео
Минимальный конвейер:
1. Сохранить `mp4`.
2. Вытащить аудио.
3. Прогнать транскрипцию.
4. Разбить текст по таймкодам и темам.
5. Сопоставить с презентацией или планом лекции.

Пример extraction audio:
```bash
ffmpeg -i lecture.mp4 -vn -ac 1 -ar 16000 lecture.wav
```

### Сценарий 2. Видео есть только во встроенном просмотре
Подход:
1. Открыть запись в вашей авторизованной сессии.
2. Снять локальный system audio в реальном времени.
3. Параллельно сохранить страницу курса, название занятия, дату и список материалов.
4. После записи прогнать тот же транскрипционный конвейер.

Важно:
- не пытаться восстанавливать структуру только из голого аудио;
- контекст страницы курса нужен отдельно: название, модуль, преподаватель, соседние материалы.

### Сценарий 3. Есть только слайды / PDF
Подход:
1. Сохранить `pdf` или `pptx`.
2. Сделать OCR, если это сканы или картинки.
3. Извлечь структуру: заголовки, формулы, списки тем, термины.
4. Пометить как `slides-only`, чтобы потом можно было дополнить видео.

### Сценарий 4. Видео + слайды + чат
Это лучший сценарий.

Нужно получить:
- transcript основного выступления;
- отдельный блок `Q&A`;
- отдельный список ссылок, терминов и домашних заданий;
- карту того, где устный комментарий дополняет или уточняет слайды.

## Транскрипция и нормализация
### Минимальный runtime
- `ffmpeg` для извлечения аудио;
- `faster-whisper` или эквивалентный локальный `Whisper`-runtime для распознавания;
- OCR для слайдов, если PDF не текстовый;
- `Codex` для последующей нормализации и раскладки по структуре vault.

### Что обязательно добавить на этапе нормализации
- название курса;
- дата лекции;
- платформа;
- преподаватель, если он известен;
- список ключевых тем;
- список задач или кейсов;
- список терминов, формул и инструментов;
- список ссылок на целевые доменные notes.

## Канонический markdown-шаблон для raw lecture note
```md
---
title: "Лекция - <курс> - <дата> - raw transcript"
kind: "capture"
domain: "cross-domain"
platform: "mts-link | moodle-hse | bmstu-lms"
course: "<название курса>"
lecture_date: "YYYY-MM-DD"
processing_stage: "raw"
source_type: "video | slides | mixed"
---

# Контекст
- курс:
- преподаватель:
- источник:
- соседние материалы:

# Таймкоды
- [00:00] ...

# Темы
- ...

# Задачи и кейсы
- ...

# Термины и формулы
- ...

# Что интегрировать в vault
- [[...]]
```

## Как раскладывать по vault
### Для HSE и Бауманки
- сырой transcript лучше сначала класть в `Inbox` или `07 Capture Drafts` домена;
- после нормализации поднимать в тематическую заметку соответствующего домена;
- если источник покрывает сразу несколько доменов, делать bridge-note и затем распределять содержание по target notes.

### Для вебинаров по ML и статистике
- отдельно вытаскивать:
  - definitions;
  - solved problems;
  - formulas and assumptions;
  - product/engineering implications.

Такой разбор лучше встраивается в `11.*`, `12.*` и другие практические notes, чем цельный поток текста.

## Качество и риски
- Автотранскрипт плохо держит формулы, английские термины и фамилии.
- OCR по слайдам часто ломает таблицы и подписи к графикам.
- В вебинарах нужно отделять основной рассказ от `Q&A`, иначе note становится шумной.
- Если в лекции много кода, его лучше сохранять отдельно от сплошного transcript, иначе теряется читаемость.

## Очередь приоритизации
Сначала стоит обрабатывать:
1. лекции, которые закрывают явный gap в домене;
2. экзаменационно важные вебинары;
3. записи, где устный комментарий сильно богаче презентации;
4. материалы, которые потом можно разнести по нескольким canonical notes.

## Следующий шаг для автоматизации
- Привязать этот поток к [[Технический продакт-менеджмент/90 Сервисные материалы/05 Архитектура Capture для Obsidian|архитектуре capture]].
- Делать queue-item на лекцию: `url/page title/platform/course/date/artifacts available`.
- После транскрипта запускать не один большой summary, а controlled decomposition:
  - `темы`;
  - `термины`;
  - `задачи`;
  - `выводы`;
  - `ссылки на target notes`.
- Текущая рабочая реализация live-sync лежит в `Scripts/automation/lecture_sync.py`, а реестр источников — в `Scripts/automation/lecture_sources.toml`.

## Связанные заметки
- [[Технический продакт-менеджмент/90 Сервисные материалы/04 Покрытие материалов Бауманка и ВШЭ]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/05 Архитектура Capture для Obsidian]]
- [[Технический продакт-менеджмент/Мой рабочий процесс (Workflow)]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/08 Автоматизация intake лекций - registry, sync и filing]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/09 Kanban - lecture intake]]
