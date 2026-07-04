---
title: 15 Telegram control plane - registry
kind: service
domain: cross-domain
status: active
telegram_private_topics:
- name: Autopilot
  enabled: true
- name: Capture
  enabled: true
- name: Group Intel
  enabled: true
- name: HSE
  enabled: true
- name: Review
  enabled: true
- name: Повторение
  enabled: true
- name: Продуктовая аналитика
  enabled: true
- name: МУЦП и Avito
  enabled: true
- name: Цифровые бизнес-модели
  enabled: true
- name: Лидерство
  enabled: true
- name: Техноброкер
  enabled: true
- name: Задания и дедлайны
  enabled: true
telegram_read_scopes:
- scope_id: education-intel
  chat_id: '-1003844098030'
  chat_title: Education
  chat_mode: whole_chat
  allowed_thread_ids: []
  allowed_thread_titles: []
  ingest_mode: digest
  enabled: true
- scope_id: education-assignments
  chat_id: '-1003844098030'
  chat_title: Education
  chat_mode: forum_topics
  allowed_thread_ids: []
  allowed_thread_titles: []
  ingest_mode: assignment_watch
  enabled: false
---
# 15 Telegram control plane - registry

> [!summary]
> Эта note — source of truth для Telegram scope и fixed bot topics. Редактируйте frontmatter, а не runtime JSON.

## Как это устроено
- `telegram_private_topics` — фиксированные темы для write-surface бота.
- `telegram_read_scopes` — whitelist чатов и forum-topics, которые можно читать через ваш local read-only user session.
- `chat_mode: whole_chat` читает весь чат.
- `chat_mode: forum_topics` читает только `allowed_thread_ids`.
- `ingest_mode: digest` делает только digest.
- `ingest_mode: capture_candidates` создаёт signals для последующего manual capture.
- `ingest_mode: assignment_watch` ищет assignment/deadline-class сигналы для автопилота.

## Важные ограничения
- Telegram topics работают только в `forum supergroup`, не в обычном личном диалоге.
- Личный аккаунт Telegram используется только как `read-only user session`.
- Бот не должен писать в source-группы автоматически.

## Команды бота
- `/scopes`
- `/digest <scope-id>`
- `/search <scope-id> <query>`
- `/capture <scope-id> <message-ref>`
