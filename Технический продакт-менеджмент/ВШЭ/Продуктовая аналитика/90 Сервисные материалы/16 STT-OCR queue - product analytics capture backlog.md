---
title: "16 STT-OCR queue - product analytics capture backlog"
kind: "service"
domain: "product-analytics"
status: "active"
created: 2026-06-29
updated_at: 2026-07-02
source_manifest: "[[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/90 Сервисные материалы/14 Capture Drafts batch classification - 2026-06-29|14 Capture Drafts batch classification - 2026-06-29]]"
tags:
  - product-analytics
  - capture-cleanup
  - stt
  - ocr
  - queue
---

# 16 STT-OCR queue - product analytics capture backlog

> [!summary]
> Рабочая очередь для capture notes, которые нельзя повышать в canonical/course-layer без STT, transcript или OCR. Эта очередь создана из [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/90 Сервисные материалы/14 Capture Drafts batch classification - 2026-06-29|14 Capture Drafts batch classification - 2026-06-29]].

## Scope

| Bucket | Count | Канал | Правило |
|---|---:|---|---|
| `needs_stt_or_transcript` | 66 + 16 SCORM child videos | Colab/local STT or platform transcript | сначала искать готовый transcript/media artifact, потом STT |
| `needs_ocr` | 27 | OCR/visual pass | не пересказывать по названию файла; нужен текст или visual extraction |

## Priority by course

| Priority | Course | STT/transcript | OCR | Reason |
|---:|---|---:|---:|---|
| 1 | Техноброкер | 19 | 17 | больше всего заданий, PDF-кейсов и business-analysis artifacts |
| 2 | Инновационное лидерство | 18 | 0 | много lecture recordings, нужен слой роста/стартапов/инвестиций |
| 3 | Цифровые бизнес-модели | 12 | 5 | стратегический слой product analytics и UCP/ЦБМ |
| 4 | Маркетинг и запуск цифровых продуктов | 9 | 0 | GTM/project assignment context |
| 5 | Продуктовая аналитика | 24 | 5 | core analytics slides, AARRR/HEART/growth hacking и SCORM-видео по метрикам |

## Batch policy

| Batch | Size | Contents | Done means |
|---|---:|---|---|
| `stt-batch-01-technobroker` | 8-12 | записи/лекции Техноброкера с максимальной связью с заданиями | transcript imported, notes reclassified as `text_bearing` or `integrated` |
| `ocr-batch-01-technobroker-pdf` | 8-10 | PDF-кейсы и финмодель/инвестмемо/скоринг | extracted text exists, unique тезисы перенесены в `73.*` или practice notes |
| `stt-batch-02-innovation-leadership` | 8-12 | лекции 1-7 Инновационного лидерства | тезисы перенесены в `72.*` и leadership/UCP notes |
| `stt-batch-03-cbm` | 8-12 | лекции/семинары ЦБМ | тезисы перенесены в `85-92`, ЦБМ cockpit и exam bank |
| `stt-batch-05-product-analytics-video` | 8 | видео-лекции 1-8 и семинары 1-2 по продуктовой аналитике | transcript imported, примеры и требования к ДЗ перенесены в `75.P1` и `iSpring humanized overview` |
| `stt-batch-06-product-analytics-scorm` | 16 | Kinescope-видео из iSpring SCORM онлайн-курса | child-notes imported, метрики/дашборды/NSM/A-B добавлены в `iSpring humanized overview`, карточки и `75.P1` |
| `ocr-batch-02-product-analytics` | 5 | legacy/duplicate PDF-slides, если в карточке нет `pdf_text_extracted_python` | запускать только если новый sync снова даст неполный PDF или image-only PDF |

## Do not process

- `metadata_only` bucket не отправлять в STT/OCR автоматически: это audit trail, source card или короткий material card.
- `integrated` bucket не прогонять повторно.
- `text_bearing = 0` на момент classification; новые text-bearing появятся только после STT/OCR/import.

## Queue inputs

| Input | Use |
|---|---|
| [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/90 Сервисные материалы/14 Capture Drafts batch classification - 2026-06-29#Sample: `needs_stt_or_transcript`|Sample: needs_stt_or_transcript]] | стартовый список STT/transcript candidates |
| [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/90 Сервисные материалы/14 Capture Drafts batch classification - 2026-06-29#Sample: `needs_ocr`|Sample: needs_ocr]] | стартовый список OCR candidates |
| [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/90 Сервисные материалы/15 Metadata-only capture manifest - 2026-06-29|15 Metadata-only capture manifest]] | не повышать без дополнительного artifact/text |

## Output routing after extraction

| Course | Primary target |
|---|---|
| Продуктовая аналитика | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/02 Метрики и аналитика/11 Метрики продукта — полная система|11 Метрики продукта]], [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/02 Метрики и аналитика/12 Decision architecture - metric charter, OEC и guardrails|12 Decision architecture]], [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/02 Метрики и аналитика/14.1 Tracking plan, event contracts и analytics QA|14.1 Tracking plan]] |
| Цифровые бизнес-модели | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/00 Навигация/92 ЦБМ - Расшифровки курса, кейсы и экзаменационные акценты|92 ЦБМ - расшифровки, кейсы и акценты]], `85-91` |
| Маркетинг и запуск | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Маркетинг и запуск цифровых продуктов/00 Навигация/71 Маркетинг, go-to-market и системный запуск цифровых продуктов|71 Маркетинг и запуск]] |
| Инновационное лидерство | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Инновационное лидерство/01 Концепты/72.1 Innovation leadership - идея, культура, стратегия роста и масштабирование|72.1 Innovation leadership]], [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Лидерство в корпоративной среде/00 Навигация/00 Leadership cockpit - экзамен, практика, повторение|Leadership cockpit]] |
| Техноброкер | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Техноброкер/01 Концепты/73.1 Техноброкер - от боли до invest memo|73.1 Техноброкер]], [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Техноброкер/02 Практика/73.P1 Практика и домашние задания - валидация, трекшн, финмодель|73.P1 Практика Техноброкер]] |

## Operational checklist

- [ ] Экспортировать `stt-batch-01-technobroker` в Colab/local STT queue.
- [ ] Экспортировать `ocr-batch-01-technobroker-pdf` в OCR queue.
- [ ] Экспортировать `stt-batch-05-product-analytics-video`, если цель прохода — добить HSE Product Analytics.
- [ ] Загрузить `stt-batch-06-product-analytics-scorm` в Colab: `~/Downloads/colab_next_scorm_product_analytics_batch.json`.
- [ ] После импорта результатов обновить classification manifest.
- [ ] Перенести уникальные тезисы в target notes.
- [ ] Пометить обработанные capture notes как `processed: true`, `status: integrated`.
- [ ] Обновить [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/00 Навигация/03 Router - слои, дубли и правила пересборки|03 Router]], когда очередь будет фактически обработана.

## Current state

| State | Meaning |
|---|---|
| queued | 66 STT/transcript + 27 OCR candidates выделены и имеют routing policy |
| not yet processed | тяжёлая STT/OCR обработка не запускалась в этом проходе |
| product analytics progress | PDF-презентации 1-6 уже имеют text-bearing слой; SCORM онлайн-курс разобран в 16 child-notes; основной дефицит теперь video transcript |
| next action | если нужен максимум по продуктовой аналитике, загрузить SCORM batch или `stt-batch-05-product-analytics-video`; если нужен общий backlog, начать с `stt-batch-01-technobroker` и `ocr-batch-01-technobroker-pdf` |

## Prepared batch: HSE Product Analytics video

Собрано `2026-07-02` через `export-sync-state`, то есть из актуального `automation/state/lecture_sync_state.json`, а не из старого `hse_vault_batch_summary.json`.

| File | Use |
|---|---|
| `/Users/sanalpernyaev/Downloads/colab_next_product_analytics_batch.json` | загрузить в `lecture_kinescope_retry_colab.ipynb` |
| `Scripts/study/output/lecture_pipeline_pro_vault/manifests/colab_stt/product_analytics_video_state/QUEUE.md` | посмотреть все 7 очередей по продуктовой аналитике |
| `Scripts/study/output/lecture_pipeline_pro_vault/manifests/colab_stt/product_analytics_video_state/upload_ready/CURRENT_BATCH.md` | текущий upload-ready marker |

Текущий recommended quick batch:

| Batch | Material | Duration | Status |
|---|---|---:|---|
| `quick-01` | `Записи лекций - Лекции 3-4` | 143.2 min | READY |

После импорта результата запустить:

```bash
python3 "/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/study/lecture_colab_stt_sync.py" import \
  --results-manifest "$HOME/Downloads/colab_stt_results.zip" \
  --output-dir "/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/study/output/lecture_pipeline_pro_vault/manifests/colab_stt/product_analytics_video_state" \
  --source-id-contains "hse-product-analytics-moodle" \
  --downloads-next-quick "$HOME/Downloads/colab_next_product_analytics_batch.json"
```

## Prepared batch: HSE Product Analytics SCORM online course

Собрано `2026-07-02` через `Scripts/study/ispring_scorm_kinescope_extract.py`. SCORM-пакет `Дополнительные материалы - Онлайн-курс` оказался не текстовой страницей, а контейнером из `16` Kinescope-видео общей длительностью `219.1` минут.

| File | Use |
|---|---|
| `/Users/sanalpernyaev/Downloads/colab_next_scorm_product_analytics_batch.json` | загрузить в `lecture_kinescope_retry_colab.ipynb` |
| `Scripts/study/output/lecture_pipeline_pro_vault/manifests/colab_stt/product_analytics_scorm_online_course/QUEUE.md` | посмотреть SCORM STT queue |
| `Scripts/study/output/lecture_pipeline_pro_vault/manifests/colab_stt/product_analytics_scorm_online_course/upload_ready/CURRENT_BATCH.md` | текущий upload-ready marker |
| [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/09 Capture Drafts/2026/07/material raw - дополнительные-материалы-онлайн-курс|SCORM parent index]] | карта 16 видео и ссылки на child-notes |

Текущий recommended quick batch:

| Batch | Material | Duration | Status |
|---|---|---:|---|
| `quick-01` | `Онлайн-курс SCORM: 16 Kinescope videos` | 219.1 min | READY |

После импорта результата SCORM-batch запустить:

```bash
python3 "/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/study/lecture_colab_stt_sync.py" import \
  --results-manifest "$HOME/Downloads/colab_stt_results.zip" \
  --output-dir "/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/study/output/lecture_pipeline_pro_vault/manifests/colab_stt/product_analytics_scorm_online_course" \
  --downloads-next-quick "$HOME/Downloads/colab_next_scorm_product_analytics_batch.json" \
  --no-refresh-export
```

Затем обновить очередь SCORM:

```bash
"/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/automation/run_product_analytics_scorm_sync.sh"
```

Automation hook для n8n/cron/heartbeat: `Scripts/automation/run_product_analytics_scorm_sync.sh`.
