# Automation Queue

Runtime queue for asynchronous `n8n -> Codex.app` jobs.

Layout:

- `inbox/` — new tasks
- `processing/` — tasks currently being handled
- `done/` — completed task payloads
- `failed/` — failed task payloads
- `results/` — execution results
- `state/` — state registry per task
- `locks/` — exclusive task locks
- `logs/` — worker logs

Only `*.json` files in `inbox/` are considered valid tasks.

## Local STT

For lecture video transcription there is a separate compatible queue under:

`Scripts/study/output/lecture_pipeline_pro_vault/manifests/local_stt/`

Flow:

- `colab_stt/next_quick_batch.json` or `next_balanced_batch.json`
- `lecture_local_stt_queue.py enqueue`
- `local_stt/queue/inbox`
- local STT worker
- `local_stt/outbox/local_stt_results_*.json`
- `lecture_colab_stt_sync.py import`-compatible import back into notes

This queue is intentionally separate from `automation/inbox`, because the heavy media/STT runtime should not block general Codex tasks.
