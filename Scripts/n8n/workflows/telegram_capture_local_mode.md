# Telegram Capture Local Mode

Точный local-mode workflow для `n8n`, когда:

- `n8n` запущен на том же Mac, где лежит vault;
- Telegram приходит через webhook в локальный `n8n` за `https://` tunnel/reverse proxy;
- raw note пишется прямо в vault;
- потом `n8n` вызывает `Codex` через `Execute Command`.

Целевой поток:

`Telegram -> local n8n -> raw note in vault -> Execute Command -> Codex -> git push`

## Обязательные prerequisites

- локальный доступ `n8n` к директории vault
- публичный `https://` URL для `Telegram Trigger`
- `Execute Command` node включён
- `Codex CLI` доступен по пути:
  `/Applications/Codex.app/Contents/Resources/codex`
- wrapper уже лежит здесь:
  `/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/capture/run_codex_for_note.sh`

## Переменные окружения n8n

- `TELEGRAM_ALLOWED_USER_ID`
- `TELEGRAM_ALLOWED_GROUP_ID`
- `LOCAL_VAULT_PATH`
- `LOCAL_CAPTURE_BASE`
- `LOCAL_ATTACHMENT_BASE`

Пример:

```env
LOCAL_VAULT_PATH=/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан
LOCAL_CAPTURE_BASE=/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Технический продакт-менеджмент/Inbox/Telegram
LOCAL_ATTACHMENT_BASE=/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Технический продакт-менеджмент/Inbox/_attachments/telegram
```

## Ноды по порядку

### 1. `Telegram Trigger`

- Node: `Telegram Trigger`
- Updates:
  - `Message`
- Credentials:
  - твой Telegram bot credential

Это входная нода.

### 2. `Code — Normalize Telegram Update`

- Node: `Code`
- Mode: `Run Once for Each Item`

Код:

```javascript
const msg = $json.message ?? {};
const chat = msg.chat ?? {};
const from = msg.from ?? {};

const text = (msg.text ?? msg.caption ?? '').trim();
const isVoice = !!msg.voice;
const chatType = chat.type ?? 'unknown';
const scope = chatType === 'private' ? 'dm' : 'supergroup';

return {
  json: {
    telegram_message_id: String(msg.message_id ?? ''),
    telegram_chat_id: String(chat.id ?? ''),
    telegram_user_id: String(from.id ?? ''),
    telegram_username: from.username ?? '',
    telegram_scope: scope,
    chat_type: chatType,
    raw_text: text,
    voice_file_id: msg.voice?.file_id ?? '',
    voice_unique_id: msg.voice?.file_unique_id ?? '',
    message_date: msg.date ?? Math.floor(Date.now() / 1000),
  }
};
```

### 3. `IF — Allowed Sender And Chat`

- Node: `IF`
- Condition:
  - `{{$json.telegram_user_id === $env.TELEGRAM_ALLOWED_USER_ID}}`

Дополнительно удобно проверить chat:

```javascript
{{
  $json.telegram_scope === 'dm' ||
  $json.telegram_chat_id === $env.TELEGRAM_ALLOWED_GROUP_ID
}}
```

Итоговая логика:

- `true` -> дальше
- `false` -> `NoOp` или `Telegram Send Message` с отказом, если хочешь

### 4. `IF — Capture Intent`

Эта нода убирает шум из группы.

- Для `dm` пропускаем всё
- Для `supergroup` принимаем только сообщения с `/capture`

Expression:

```javascript
{{
  $json.telegram_scope === 'dm' ||
  $json.raw_text.startsWith('/capture')
}}
```

### 5. `Code — Detect Type And Build Paths`

- Node: `Code`
- Mode: `Run Once for Each Item`

Код:

```javascript
function slugify(value) {
  return String(value || '')
    .toLowerCase()
    .replace(/https?:\/\/\S+/g, '')
    .replace(/[^\p{L}\p{N}\s-]+/gu, ' ')
    .trim()
    .replace(/\s+/g, '-')
    .slice(0, 80) || 'capture';
}

const raw = $json.raw_text || '';
const cleaned = $json.telegram_scope === 'supergroup'
  ? raw.replace(/^\/capture\s*/i, '').trim()
  : raw;

const urlMatch = cleaned.match(/https?:\/\/\S+/);
const captureType = $json.voice_file_id
  ? 'voice'
  : (urlMatch && cleaned === urlMatch[0] ? 'link' : 'text');

const sourceUrl = urlMatch ? urlMatch[0] : '';
const ts = new Date(($json.message_date || Math.floor(Date.now() / 1000)) * 1000);

const year = String(ts.getFullYear());
const month = String(ts.getMonth() + 1).padStart(2, '0');
const day = String(ts.getDate()).padStart(2, '0');
const hh = String(ts.getHours()).padStart(2, '0');
const mm = String(ts.getMinutes()).padStart(2, '0');
const ss = String(ts.getSeconds()).padStart(2, '0');
const stamp = `${year}-${month}-${day} ${hh}${mm}${ss}`;

const slugBase = captureType === 'link'
  ? (sourceUrl || cleaned)
  : cleaned;

const noteFileName = `${stamp} - tg - ${captureType} - ${slugify(slugBase)}.md`;
const noteDir = `${$env.LOCAL_CAPTURE_BASE}/${year}/${month}`;
const notePath = `${noteDir}/${noteFileName}`;

const attachmentFileName = `${stamp} - tg-voice.ogg`;
const attachmentDir = `${$env.LOCAL_ATTACHMENT_BASE}/${year}/${month}`;
const attachmentPath = captureType === 'voice'
  ? `${attachmentDir}/${attachmentFileName}`
  : '';

return {
  json: {
    ...$json,
    cleaned_text: cleaned,
    capture_type: captureType,
    source_url: sourceUrl,
    year,
    month,
    stamp,
    noteDir,
    notePath,
    attachmentDir,
    attachmentPath,
    noteTitle: cleaned || sourceUrl || 'Telegram capture',
  }
};
```

### 6. `Switch — By Capture Type`

- Node: `Switch`
- Value:
  - `{{$json.capture_type}}`
- Cases:
  - `text`
  - `link`
  - `voice`

---

## Ветка `text` / `link`

### 7A. `Code — Build Markdown Text Note`

- Node: `Code`
- Mode: `Run Once for Each Item`

Код:

```javascript
const title = String($json.noteTitle || 'Telegram capture').replace(/"/g, '\\"');
const sourceUrl = $json.source_url || '';
const rawPayload = $json.cleaned_text || '-';

const markdown = `---
title: "${title}"
date_created: "${$json.stamp.slice(0, 10)}"
kind: "source"
source_url: "${sourceUrl}"
source_author: "Telegram"
domain: ""
status: "inbox"
processed: false
capture_source: "telegram"
capture_type: "${$json.capture_type}"
capture_stage: "raw"
telegram_scope: "${$json.telegram_scope}"
telegram_message_id: "${$json.telegram_message_id}"
telegram_chat_id: "${$json.telegram_chat_id}"
attachment_path: ""
domain_candidate: ""
tags:
  - inbox
  - source
  - telegram
---
## Source
- capture_source: telegram
- capture_type: ${$json.capture_type}

## Raw Payload
${rawPayload}

## Structured Summary
-

## Suggested Links
-

## Filing Actions
- New raw capture created by n8n.
`;

return {
  json: {
    ...$json,
    markdown,
  }
};
```

### 8A. `Convert to File — Markdown To Binary`

- Node: `Convert to File`
- Operation:
  - `Convert to text file`
- Input Field:
  - `markdown`
- File Name:
  - `={{$json.notePath.split('/').pop()}}`
- Put Output File In Field:
  - `data`

### 9A. `Read/Write Files From Disk — Write Raw Note`

- Node: `Read/Write Files From Disk`
- Operation:
  - `Write File`
- Binary Property:
  - `data`
- File Path:
  - `={{$json.notePath}}`

### 10A. `Execute Command — Codex Process Text/Link`

- Command:

```bash
/bin/zsh /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/capture/run_codex_for_note.sh "{{$json.notePath}}"
```

### 11A. `Telegram — Ack Text/Link`

- Node: `Telegram`
- Operation:
  - `Send Message`
- Chat ID:
  - `={{$json.telegram_chat_id}}`
- Text:

```text
Capture saved and sent to Codex:
{{$json.notePath}}
```

---

## Ветка `voice`

### 7B. `HTTP Request — Get Telegram File`

- Method: `GET`
- URL:

```text
=https://api.telegram.org/bot{{$credentials.telegramApi.accessToken}}/getFile?file_id={{$json.voice_file_id}}
```

### 8B. `HTTP Request — Download Voice`

- Method: `GET`
- URL:

```text
=https://api.telegram.org/file/bot{{$credentials.telegramApi.accessToken}}/{{$json.result.file_path}}
```

- Response Format:
  - `File`
- Put Output In Field:
  - `data`

### 9B. `Read/Write Files From Disk — Write Voice Attachment`

- Operation:
  - `Write File`
- Binary Property:
  - `data`
- File Path:
  - `={{$json.attachmentPath}}`

### 10B. `Code — Build Markdown Voice Note`

- Node: `Code`
- Mode: `Run Once for Each Item`

Код:

```javascript
const title = 'Telegram voice capture';

const markdown = `---
title: "${title}"
date_created: "${$json.stamp.slice(0, 10)}"
kind: "source"
source_url: ""
source_author: "Telegram"
domain: ""
status: "inbox"
processed: false
capture_source: "telegram"
capture_type: "voice"
capture_stage: "raw"
telegram_scope: "${$json.telegram_scope}"
telegram_message_id: "${$json.telegram_message_id}"
telegram_chat_id: "${$json.telegram_chat_id}"
attachment_path: "${$json.attachmentPath.replace($env.LOCAL_VAULT_PATH + '/', '')}"
domain_candidate: ""
tags:
  - inbox
  - source
  - telegram
---
## Source
- capture_source: telegram
- capture_type: voice

## Raw Payload
${$json.cleaned_text || '-'}

## Transcript
-

## Structured Summary
-

## Suggested Links
-

## Filing Actions
- New raw voice capture created by n8n.
`;

return {
  json: {
    ...$json,
    markdown,
  }
};
```

### 11B. `Convert to File — Voice Markdown To Binary`

- Operation:
  - `Convert to text file`
- Input Field:
  - `markdown`
- File Name:
  - `={{$json.notePath.split('/').pop()}}`
- Output Field:
  - `data`

### 12B. `Read/Write Files From Disk — Write Voice Note`

- Operation:
  - `Write File`
- Binary Property:
  - `data`
- File Path:
  - `={{$json.notePath}}`

### 13B. `Execute Command — Codex Process Voice`

- Command:

```bash
/bin/zsh /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Scripts/capture/run_codex_for_note.sh "{{$json.notePath}}"
```

### 14B. `Telegram — Ack Voice`

- Operation:
  - `Send Message`
- Chat ID:
  - `={{$json.telegram_chat_id}}`
- Text:

```text
Voice capture saved and sent to Codex:
{{$json.notePath}}
```

## Что делает Codex после этого

Worker:

- при необходимости делает STT через `faster-whisper`
- обновляет raw note до `capture_stage: enriched`
- выбирает `domain_candidate`
- либо создаёт draft в домене, либо оставляет note в inbox c `review_required: true`
- делает `git add/commit/push` только по capture-managed путям

## Рекомендуемая отладка

Проверь по порядку:

1. raw note реально создаётся в `Inbox/Telegram`
2. voice attachment реально появляется в `_attachments/telegram`
3. `Execute Command` видит `notePath`
4. в `Scripts/capture/logs/n8n-worker.log` нет traceback
5. note меняет `capture_stage` с `raw` на `enriched` или `filed`
