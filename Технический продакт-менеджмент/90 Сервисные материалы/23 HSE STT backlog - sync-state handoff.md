---
title: "23 HSE STT backlog - sync-state handoff"
kind: "service"
domain: "cross-domain"
status: "active"
generated_at: "2026-07-05T14:29:30+03:00"
tags:
  - technical-product-management
  - hse
  - stt
  - lecture-capture
  - automation
related:
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/07 Конвейер извлечения лекций в текст - MTS Link, Moodle HSE и Бауманка|07 Конвейер извлечения лекций в текст]]"
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/14 Очереди automation и STT - health|14 Очереди automation и STT - health]]"
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/04 Покрытие материалов Бауманка и ВШЭ|04 Покрытие материалов Бауманка и ВШЭ]]"
---

# HSE STT backlog - sync-state handoff

> [!summary]
> 2026-07-05 Colab/STT handoff пересобран не из старого `hse_vault_batch_summary.json`, а напрямую из `automation/state/lecture_sync_state.json`. Это подхватывает nested iSpring дисциплины: портфель, UX/UI, DS, распределенные команды, МУЦП, корпоративное лидерство и исследования.

## Текущее состояние
| Метрика | Значение |
| --- | ---: |
| Processed Kinescope jobs | `2` |
| Remaining Kinescope jobs | `179` |
| Balanced batches | `122` |
| Quickstart batches | `146` |
| Current quick batch | `quick-01` |
| Current quick jobs | `3` |
| Current quick duration | `151.4 min` |
| Local smoke batches | `micro-01`, `micro-02` |
| Local smoke jobs | `2` |
| Local smoke duration | `40.6 min` |
| Local active batch | `micro-03` (`processing`, 43.0 min) |

## Backlog по route
| Route | Jobs | Minutes |
| --- | ---: | ---: |
| `hse-distributed-teams` | 26 | 3410.5 |
| `hse-digital-product-management-models` | 23 | 1964.0 |
| `hse-corporate-leadership` | 20 | 2271.9 |
| `hse-data-science-for-business` | 20 | 1959.8 |
| `hse-software-engineering` | 16 | 1707.8 |
| `hse-ux-ui-analytics` | 13 | 1285.6 |
| `hse-project-portfolio-management` | 13 | 1838.7 |
| `hse-digital-business-models` | 12 | 1242.5 |
| `hse-marketing-launch` | 10 | 1392.7 |
| `hse-technobroker` | 9 | 943.5 |
| `hse-product-analytics-moodle` | 7 | 1223.8 |
| `hse-innovation-leadership` | 6 | 1113.9 |
| `hse-product-research-basics` | 4 | 597.9 |

## Текущий Colab batch
- Batch file: `Scripts/study/output/lecture_pipeline_pro_vault/manifests/colab_stt/next_quick_batch.json`
- Upload copy: `~/Downloads/colab_next_quick_batch.json`
- Upload bundle: `Scripts/study/output/lecture_pipeline_pro_vault/manifests/colab_stt/upload_ready/colab_next_batch_upload_bundle.zip`
- Jobs: `hse-corporate-leadership`, `hse-technobroker`, `hse-technobroker`

## Local smoke-test batch
- Batch file: `Scripts/study/output/lecture_pipeline_pro_vault/manifests/colab_stt/next_micro_batch.json`
- Queue tasks: `local-stt-micro-01-35315bd25f28`, `local-stt-micro-02-e5cbb8e113d4`
- Result `micro-01`: `extracted`, `12084` chars, imported into UX/UI raw note.
- Result `micro-02`: `extracted`, `13856` chars, imported into MУЦП raw note.
- Active `micro-03`: `local-stt-micro-03-584584a330ab`, route `hse-corporate-leadership`, 43.0 min, currently `processing`.
- Queue paths: `Scripts/study/output/lecture_pipeline_pro_vault/manifests/local_stt/queue/done/task-local-stt-micro-01-35315bd25f28.json`, `Scripts/study/output/lecture_pipeline_pro_vault/manifests/local_stt/queue/done/task-local-stt-micro-02-e5cbb8e113d4.json`
- Runtime: `faster_whisper=true`, `yt_dlp=true`, `ffmpeg=true` через `Scripts/automation/.venv`

## Команды продолжения
```bash
python3 Scripts/study/lecture_colab_stt_sync.py export-sync-state \
  --output-dir Scripts/study/output/lecture_pipeline_pro_vault/manifests/colab_stt \
  --target-batch-minutes 180 \
  --metadata-workers 8
```

```bash
Scripts/automation/.venv/bin/python Scripts/study/lecture_local_stt_queue.py status
Scripts/automation/run_local_stt_worker.sh --once --max-tasks 1
Scripts/automation/.venv/bin/python Scripts/study/lecture_local_stt_queue.py import-outbox
```

```bash
python3 Scripts/study/lecture_colab_stt_sync.py import \
  --results-manifest "$HOME/Downloads/colab_stt_results.zip" \
  --source-id-contains hse
```

## Правило приоритизации
- Для локального STT брать следующий короткий элемент из `next_quick_batch.json` как `micro-03+`, чтобы закрывать tail без длинной блокировки.
- Для Colab брать `quick-01`, если нужен быстрый прогресс across routes.
- Для глубокого закрытия дисциплины фильтровать export по `--source-id-contains hse-<route>`, но помнить, что текущая реализация фильтра — AND, не OR.
- После каждого import запускать `lecture_material_normalizer.py --all`, чтобы новые transcripts сразу попадали в concept/practice/cards/kanban layer.
