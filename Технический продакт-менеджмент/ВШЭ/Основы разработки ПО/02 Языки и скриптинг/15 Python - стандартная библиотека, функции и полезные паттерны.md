---
title: "15 Python - стандартная библиотека, функции и полезные паттерны"
kind: "resource"
module: "Языки и скриптинг"
domain: "software-engineering"
learning_stage: "advanced"
pm_value: "high"
source_pages: ""
source_docs:
  - "Python homework"
  - "mstu scripts"
depends_on:
  - "10 Python - синтаксис, функции, классы, тесты"
  - "11 Python-библиотеки и runtime-стек"
related:
  - "13 Как читать backend-сервис на FastAPI"
  - "60 Практикум по Python и Bash - задачи и решения"
status: "evergreen"
mastery: "understood"
date_created: 2026-04-19
tags:
  - technical-product-management
  - software-engineering
  - python
  - resource
---

# 15 Python - стандартная библиотека, функции и полезные паттерны

> [!summary]
> Эта заметка нужна не для академического Python, а для повседневного инженерного чтения: какие модули чаще всего встречаются, какие функции реально полезны техпродакту и как распознавать типовые паттерны в коде и скриптах.

## Какие модули нужно знать в первую очередь
### `os` и `pathlib`
Используются для работы с путями, файлами и переменными окружения.

Что важно видеть:
- `os.getenv("DATABASE_URL")` — конфиг читается из env vars;
- `Path("logs") / "app.log"` — безопасная сборка пути;
- `Path.exists()` — проверка наличия файлов и директорий.

Практический кейс:
- если скрипт ожидает `ENV` или путь к файлу, ты должен сразу понимать, где именно конфиг приходит в процесс и почему локально код может работать иначе, чем в контейнере.

### `json`
Почти любой сервис работает с JSON.

Базовые функции:
- `json.loads()` — строка JSON -> Python-объект;
- `json.dumps()` — Python-объект -> строка JSON.

Кейс:
- при чтении логов, API-ответов и конфигов ты должен уметь отличать сырую строку, сериализованный JSON и уже распарсенный словарь.

### `datetime`
Нужно для времени, дедлайнов, TTL и расчётов дат.

Что повторять:
- `datetime.now()`
- `timedelta(days=7)`
- разницу между naive и timezone-aware объектами времени.

Кейс:
- если видишь код очистки старых данных, почти всегда там есть сравнение `created_at < now - ttl`.

### `collections`
Часто используются:
- `defaultdict`
- `Counter`
- `deque`

Кейс:
- `Counter` полезен для быстрой агрегации событий;
- `defaultdict(list)` часто встречается в коде группировки;
- `deque` полезен для очередей и sliding window.

### `re`
Регулярные выражения нужны для логов, валидации, парсинга и grep-like обработки.

Что важно:
- `re.search()` — найти совпадение;
- `re.findall()` — достать все совпадения;
- не злоупотреблять regex там, где хватает нормального парсинга.

### `subprocess`
Нужен, когда Python-скрипт вызывает системные команды.

Типовой паттерн:
```python
import subprocess

result = subprocess.run(
    ["docker", "compose", "ps"],
    capture_output=True,
    text=True,
    check=False,
)
```

Кейс:
- если в проекте автоматизация завязана на shell-команды, это сразу мост между Python и Bash.

### `csv`
Полезен для импорта/экспорта табличных данных.

Кейс:
- выгрузка из админки, временный ETL, проверка входных данных до загрузки в БД.

### `statistics`
Минимальный аналитический набор без `pandas`:
- `mean`
- `median`
- `stdev`

Кейс:
- быстрый sanity check на числовых списках до построения полноценного пайплайна.

## Полезные встроенные функции
- `len()` — длина коллекции.
- `sorted()` — сортировка без мутации исходного объекта.
- `sum()` — быстрая агрегация чисел.
- `min()`, `max()` — границы.
- `enumerate()` — индекс + значение в цикле.
- `zip()` — склейка нескольких последовательностей.
- `any()`, `all()` — логические проверки по коллекции.
- `isinstance()` — проверка типа.

Практический кейс:
- если читаешь код валидации или фильтрации, `any()` и `all()` часто говорят о логике "хотя бы один критерий" vs "все критерии".

## Типовые Python-паттерны, которые нужно узнавать
### List comprehension
```python
emails = [user.email for user in users if user.is_active]
```

Что означает:
- фильтрация и преобразование в одну строку.

Риск:
- если выражение слишком длинное, падает читаемость; иногда лучше обычный цикл.

### Guard clause
```python
if not user:
    raise ValueError("User not found")
```

Смысл:
- код быстро отсекает некорректный путь и не тащит лишнюю вложенность.

### Try/except вокруг интеграции
```python
try:
    payload = response.json()
except ValueError:
    payload = {}
```

Смысл:
- внешний мир ненадёжен; интеграционный код почти всегда должен защищаться от кривого ответа.

### Pure function vs side effect
- `pure`: функция только вычисляет и возвращает результат;
- `side effect`: функция пишет в файл, БД, сеть, кэш, лог.

Для техпродакта это критично:
- pure-функции легче тестировать;
- side effects чаще ломают прод и требуют аккуратной эксплуатации.

## Как читать полезные сигналы в коде
- `@app.get(...)` или `router.post(...)` — входная точка API.
- `async def` — асинхронная функция; может ждать сеть, БД, брокер.
- `await` — место, где код уступает управление и ждёт I/O.
- `settings = Settings()` — конфиг централизован.
- `session.commit()` — транзакция записана.
- `logger.info/error` — operational signals.

## Короткие кейсы
### Кейс 1. Очистка старых файлов
```python
from datetime import datetime, timedelta
from pathlib import Path

cutoff = datetime.now() - timedelta(days=7)
for path in Path("tmp").glob("*"):
    if datetime.fromtimestamp(path.stat().st_mtime) < cutoff:
        path.unlink()
```

Что здесь понимать:
- работа со временем;
- обход файловой системы;
- destructive-действие `unlink()`.

### Кейс 2. Группировка ошибок по типу
```python
from collections import Counter

errors = ["db", "auth", "db", "timeout", "db"]
counts = Counter(errors)
```

Что здесь понимать:
- быстрая агрегация без SQL и pandas;
- это удобно для первичного анализа логов и инцидентов.

### Кейс 3. Чтение JSON-конфига
```python
import json
from pathlib import Path

config = json.loads(Path("config.json").read_text())
```

Что здесь понимать:
- конфиг может быть не только в env vars, но и в файле;
- формат и источник конфига влияют на delivery и сопровождение.

## Что повторять
- `Path`, `os.getenv`, `json.loads`, `json.dumps`
- `datetime`, `timedelta`
- `Counter`, `defaultdict`
- `subprocess.run`
- `sorted`, `zip`, `enumerate`, `any`, `all`
- `async def` и `await`
- pure function vs side effect

## Куда идти дальше
- Для production-стека переходи в [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/02 Языки и скриптинг/11 Python-библиотеки и runtime-стек|Python-библиотеки и runtime-стек]].
- Для чтения реального сервиса переходи в [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/02 Языки и скриптинг/13 Как читать backend-сервис на FastAPI|Как читать backend-сервис на FastAPI]].
