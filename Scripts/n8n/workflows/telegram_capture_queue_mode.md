# Telegram Capture Queue Mode

Docker-safe mode:

`Telegram -> n8n (Docker) -> /automation/inbox/task-*.json -> worker (macOS) -> Codex.app`

Use this mode when:

- `n8n` runs in Docker
- `Codex.app` is only available on the macOS host
- direct `Execute Command -> Codex` from the container is not possible

## Preconditions

- `docker-compose.yml` mounts `${LOCAL_VAULT_PATH}/automation:/automation`
- local worker is installed from `Scripts/automation/`
- Telegram credentials exist in `n8n`
- public HTTPS hostname is already working for `Telegram Trigger`

## Queue contract

Task file:

`/automation/inbox/task-<task_id>.json`

Temporary write:

`/automation/inbox/task-<task_id>.tmp`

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

## Nodes in order

1. `Telegram Trigger`
2. `Code — Normalize Telegram Update`
3. `IF — Allowed Sender And Chat`
4. `IF — Capture Intent`
5. `Code — Build Task Payload`
6. `Convert to File — JSON To Binary`
7. `Merge — Restore Task Context`
8. `Read/Write Files From Disk — Write Task Tmp`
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
const chatType = chat.type ?? 'unknown';
const scope = chatType === 'private' ? 'dm' : 'supergroup';
const threadTitle = msg.forum_topic_created?.name ?? msg.forum_topic_edited?.name ?? '';

return {
  json: {
    telegram_message_id: String(msg.message_id ?? ''),
    telegram_chat_id: String(chat.id ?? ''),
    telegram_chat_type: String(chatType),
    telegram_chat_title: String(chat.title ?? chat.username ?? chat.first_name ?? ''),
    telegram_user_id: String(from.id ?? ''),
    telegram_scope: scope,
    telegram_message_thread_id: String(msg.message_thread_id ?? ''),
    telegram_is_topic_message: Boolean(msg.is_topic_message),
    telegram_reply_to_message_id: String((msg.reply_to_message ?? {}).message_id ?? ''),
    telegram_thread_title: String(threadTitle),
    raw_text: text,
    message_date: msg.date ?? Math.floor(Date.now() / 1000),
  }
};
```

## 3. IF — Allowed Sender And Chat

```javascript
={{ 
  $json.telegram_user_id === '7109119832' &&
  (
    $json.telegram_scope === 'dm' ||
    $json.telegram_chat_id === '-1003844098030' ||
    (($env.AUTOPILOT_TELEGRAM_FORUM_CHAT_ID || '') !== '' && $json.telegram_chat_id === $env.AUTOPILOT_TELEGRAM_FORUM_CHAT_ID)
  )
}}
```

## 4. IF — Capture Intent

```javascript
={{ 
  $json.telegram_scope === 'dm' ||
  $json.raw_text.startsWith('/capture') ||
  (
    (($env.AUTOPILOT_TELEGRAM_FORUM_CHAT_ID || '') !== '') &&
    $json.telegram_chat_id === $env.AUTOPILOT_TELEGRAM_FORUM_CHAT_ID &&
    /^\/(start|done|block|snooze|drop|digest|search|capture|scopes)\b/i.test($json.raw_text || '')
  )
}}
```

## 5. Code — Build Task Payload

```javascript
function slugify(value) {
  return String(value || '')
    .toLowerCase()
    .replace(/[^\p{L}\p{N}\s-]+/gu, ' ')
    .trim()
    .replace(/\s+/g, '-')
    .slice(0, 40) || 'task';
}

function safeId(value) {
  return String(value || '')
    .replace(/[^\p{L}\p{N}._-]+/gu, '_')
    .replace(/^-+/, 'neg_')
    .slice(0, 80) || 'id';
}

const raw = $json.raw_text || '';
const sourceGroupId = $env.TELEGRAM_ALLOWED_GROUP_ID || '-1003844098030';
const isSourceGroupCapture = $json.telegram_scope === 'supergroup' && $json.telegram_chat_id === sourceGroupId && /^\/capture\b/i.test(raw);
const cleaned = isSourceGroupCapture ? raw.replace(/^\/capture\s*/i, '').trim() : raw;

const ts = new Date(($json.message_date || Math.floor(Date.now() / 1000)) * 1000);
const iso = ts.toISOString().replace(/\.\d{3}Z$/, 'Z');
const compact = iso.replace(/:/g, '-');
const chatId = safeId($json.telegram_chat_id);
const messageId = safeId($json.telegram_message_id);
const taskId = `${compact}_${chatId}_${messageId}_${slugify(cleaned)}`;
const queueRoot = '/automation';

const prompt = [
  'Обработай входящее сообщение из Telegram внутри Obsidian vault.',
  'Если это содержательная заметка или материал для базы знаний, разложи информацию по существующим notes или создай корректный draft.',
  'Если это короткий capture, сохрани и структурируй его безопасно.',
  '',
  `telegram_scope: ${$json.telegram_scope}`,
  `telegram_chat_id: ${$json.telegram_chat_id}`,
  `telegram_chat_type: ${$json.telegram_chat_type}`,
  `telegram_message_id: ${$json.telegram_message_id}`,
  `telegram_message_thread_id: ${$json.telegram_message_thread_id}`,
  `telegram_reply_to_message_id: ${$json.telegram_reply_to_message_id}`,
  `telegram_is_topic_message: ${$json.telegram_is_topic_message}`,
  '',
  'raw_text:',
  cleaned || '-',
].join('\\n');

const task = {
  task_id: taskId,
  created_at: iso,
  source: 'n8n',
  type: 'codex_job',
  payload: {
    prompt,
    telegram_meta: {
      scope: $json.telegram_scope,
      chat_id: $json.telegram_chat_id,
      chat_type: $json.telegram_chat_type,
      chat_title: $json.telegram_chat_title,
      user_id: $json.telegram_user_id,
      username: $json.telegram_username,
      message_id: $json.telegram_message_id,
      message_thread_id: $json.telegram_message_thread_id,
      is_topic_message: $json.telegram_is_topic_message,
      reply_to_message_id: $json.telegram_reply_to_message_id,
      thread_title: $json.telegram_thread_title,
    },
  },
};

return {
  json: {
    ...$json,
    cleaned_text: cleaned,
    task_id: taskId,
    task_path_tmp: `${queueRoot}/inbox/task-${taskId}.tmp`,
    task_path_json: `${queueRoot}/inbox/task-${taskId}.json`,
    task_json: JSON.stringify(task, null, 2) + '\\n',
  }
};
```

## 6. Convert to File — JSON To Binary

- Operation: `Convert to Text File`
- Input Field: `task_json`
- File Name:

```javascript
={{`task-${$json.task_id}.tmp`}}
```

- Output Binary Field: `data`

Why this is needed:

- `Convert to File` keeps the binary payload but drops the original `json`
- the next write step still needs `task_path_tmp`
- so we merge the original task context back by item position before writing

## 7. Merge — Restore Task Context

- Mode: `Combine`
- Combine By: `Position`
- Number of Inputs: `2`

Input 1:

- direct branch from `Build Task Payload`

Input 2:

- branch from `Convert Task JSON To File`

## 8. Read/Write Files From Disk — Write Task Tmp

- Operation: `Write File`
- Binary Property: `data`
- File Path:

```javascript
={{$json.task_path_tmp}}
```

## 9. Execute Command — Atomic Rename Tmp To Json

This command runs inside the `n8n` container and only renames a file inside the mounted queue.

```bash
/bin/sh -lc 'mv "{{$json.task_path_tmp}}" "{{$json.task_path_json}}"'
```

## 10. Merge — Restore Ack Context

- Mode: `Combine`
- Combine By: `Position`
- Number of Inputs: `2`

Input 1:

- direct branch from `Write Task Tmp`

Input 2:

- branch from `Atomic Rename Tmp To Json`

Why this is needed:

- `Execute Command` returns command output, not the full incoming task context
- `Ack` still needs `telegram_chat_id`, `telegram_message_id`, `telegram_message_thread_id` and `task_id`
- so we merge the rename result with the original write context before replying

## 11. HTTP Request — Ack

Use raw Telegram Bot API instead of the `Telegram` node, so the workflow preserves `message_thread_id` and replies inside the same thread/topic:

```javascript
=(() => {
  const payload = {
    chat_id: $json.telegram_chat_id,
    text: `Task queued for Codex:\n${$json.task_id.replace(/_/g, '-')}`,
    disable_web_page_preview: true,
  };
  if ($json.telegram_message_thread_id) {
    payload.message_thread_id = Number($json.telegram_message_thread_id);
  }
  if ($json.telegram_message_id) {
    payload.reply_parameters = { message_id: Number($json.telegram_message_id) };
  }
  return payload;
})()
```

## What happens next

The local worker:

- catches the new `.json` file via file system event
- validates the task
- takes a lock
- moves the task to `processing/`
- runs `Codex.app`
- writes `results/task-<id>.json`
- moves the task to `done/` or `failed/`
- updates `state/task-<id>.json`
