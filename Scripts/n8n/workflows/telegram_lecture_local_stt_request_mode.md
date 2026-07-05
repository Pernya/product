# Telegram Lecture Local STT Request Mode

Docker-safe mode:

`Telegram -> n8n (Docker) -> /automation/local_stt_requests/inbox/request-*.json -> macOS request consumer -> local STT worker -> outbox -> vault import`

Use this mode when:

- `n8n` runs in Docker
- lecture video tails should be transcribed on the local Mac
- direct `Execute Command` from the container to the host is not possible

## Preconditions

- `docker-compose.yml` mounts `${LOCAL_VAULT_PATH}/automation:/automation`
- local STT runtime is installed in `Scripts/automation/.venv`
- macOS host runs `Scripts/automation/run_local_stt_request_consumer.sh`
- Telegram credentials exist in `n8n`
- public HTTPS hostname is already working for `Telegram Trigger`

## Request contract

Request file:

`/automation/local_stt_requests/inbox/request-<request_id>.json`

Temporary write:

`/automation/local_stt_requests/inbox/request-<request_id>.tmp`

Payload:

```json
{
  "request_id": "lecture-stt-2026-05-07T18-40-19Z_7109119832_12345",
  "created_at": "2026-05-07T18:40:19Z",
  "source": "docker-n8n",
  "action": "run_next_batch",
  "batch_type": "quick",
  "batch_manifest": "",
  "model": "small",
  "language": "ru",
  "device": "cpu",
  "compute_type": "int8",
  "max_tasks": 1,
  "local_max_duration_minutes": 30,
  "local_max_jobs": 1
}
```

If `batch_manifest` is empty and `batch_type=quick`, the host consumer first builds `colab_stt/next_local_batch.json` with `local_max_duration_minutes`. If no eligible short jobs exist, no local STT task is queued. Use `balanced` only when you explicitly want the balanced Colab-style batch on the local worker.

## Trigger phrase

Recommended command:

- `/lecture-stt`
- `/lecture-stt balanced`
- `/lecture-stt quick`

Optional flags in the same message:

- `model=small`
- `lang=ru`
- `max=1`
- `local_max=30`
- `local_jobs=1`

Example:

```text
/lecture-stt quick model=small lang=ru max=1 local_max=30
```

## Nodes in order

1. `Telegram Trigger`
2. `Code — Normalize Telegram Update`
3. `IF — Allowed Sender And Chat`
4. `IF — Lecture STT Intent`
5. `Code — Build Local STT Request`
6. `Convert to File — Request JSON To Binary`
7. `Merge — Restore Request Context`
8. `Read/Write Files From Disk — Write Request Tmp`
9. `Execute Command — Atomic Rename Tmp To Json`
10. `Merge — Restore Ack Context`
11. `Telegram — Ack`

## 1. Telegram Trigger

- Updates: `Message`
- Credentials: your Telegram bot

## 2. Code — Normalize Telegram Update

```javascript
const msg = $json.message ?? {};
const chat = msg.chat ?? {};
const from = msg.from ?? {};
const text = (msg.text ?? msg.caption ?? '').trim();
const scope = (chat.type ?? 'unknown') === 'private' ? 'dm' : 'supergroup';

return {
  json: {
    telegram_message_id: String(msg.message_id ?? ''),
    telegram_chat_id: String(chat.id ?? ''),
    telegram_user_id: String(from.id ?? ''),
    telegram_scope: scope,
    raw_text: text,
    message_date: msg.date ?? Math.floor(Date.now() / 1000),
  }
};
```

## 3. IF — Allowed Sender And Chat

```javascript
={{ 
  $json.telegram_user_id === '7109119832' &&
  ($json.telegram_scope === 'dm' || $json.telegram_chat_id === '-1003844098030')
}}
```

## 4. IF — Lecture STT Intent

```javascript
={{ /^\/lecture-stt\b/i.test($json.raw_text || '') }}
```

## 5. Code — Build Local STT Request

```javascript
function safeId(value) {
  return String(value || '')
    .replace(/[^\p{L}\p{N}._-]+/gu, '_')
    .replace(/^-+/, 'neg_')
    .slice(0, 80) || 'id';
}

const raw = ($json.raw_text || '').trim();
const tokens = raw.split(/\s+/).filter(Boolean);
const args = tokens.slice(1);

let batchType = 'quick';
let model = 'small';
let language = 'ru';
let maxTasks = 1;
let localMaxDurationMinutes = 30;
let localMaxJobs = 1;

for (const token of args) {
  const low = token.toLowerCase();
  if (low === 'quick' || low === 'balanced') {
    batchType = low;
    continue;
  }
  if (low.startsWith('model=')) {
    model = token.split('=', 2)[1] || model;
    continue;
  }
  if (low.startsWith('lang=')) {
    language = token.split('=', 2)[1] || language;
    continue;
  }
  if (low.startsWith('max=')) {
    const parsed = Number(token.split('=', 2)[1]);
    if (Number.isFinite(parsed) && parsed > 0) {
      maxTasks = Math.min(5, Math.floor(parsed));
    }
    continue;
  }
  if (low.startsWith('local_max=') || low.startsWith('max_duration=')) {
    const parsed = Number(token.split('=', 2)[1]);
    if (Number.isFinite(parsed) && parsed > 0) {
      localMaxDurationMinutes = Math.min(240, Math.floor(parsed));
    }
    continue;
  }
  if (low.startsWith('local_jobs=')) {
    const parsed = Number(token.split('=', 2)[1]);
    if (Number.isFinite(parsed) && parsed > 0) {
      localMaxJobs = Math.min(5, Math.floor(parsed));
    }
  }
}

const ts = new Date(($json.message_date || Math.floor(Date.now() / 1000)) * 1000);
const iso = ts.toISOString().replace(/\.\d{3}Z$/, 'Z');
const compact = iso.replace(/:/g, '-');
const requestId = `lecture-stt-${compact}_${safeId($json.telegram_chat_id)}_${safeId($json.telegram_message_id)}`;
const queueRoot = '/automation/local_stt_requests';

const request = {
  request_id: requestId,
  created_at: iso,
  source: 'docker-n8n',
  action: 'run_next_batch',
  batch_type: batchType,
  batch_manifest: '',
  model,
  language,
  device: 'cpu',
  compute_type: 'int8',
  max_tasks: maxTasks,
  local_max_duration_minutes: localMaxDurationMinutes,
  local_max_jobs: localMaxJobs,
};

return {
  json: {
    ...$json,
    request_id: requestId,
    batch_type: batchType,
    model,
    language,
    max_tasks: maxTasks,
    local_max_duration_minutes: localMaxDurationMinutes,
    local_max_jobs: localMaxJobs,
    request_path_tmp: `${queueRoot}/inbox/request-${requestId}.tmp`,
    request_path_json: `${queueRoot}/inbox/request-${requestId}.json`,
    request_json: JSON.stringify(request, null, 2) + '\\n',
  }
};
```

## 6. Convert to File — Request JSON To Binary

- Operation: `Convert to Text File`
- Input Field: `request_json`
- File Name:

```javascript
={{`request-${$json.request_id}.tmp`}}
```

- Output Binary Field: `data`

## 7. Merge — Restore Request Context

- Mode: `Combine`
- Combine By: `Position`
- Number of Inputs: `2`

## 8. Read/Write Files From Disk — Write Request Tmp

- Operation: `Write File`
- Binary Property: `data`
- File Path:

```javascript
={{$json.request_path_tmp}}
```

## 9. Execute Command — Atomic Rename Tmp To Json

```bash
/bin/sh -lc 'mkdir -p /automation/local_stt_requests/inbox && mv "{{$json.request_path_tmp}}" "{{$json.request_path_json}}"'
```

## 10. Merge — Restore Ack Context

- Mode: `Combine`
- Combine By: `Position`
- Number of Inputs: `2`

## 11. Telegram — Ack

- Operation: `Send Message`
- Chat ID:

```javascript
={{$json.telegram_chat_id}}
```

- Text:

```text
Lecture STT request queued:
{{$json.request_id}}
batch={{$json.batch_type}} model={{$json.model}} lang={{$json.language}} max={{$json.max_tasks}} local_max={{$json.local_max_duration_minutes}}
```

## What happens next

The macOS host consumer:

- watches `automation/local_stt_requests/inbox`
- converts the request into a local STT cycle
- for `quick`, builds `next_local_batch.json` with duration guard before queueing
- for `balanced`, reads the current `next_balanced_batch.json`
- runs local transcription on the host
- imports results back into raw lecture notes
- refreshes `colab_stt/upload_ready` and the next recommended batch
