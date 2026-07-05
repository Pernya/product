---
title: "14 Очереди automation и STT - health"
kind: "service"
domain: "cross-domain"
status: "active"
tags:
  - technical-product-management
  - automation
  - queue-health
---

# 14 Очереди automation и STT - health

> [!summary]
> Снимок очередей и launchd на `2026-07-05T11:49:29+03:00`.

| queue | launchd | degraded | inbox | processing | failed | done |
| --- | --- | --- | --- | --- | --- | --- |
| codex-automation-queue | running | yes | 0 | 0 | 168 | 28 |
| local-stt | running | no | 1 | 0 | 0 | 4 |
| personal-autopilot | running | no | 0 | 0 | 0 | 0 |
| telegram-control-plane | running | no | 0 | 0 | 0 | 0 |

## Интерпретация degraded
- `codex-automation-queue` degraded из-за накопленных `lecture-sync` задач, которые падали на запуске Codex/MCP (`Transport channel closed`, exit code 1).
- 2026-07-04 добавлен локальный fallback `Scripts/automation/lecture_material_normalizer.py`: новые `lecture-sync` задачи могут закрывать первый слой enrichment без отдельного agent run.
- Содержательный HSE layer уже сгенерирован в `10 Дисциплины/*/{00 Навигация,01 Концепты,02 Практика,03 Повторение}`; failed queue теперь показывает старую историю worker failures, а не отсутствие доступа к материалам.

## STT handoff 2026-07-05
- `lecture_colab_stt_sync.py export-sync-state` пересобрал Colab/STT queue из `automation/state/lecture_sync_state.json`.
- Текущий Colab backlog: `181` Kinescope jobs, `122` balanced batches, `147` quickstart batches.
- `~/Downloads/colab_next_quick_batch.json` синхронизирован с `quick-01`: `4` jobs, `127.7` min.
- Для локального smoke test создан `next_micro_batch.json`: `1` job, `19.5` min, курс `hse-ux-ui-analytics`.
- Local STT runtime через `Scripts/automation/.venv` готов: `faster_whisper=true`, `yt_dlp=true`, `ffmpeg=true`.
