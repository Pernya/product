---
title: 16 Bash patterns - pipes, grep, sed, awk, find, xargs и диагностика
kind: method
module: Языки и скриптинг
domain: software-engineering
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- Bash homework
- mstu bash_command_catalog.rst
depends_on:
- 12 Bash и Unix-инструменты для техпродакта
- 14 Каталог команд shell, git, curl и окружения
related:
- 63 Command Deck - Bash, Docker, kubectl, SQL
- 60 Практикум по Python и Bash - задачи и решения
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- bash
- method
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Языки и скриптинг
review_interval_days: 0
completion_state_auto: not-started
---

# 16 Bash patterns - pipes, grep, sed, awk, find, xargs и диагностика

> [!summary]
> Сила Bash не в отдельных командах, а в паттернах: взять поток данных, отфильтровать, сократить, посчитать, передать дальше. Эта заметка нужна, чтобы ты видел shell как язык расследования, а не как набор разрозненных CLI.

## Главная идея shell
В shell почти всё строится вокруг потока:
- команда читает вход;
- преобразует данные;
- отдаёт результат дальше.

Именно поэтому `pipe` так важен:
```bash
docker compose logs python-app | grep -i error
```

Смысл:
- сначала получаем поток логов;
- потом оставляем только нужные строки.

## Паттерн 1. Найти симптом
### `grep`
Используй, когда уже знаешь, что именно ищешь:
- `error`
- `fatal`
- имя пользователя;
- конкретный endpoint;
- строку конфига.

Примеры:
```bash
grep -i "error" postgresql.log
grep -Eic 'error|fatal' postgresql.log
docker compose logs --tail 200 python-app | grep -i timeout
```

Когда полезно:
- первая фильтрация шума;
- проверка гипотезы по логам;
- быстрый счёт количества совпадений.

## Паттерн 2. Взять только нужные поля
### `awk`
Используй, когда данные разбиты на колонки или поля.

Мышление:
- `grep` отвечает на вопрос "есть ли строка";
- `awk` отвечает на вопрос "какая часть строки мне нужна".

Примеры:
```bash
awk '{print $1, $2, $3}' postgresql.log
docker compose ps | awk '{print $1, $4}'
```

Практический кейс:
- из длинного списка процессов или логов оставить только timestamp, сервис и статус.

## Паттерн 3. Массово поменять текст
### `sed`
Используй, когда нужно переписать значение в конфиге или шаблоне.

Примеры:
```bash
sed -i 's/^max_connections.*/max_connections = 200/' postgresql.conf
sed -n '1,40p' postgresql.conf
```

Что важно:
- `s/old/new/` — операция замены;
- `-i` — менять файл на месте;
- перед `-i` всегда полезно понимать, что именно матчится.

Анти-паттерн:
- запускать destructive `sed -i` без чтения файла до и после.

## Паттерн 4. Найти файлы и применить действие
### `find`
Нужен, когда важно искать по дереву файлов:
```bash
find . -name '*.md'
find . -type f | wc -l
find logs -type f -mtime -1
```

Кейсы:
- найти все миграции;
- найти все markdown-notes;
- найти свежие логи или временные файлы.

### `xargs`
Нужен, когда результат одной команды становится аргументами для другой.

Пример мышления:
```bash
find . -name '*.py' | xargs rg 'async def'
```

Смысл:
- сначала нашли файлы;
- затем прогнали поиск по содержимому.

Для техпродакта это важно как pattern, даже если ты сам не будешь писать длинные one-liners каждый день.

## Паттерн 5. Сортировка и дедупликация
### `sort`, `uniq`, `wc`
Примеры:
```bash
docker compose logs python-app | grep -i error | sort | uniq
docker compose logs python-app | grep -i error | wc -l
```

Кейс:
- понять, одна и та же ошибка повторяется или есть несколько разных классов проблем.

## Паттерн 6. Посмотреть начало, конец и живой поток
### `head`, `tail`
```bash
head -n 20 postgresql.conf
tail -n 20 postgresql.log
tail -f postgresql.log
```

Когда полезно:
- `head` — быстро понять структуру файла;
- `tail -n` — увидеть последние события;
- `tail -f` — наблюдать, как проблема воспроизводится в реальном времени.

## Паттерн 7. Сохранить вывод и одновременно видеть его
### `tee`
```bash
python3 scripts/generate_docs.py --clean --skip-html | tee /tmp/docs.log
```

Зачем:
- видеть вывод прямо сейчас;
- сохранить его для разбора позже.

Кейс:
- pre-release checks, documentation build, временная диагностика.

## Паттерн 8. Диагностика по слоям через shell
### Compose
```bash
docker compose ps
docker compose logs --tail 200 python-app
docker compose exec python-app env | sort
```

### HTTP
```bash
curl -fsS http://localhost:8000/health
curl -fsS http://localhost:8000/readiness
curl -I http://localhost:8080
```

### Kubernetes
```bash
kubectl get pods -n mstu
kubectl describe pod <pod-name> -n mstu
kubectl logs --tail=300 <pod-name> -n mstu
```

## Короткие кейсы
### Кейс 1. В логах слишком много шума
Решение:
```bash
docker compose logs --tail 300 python-app | grep -Ei 'error|fatal|timeout'
```

### Кейс 2. Нужно быстро понять, какие сервисы не running
Решение:
```bash
docker compose ps
docker compose ps --status running --services
```

### Кейс 3. Нужно найти все notes по Kubernetes
Решение:
```bash
find 'Технический продакт-менеджмент' -name '*.md' | grep 'Kubernetes'
```

### Кейс 4. Нужно проверить readiness после релиза
Решение:
```bash
curl -i http://localhost:8000/readiness
```

## Что повторять
- pipe `|`
- `grep`
- `awk`
- `sed`
- `find`
- `xargs`
- `sort`, `uniq`, `wc`
- `head`, `tail`, `tee`

## Главная мысль
Shell — это не “набор магических команд”, а короткий язык вопросов к системе:
- что запущено;
- где ошибка;
- какой файл важен;
- какой сигнал подтверждает гипотезу.
