---
title: 12 Bash и Unix-инструменты для техпродакта
kind: concept
module: Языки и скриптинг
domain: software-engineering
learning_stage: core
pm_value: high
source_pages: ''
source_docs:
- Перняев__Bash_ДЗ_ipynb_.ipynb
- mstu/BASH_COMMANDS.md
depends_on:
- 01 SDLC - жизненный цикл разработки ПО
related:
- 20 PostgreSQL и SQL для техпродакта
- 60 Практикум по Python и Bash - задачи и решения
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- bash
- concept
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Языки и скриптинг
review_interval_days: 0
completion_state_auto: not-started
---

# 12 Bash и Unix-инструменты для техпродакта

> [!summary]
> Bash нужен не для того, чтобы стать системным админом, а чтобы читать логи, проверять конфиги, смотреть права, запускать окружение и быстро диагностировать, где реально проблема.

## Что показало твоё Bash-домашнее задание
В ноутбуке были такие сценарии:
- анализ логов PostgreSQL;
- поиск `ERROR` и `FATAL`;
- просмотр последних событий через `tail`;
- изменение `postgresql.conf` через `sed`;
- работа с правами через `chmod`;
- фильтрация и извлечение данных через `grep`, `awk`, `sed`.

Это очень хороший учебный набор: он почти один в один похож на повседневную диагностику dev/stage окружения.

## Команды, которые нужно знать без шпаргалки
### Навигация и просмотр
- `ls -lh`
- `pwd`
- `cat`
- `tail -n 5`

### Поиск по логам
- `grep -i "error" postgresql.log`
- `grep -i "fatal" postgresql.log`
- `grep -Eic 'error|fatal' postgresql.log`

### Текстовая обработка
- `sed`
- `awk`

### Права и директории
- `chmod 600 postgresql.conf`
- `chmod 644 postgresql.log`
- `mkdir backups`
- `chmod 750 backups`

## Что делают ключевые инструменты
### grep
Ищет строки по шаблону. Нужен для:
- ошибок;
- конкретного пользователя;
- текста запроса;
- имени сервиса.

### sed
Потоковый редактор. Нужен для:
- заменить значение в конфиге;
- удалить строки;
- быстро переписать файл без открытия редактора.

Пример из домашки:
```bash
sed -i 's/^max_connections.*/max_connections = 200/' postgresql.conf
```

### awk
Нужен, когда нужно взять только конкретные поля, колонки или позиции.

Типичный кейс:
- вытащить timestamp;
- оставить только message text;
- собрать мини-отчёт из логов.

## Практические кейсы
### Кейс 1. Анализ лога БД
Задача:
- найти ошибки;
- понять последние события;
- отделить `ERROR` от `FATAL`.

Команды:
```bash
grep -i "error" postgresql.log
grep -i "fatal" postgresql.log
tail -n 3 postgresql.log
```

### Кейс 2. Обновление конфига
Задача:
- поднять `max_connections`;
- показать хвост и весь файл.

Команды:
```bash
tail -n 1 postgresql.conf
cat postgresql.conf
sed -i 's/^max_connections.*/max_connections = 200/' postgresql.conf
```

### Кейс 3. Безопасные права
Идея:
- чувствительные конфиги не должны читать все подряд;
- логи можно читать шире, чем конфиги.

## Практический слой из `mstu`
Из `BASH_COMMANDS.md` видно, что shell нужен ещё и для:
- поднятия `venv`;
- запуска `docker compose`;
- healthcheck через `curl`;
- документационного pipeline;
- `kubectl apply`, `kubectl logs`, `kubectl rollout`.

То есть Bash для техпродакта - это язык операционных действий вокруг продукта.

## Что повторять
- `ls`, `cat`, `tail`
- `grep`
- `sed`
- `awk`
- `chmod`
- `mkdir`
- `curl`

## Частая ошибка
Не читать команду целиком. Например, в `sed -i 's/^max_connections.*/max_connections = 200/' file` важно понимать:
- что именно ищется;
- что заменяется;
- в каком файле происходит изменение.
