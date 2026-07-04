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

Local STT request consumer:

```bash
Scripts/automation/install_local_stt_request_consumer.sh
Scripts/automation/local_stt_request_consumer_status.sh
Scripts/automation/uninstall_local_stt_request_consumer.sh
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

## Local STT Queue

For `kinescope`-style video tails there is now a second automation layer that complements the existing `Colab` flow:

- queue/orchestrator: `Scripts/study/lecture_local_stt_queue.py`
- worker wrapper: `Scripts/automation/run_local_stt_worker.sh`
- cycle wrapper: `Scripts/automation/run_local_stt_cycle.sh`
- docker request consumer: `Scripts/automation/run_local_stt_request_consumer.sh`
- optional deps: `Scripts/automation/requirements-local-stt.txt`

Queue root:

`Scripts/study/output/lecture_pipeline_pro_vault/manifests/local_stt/`

What it does:

- enqueues the current `next_quick_batch.json` or `next_balanced_batch.json`
- downloads media locally via `yt-dlp`
- transcribes with local `faster-whisper` or `whisper`
- emits a `colab_stt_results.json`-compatible outbox manifest
- imports that manifest back into raw lecture notes
- refreshes `colab_stt/upload_ready` markers and the next recommended batch
- optionally consumes Docker-safe request files from `automation/local_stt_requests/inbox`

Typical commands:

```bash
Scripts/automation/run_local_stt_cycle.sh
Scripts/automation/run_local_stt_worker.sh --once
Scripts/automation/run_local_stt_request_consumer.sh --once
python3 Scripts/study/lecture_local_stt_queue.py status
```

Recommended setup:

```bash
Scripts/automation/.venv/bin/pip install -r Scripts/automation/requirements-local-stt.txt
brew install ffmpeg
```

For full automation with Docker `n8n`, use a shared bind mount and let `n8n` only write request JSON files into:

`automation/local_stt_requests/inbox`

Then run `run_local_stt_request_consumer.sh` on the Mac via `launchd`.

## Personal Autopilot

There is also a separate local-first orchestrator for the study vault:

- script: `Scripts/automation/personal_autopilot.py`
- wrapper: `Scripts/automation/run_personal_autopilot.sh`
- launchd plist: `Scripts/automation/com.pernya.personal-autopilot.plist`
- installer: `Scripts/automation/install_personal_autopilot.sh`
- status: `Scripts/automation/personal_autopilot_status.sh`

What it does:

- reads `00 Учебный Roadmap (Kanban)` plus the HSE board and sync state
- reads product analytics `19 Output artifact factory` and promotes concrete outputs over passive study
- picks at most `1-3` committed tasks
- creates and updates dedicated `kind: action` notes
- creates fillable `kind: output` workbench drafts for product-analytics output action notes
- reuses existing output draft paths from registry/action frontmatter, so daily runs do not duplicate the same workbench
- regenerates `00 Output Workbench - active drafts` from the current action/draft state
- rejects `/done` for output-backed action notes until the linked workbench has checked `Finish Checklist` plus non-empty `Draft Output`, `Decision`, and `Next action`
- writes the central service note and enriches daily/weekly notes
- sends Telegram enforcement pings and polls bot commands back in
- tries Apple Calendar first and falls back to `ICS` if Calendar is unavailable
- demotes stale `committed` / `in-progress` action notes when they have not moved for weeks, so old tasks do not permanently occupy WIP

Typical commands:

```bash
python3 Scripts/automation/personal_autopilot.py run --dry-run
python3 Scripts/automation/personal_autopilot.py run
python3 Scripts/automation/personal_autopilot.py handle-command '/start ap-xxxxxxxxxxxx'
Scripts/automation/install_personal_autopilot.sh
Scripts/automation/personal_autopilot_status.sh
```

## Telegram Control Plane

Telegram now has a separate control-plane layer on top of the vault:

- script: `Scripts/automation/telegram_control_plane.py`
- wrapper: `Scripts/automation/run_telegram_control_plane.sh`
- launchd plist: `Scripts/automation/com.pernya.telegram-control-plane.plist`
- installer: `Scripts/automation/install_telegram_control_plane.sh`
- status: `Scripts/automation/telegram_control_plane_status.sh`

What it does:

- keeps a registry note in Obsidian as source of truth for Telegram scopes and fixed bot topics
- bootstraps fixed topic mappings when the write surface is a `forum supergroup`
- keeps read-side Telegram scopes `read-only` via a local MTProto user session
- writes digest artifacts and Telegram-derived task signals back into the vault
- provides thread-aware bot replies for local command handlers

Important platform reality:

- fixed Telegram topics require a `forum supergroup`
- a normal private bot DM cannot have topics, so the control plane will mark that as `degraded`
- read-only user-session mode needs `TG_API_ID` + `TG_API_HASH` and a one-time authorized session on the Mac

Typical commands:

```bash
python3 Scripts/automation/telegram_control_plane.py run --dry-run
python3 Scripts/automation/telegram_control_plane.py run
python3 Scripts/automation/telegram_control_plane.py handle-command '/scopes'
python3 Scripts/automation/telegram_control_plane.py auth-user-session --phone '+7...'
python3 Scripts/automation/telegram_control_plane.py list-dialogs --groups-only
python3 Scripts/automation/telegram_control_plane.py list-topics --chat-id -100...
Scripts/automation/install_telegram_control_plane.sh
Scripts/automation/telegram_control_plane_status.sh
```
