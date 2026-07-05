---
title: "23 HSE STT backlog - sync-state handoff"
kind: "service"
domain: "cross-domain"
status: "active"
generated_at: "2026-07-05T15:40:30+03:00"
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
| Processed Kinescope jobs | `3` |
| Remaining Kinescope jobs | `178` |
| Balanced batches | `104` |
| Quickstart batches | `118` |
| Current quick batch | `quick-01` |
| Current quick jobs | `3` |
| Current quick duration | `179.6 min` |
| Local smoke batches | `micro-01`, `micro-02`, `micro-03` |
| Local smoke jobs | `3` |
| Local smoke duration | `83.6 min` |
| Local active batch | none |
| Next local batch | `no_eligible_jobs` under `30 min` |

## Backlog по route
| Route | Jobs | Minutes |
| --- | ---: | ---: |
| `hse-distributed-teams` | 26 | 3410.5 |
| `hse-digital-product-management-models` | 23 | 1964.0 |
| `hse-data-science-for-business` | 20 | 1959.8 |
| `hse-corporate-leadership` | 19 | 2228.9 |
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
- Drive queue seed: `~/Downloads/colab_drive_queue_seed.zip`
- Notebook: `Scripts/study/lecture_kinescope_retry_colab.ipynb`
- Drive outbox target: `MyDrive/lecture_stt_queue/outbox/colab_stt_results.json`
- Jobs: `hse-technobroker`, `hse-technobroker`, `hse-corporate-leadership`

## Local smoke-test batch
- Batch file: `Scripts/study/output/lecture_pipeline_pro_vault/manifests/colab_stt/next_local_batch.json`
- Micro alias: `Scripts/study/output/lecture_pipeline_pro_vault/manifests/colab_stt/next_micro_batch.json`
- Selector status: `no_eligible_jobs` for `<=30 min`; next available quick jobs are `44.1`, `64.3`, `71.1 min`.
- Safe `cycle` behavior: без explicit `--batch-manifest` команда сначала строит `next_local_batch.json`; если он пустой, queue не пополняется.
- Docker/n8n request path smoke-test: `codex-safe-selector-test` processed into `automation/local_stt_requests/done` without starting STT, because no eligible local jobs exist.
- Queue tasks: `local-stt-micro-01-35315bd25f28`, `local-stt-micro-02-e5cbb8e113d4`, `local-stt-micro-03-584584a330ab`
- Result `micro-01`: `extracted`, `12084` chars, imported into UX/UI raw note.
- Result `micro-02`: `extracted`, `13856` chars, imported into MУЦП raw note.
- Result `micro-03`: `extracted`, `32598` chars, imported into corporate leadership raw note.
- Queue paths: `Scripts/study/output/lecture_pipeline_pro_vault/manifests/local_stt/queue/done/task-local-stt-micro-01-35315bd25f28.json`, `Scripts/study/output/lecture_pipeline_pro_vault/manifests/local_stt/queue/done/task-local-stt-micro-02-e5cbb8e113d4.json`, `Scripts/study/output/lecture_pipeline_pro_vault/manifests/local_stt/queue/done/task-local-stt-micro-03-584584a330ab.json`
- Runtime: `faster_whisper=true`, `yt_dlp=true`, `ffmpeg=true` через `Scripts/automation/.venv`

## Команды продолжения
```bash
python3 Scripts/study/lecture_colab_stt_sync.py export-sync-state \
  --output-dir Scripts/study/output/lecture_pipeline_pro_vault/manifests/colab_stt \
  --target-batch-minutes 180 \
  --metadata-workers 8
```

```bash
Scripts/automation/.venv/bin/python Scripts/study/lecture_local_stt_queue.py prepare-local-batch \
  --max-duration-minutes 30 \
  --max-jobs 1 \
  --batch-id local-auto-next \
  --update-micro-alias

Scripts/automation/.venv/bin/python Scripts/study/lecture_local_stt_queue.py status
Scripts/automation/.venv/bin/python Scripts/study/lecture_local_stt_queue.py cycle --max-tasks 1 --max-idle-loops 1
Scripts/automation/run_local_stt_worker.sh --once --max-tasks 1
Scripts/automation/.venv/bin/python Scripts/study/lecture_local_stt_queue.py import-outbox
```

```bash
python3 Scripts/study/lecture_colab_stt_sync.py import \
  --results-manifest "$HOME/Downloads/colab_stt_results.json" \
  --source-id-contains hse
```

## Правило приоритизации
- Для локального STT брать короткие элементы до 25-30 минут; 40+ минут отправлять в Colab/GPU или запускать только фоновым worker.
- Для Colab брать `quick-01`, если нужен быстрый прогресс across routes.
- Для глубокого закрытия дисциплины фильтровать export по `--source-id-contains hse-<route>`, но помнить, что текущая реализация фильтра — AND, не OR.
- После каждого import запускать `lecture_material_normalizer.py --all`, чтобы новые transcripts сразу попадали в concept/practice/cards/kanban layer.
