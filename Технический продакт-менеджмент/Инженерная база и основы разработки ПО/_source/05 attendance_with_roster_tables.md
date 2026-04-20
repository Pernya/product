# Required n8n Data Tables

Создайте в `n8n` эти таблицы до первого запуска workflow.

Повторный запуск workflow безопасен для этих таблиц, потому что запись идёт через `upsert` по стабильным ключам.

`students_master` и `students_quarantine` заполняются upload-workflow `attendance_roster_upload_form.json`.
Основной workflow `attendance_with_roster_import.json` читает roster уже из `students_master`.

## `attendance_raw`

Поля:
- `attendance_key`
- `record_type`
- `email`
- `student_name`
- `webinar`
- `event_date`
- `event_type`
- `group_name`
- `first_join_at`
- `last_leave_at`
- `presence_duration`
- `attendance_percent_num`
- `attendance_status`
- `imported_at`

Ключ для `upsert`:
- `attendance_key`

## `attendance_summary_partial`

Поля:
- `summary_key`
- `record_type`
- `email`
- `student_name`
- `observed_sessions_total`
- `observed_lectures_total`
- `observed_seminars_total`
- `present_count`
- `partial_count`
- `absent_count_observed`
- `avg_attendance_pct_observed_sum`
- `avg_attendance_pct_observed`
- `max_attendance_pct`
- `last_event_date`
- `attended_events_text`
- `updated_at`

Ключ для `upsert`:
- `summary_key`

## `students_master`

Поля:
- `roster_key`
- `record_type`
- `email`
- `full_name`
- `group_name`
- `group_num`
- `source_file`
- `imported_at`

Ключ для `upsert`:
- `email`

## `students_quarantine`

Поля:
- `roster_key`
- `record_type`
- `row_label`
- `group_name`
- `problem`
- `source_file`
- `imported_at`

Ключ для `upsert`:
- `roster_key`

## `attendance_final`

Поля:
- `final_key`
- `record_type`
- `email`
- `full_name`
- `group_name`
- `group_num`
- `expected_sessions_total`
- `expected_lectures_total`
- `expected_seminars_total`
- `observed_sessions_total`
- `present_count`
- `partial_count`
- `absent_count`
- `avg_attendance_pct`
- `last_event_date`
- `attended_events_text`
- `missed_events_text`
- `final_status`
- `updated_at`

Ключ для `upsert`:
- `final_key`
