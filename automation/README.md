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
