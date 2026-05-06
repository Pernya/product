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
- worker can use an ASCII symlink workdir for `Codex.app`, so the vault may stay in its current path even if it contains Cyrillic characters

## Setup

1. Create `Scripts/automation/.env` from the active template `Scripts/automation/.env.example`.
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
Scripts/automation/install_launch_agent.sh
```

5. Check status:

```bash
Scripts/automation/queue_status.sh
```

6. Queue a manual smoke-test task:

```bash
Scripts/automation/enqueue_test_task.sh
```

Optional cleanup:

```bash
Scripts/automation/uninstall_launch_agent.sh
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

## Lecture Sync

For `MTS Link` / `Moodle` / local lecture drops there is a separate producer layer:

- registry: `Scripts/automation/lecture_sources.toml`
- sync script: `Scripts/automation/lecture_sync.py`
- wrapper: `Scripts/automation/run_lecture_sync.sh`

What it does:

- polls source inventories or local watch folders
- stages lecture artifacts into the target domain `_source`
- creates raw lecture notes in `Capture Drafts`
- queues Codex enrichment jobs into `automation/inbox`

Typical commands:

```bash
Scripts/automation/run_lecture_sync.sh status
Scripts/automation/run_lecture_sync.sh run
```

Auth model for closed platforms:

- inventory pages can be fetched with cookies from env, e.g. `BMSTU_LMS_COOKIE` or `HSE_MOODLE_COOKIE`
- for Chrome-backed sessions, `browser_profile_dir = "Profile 9"` lets the sync read cookies directly from the local browser profile when the wrapper runs under `Scripts/automation/.venv`
- `inventory_snapshot_path` can keep the fetched HTML in `_source/.../_inventory/` for debugging and repeatable parsing
- `hse.ispringlearn.ru` is handled as a special case: the sync opens `/app/user-portal/courses`, extracts the CSRF token, reads `/api/user_portal/courses` and `/api/user_portal/courses/completed` for course discovery, then drills into `/content/info/<course_id>/get_learning_path_structure` and `/content/get_info` to resolve concrete lecture/material items with direct `/view/.../from/<course_id>` refs
- after that, `view_content_item_ajax` is used to resolve the best final ref for each module: external `redirect_url` for links, direct `download_url` for downloadable files, or `view_url` for HTML5 presentations
- if direct fetch is brittle, use `inventory_mode = "local_html"` with a saved HTML export
- if video/files are only accessible from your browser session, point `watch_folders` to a local downloads folder and let the sync pick up new artifacts automatically
