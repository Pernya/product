---
title: 60 Практикум по Python и Bash - задачи и решения
kind: practice
module: Практика и повторение
domain: software-engineering
learning_stage: practice
pm_value: high
source_pages: ''
source_docs:
- Python homework
- Bash homework
depends_on:
- 10 Python - синтаксис, функции, классы, тесты
- 12 Bash и Unix-инструменты для техпродакта
related:
- 99 Вопросы для повторения
status: review
mastery: practiced
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- practice
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Практика и повторение
review_interval_days: 0
completion_state_auto: not-started
---

# 60 Практикум по Python и Bash - задачи и решения

> [!summary]
> Ниже не просто список задач, а короткие solved-cases по твоим домашкам. Используй их для повторения через воспроизведение решения с нуля.

## Python
### Задача 1. Конвертер температур
Что проверить:
- умеешь ли быстро написать функцию;
- помнишь ли простой `pytest`-style assert.

Решение:
```python
def converter(f):
    return (f - 32) * 5 / 9

def test_converter():
    assert converter(32) == 0
```

### Задача 2. Поиск делителей
Идея:
- проход до корня;
- добавлять парные делители;
- убирать дубли через `set`.

### Задача 3. Валидация пользовательского ввода
Идея:
- цикл `while True`;
- преобразование типа;
- `try/except ValueError`.

Почему это важно:
- это тот же паттерн, что и в form validation/API validation, только на простом уровне.

## Bash
### Задача 1. Найти ошибки в логе PostgreSQL
Команды:
```bash
grep -i "error" postgresql.log
grep -i "fatal" postgresql.log
tail -n 3 postgresql.log
```

### Задача 2. Поменять параметр в конфиге
Команда:
```bash
sed -i 's/^max_connections.*/max_connections = 200/' postgresql.conf
```

### Задача 3. Настроить права
Команды:
```bash
chmod 600 postgresql.conf
chmod 644 postgresql.log
mkdir backups
chmod 750 backups
```

### Задача 4. Вытащить информацию из лога
Паттерн:
- `grep` отбирает строки;
- `awk` оставляет нужные поля;
- `sed` чистит шум.

## Как тренироваться
- сначала решай без подсказки;
- потом сверяйся с этой заметкой;
- потом объясняй вслух, зачем нужна каждая команда или строка кода.
