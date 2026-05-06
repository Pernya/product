---
title: "09 Kanban - lecture intake"
kind: "service"
domain: "vault"
status: "evergreen"
tags:
  - automation
  - lecture-capture
  - kanban
  - dataview
related:
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/08 Автоматизация intake лекций - registry, sync и filing|08 Автоматизация intake лекций - registry, sync и filing]]"
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/07 Конвейер извлечения лекций в текст - MTS Link, Moodle HSE и Бауманка|07 Конвейер извлечения лекций в текст - MTS Link, Moodle HSE и Бауманка]]"
---

# 09 Kanban - lecture intake

> [!summary]
> Эта note показывает все raw lecture notes, созданные `lecture-sync`, и даёт быстрый обзор, что уже превратилось в searchable text, а что ещё ждёт runtime, OCR или enrichment.

## Все raw lecture notes
```dataview
TABLE WITHOUT ID
  file.link AS "Raw note",
  domain_candidate AS "Domain",
  platform AS "Platform",
  course AS "Course",
  lecture_date AS "Date",
  transcript_status AS "Transcript",
  processed AS "Processed"
FROM "Технический продакт-менеджмент"
WHERE kind = "capture" AND (capture_source = "lecture-sync" OR capture_source = "lecture-pipeline-pro")
SORT lecture_date DESC, file.name ASC
```

## Что ещё не превратилось в текст
```dataview
TABLE WITHOUT ID
  file.link AS "Raw note",
  platform AS "Platform",
  course AS "Course",
  lecture_date AS "Date",
  transcript_status AS "Blocking status",
  artifact_path AS "Artifact"
FROM "Технический продакт-менеджмент"
WHERE kind = "capture"
  AND (capture_source = "lecture-sync" OR capture_source = "lecture-pipeline-pro")
  AND (
    transcript_status = "metadata_only"
    OR contains(transcript_status, "needs")
    OR contains(transcript_status, "failed")
    OR contains(transcript_status, "empty")
  )
SORT lecture_date DESC, file.name ASC
```

## Raw notes, которые ещё не разложены дальше
```dataview
TABLE WITHOUT ID
  file.link AS "Raw note",
  domain_candidate AS "Domain",
  platform AS "Platform",
  course AS "Course",
  lecture_date AS "Date",
  transcript_status AS "Transcript"
FROM "Технический продакт-менеджмент"
WHERE kind = "capture"
  AND (capture_source = "lecture-sync" OR capture_source = "lecture-pipeline-pro")
  AND processed = false
SORT lecture_date DESC, file.name ASC
```

## Операционные команды
```bash
Scripts/automation/run_lecture_sync.sh status
Scripts/automation/run_lecture_sync.sh run
```

## Связанные заметки
- [[Технический продакт-менеджмент/90 Сервисные материалы/08 Автоматизация intake лекций - registry, sync и filing]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/07 Конвейер извлечения лекций в текст - MTS Link, Moodle HSE и Бауманка]]
