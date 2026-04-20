# Codex Automation Queue Worker

This worker implements an event-driven queue between Dockerized `n8n` and local `Codex.app`.

Queue root:

`/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/automation`

Core guarantees:

- `n8n` only writes task files
- local worker watches `automation/inbox`
- every task uses a unique `task_id`
- locks and state files make processing idempotent
- startup reconcile recovers stale `processing/` tasks
- periodic reconcile closes the gap if a file system event is missed, without turning the worker into a busy-loop poller

## Setup

1. Create `Scripts/automation/.env` from `.env.example`.
2. Install worker dependencies:

```bash
python3 -m venv Scripts/automation/.venv
Scripts/automation/.venv/bin/pip install -r Scripts/automation/requirements-worker.txt
```

3. Test once:

```bash
Scripts/automation/run_queue_worker.sh --once
```

4. Install `launchd`:

```bash
cp Scripts/automation/com.pernya.codex-automation-queue.plist ~/Library/LaunchAgents/
launchctl unload ~/Library/LaunchAgents/com.pernya.codex-automation-queue.plist 2>/dev/null || true
launchctl load ~/Library/LaunchAgents/com.pernya.codex-automation-queue.plist
```

## Task format

Filename:

`task-<task_id>.json`

Payload:

```json
{
  "task_id": "2026-04-21T12-30-15Z_abc123",
  "created_at": "2026-04-21T12:30:15Z",
  "source": "n8n",
  "type": "codex_job",
  "payload": {
    "prompt": "..."
  }
}
```

## Worker mode

- default: long-running watcher + periodic reconcile
- `--once`: startup reconcile + inbox scan, then exit
