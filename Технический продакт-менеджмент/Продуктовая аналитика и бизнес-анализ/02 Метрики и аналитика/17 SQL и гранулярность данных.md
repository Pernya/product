---
title: 17 SQL и гранулярность данных
kind: theory
module: Метрики и аналитика
domain: product-analytics
learning_stage: advanced
pm_value: high
status: active
mastery: understood
canonical_role: deep-dive
canonical_target:
- "14 SQL, события и корректность данных"
tags:
- technical-product-management
- product-analytics
- sql
- data-architecture
- granularity
- review
- review/product-analytics
- review/concepts
study_read: false
study_practiced: false
review_group: Метрики и аналитика
review_interval_days: 0
completion_state_auto: not-started
---

# 🗄 17 SQL и гранулярность данных

> [!summary]
> Стратегические решения, принятые на основе некорректных данных, стоят дорого. Главная причина аналитических катастроф — непонимание гранулярности: что именно представляет одна строка в таблице.

> [!info]
> Эта заметка оставлена как deep-dive по `grain`, fan-out и DWH-моделированию. Канонический вход в тему данных для продуктовой аналитики: [[14 SQL, события и корректность данных]].

---

## 🔬 Что такое гранулярность (Grain)

**Гранулярность** = определение того, что является одной уникальной записью в таблице.

Перед любым SQL-запросом задайте себе вопрос:
> *«Что представляет собой одна строка в этой таблице?»*

---

## 📦 Три типа гранулярности

| Тип | Что хранит одна строка | Когда использовать | Пример |
| :--- | :--- | :--- | :--- |
| **Транзакционная** (Transaction Grain) | Одно атомарное событие в момент времени | Детальный анализ, максимальная гибкость | Клик, добавление в корзину, факт оплаты |
| **Периодический снимок** (Periodic Snapshot) | Агрегированный статус за интервал | Регулярные отчёты, снижение нагрузки | Ежедневный баланс, MAU за месяц |
| **Накопительный снимок** (Accumulating Snapshot) | Весь жизненный цикл процесса | Анализ узких мест (bottleneck) | Заказ: дата создания → сборки → отправки → доставки |

> [!tip] Хранить сырые данные
> Всегда сохраняйте данные на максимально возможном уровне детализации. Ранняя агрегация приводит к безвозвратной потере контекста — в будущем вы не сможете посмотреть нужный разрез.

---

## 🏗 Star Schema: Факты и Измерения

В современных хранилищах данных (DWH) используется схема «Звезда»:

```
         [Dim: Users]
              │
[Dim: Date]──[Fact: Orders]──[Dim: Products]
              │
         [Dim: Regions]
```

| Тип таблицы | Гранулярность | Что хранит |
| :--- | :--- | :--- |
| **Fact Table** | Высокая (транзакционная) | Числовые факты: сумма, количество, длительность |
| **Dimension Table** | Низкая | Описательный контекст: кто, что, где, когда |

---

## 💥 Проблема Fan-out (Размножение строк)

**Fan-out** — самая опасная ошибка в SQL. Возникает при JOIN таблиц с **несовпадающей гранулярностью**.

### Наглядный пример

```sql
-- Задача: посчитать выручку по категориям товаров
-- НЕПРАВИЛЬНО: JOIN без учёта гранулярности
SELECT c.category_name, SUM(o.amount) as revenue
FROM orders o
JOIN product_categories c ON o.product_id = c.product_id
GROUP BY c.category_name;
```

**Проблема:** Если один продукт относится к 3 категориям («Электроника», «Скидки», «Подарки»), строка заказа на **$100** будет продублирована трижды → `SUM()` вернёт **$300** вместо **$100**.

### Правильный паттерн: Aggregate-then-Join

```sql
-- ПРАВИЛЬНО: сначала агрегируем, потом соединяем
WITH order_totals AS (
    -- Шаг 1: агрегируем до нужного уровня
    SELECT product_id, SUM(amount) as revenue
    FROM orders
    GROUP BY product_id
),
product_primary_category AS (
    -- Шаг 2: оставляем одну категорию на продукт
    SELECT product_id, category_name
    FROM product_categories
    WHERE is_primary = true  -- или используем ROW_NUMBER()
)
-- Шаг 3: только теперь JOIN с одинаковой гранулярностью
SELECT pc.category_name, SUM(ot.revenue) as total_revenue
FROM order_totals ot
JOIN product_primary_category pc ON ot.product_id = pc.product_id
GROUP BY pc.category_name;
```

---

## ✅ Чеклист безопасного JOIN

Перед каждым соединением таблиц проверьте:

- [ ] **Что = одна строка в таблице A?**
- [ ] **Что = одна строка в таблице B?**
- [ ] Совпадает ли гранулярность? Если нет → агрегировать сначала
- [ ] Нет ли у ключа соединения значений `NULL`?
- [ ] Проверить кардинальность: `SELECT COUNT(*), COUNT(DISTINCT key) FROM table`
- [ ] После JOIN проверить: `SELECT COUNT(*) FROM result` — не увеличилось ли число строк неожиданно?

> [!important] Золотое правило
> **JOIN выполняется только тогда, когда гранулярность обеих таблиц одинакова.** Если не одинакова — используйте CTE или подзапрос для предварительной агрегации.

---

## 🎯 Практические паттерны

### Паттерн 1: Проверка кардинальности перед JOIN
```sql
-- Всегда проверяйте уникальность ключа соединения
SELECT 
    COUNT(*) as total_rows,
    COUNT(DISTINCT user_id) as unique_users,
    COUNT(*) - COUNT(DISTINCT user_id) as duplicates
FROM your_table;
```

### Паттерн 2: ROW_NUMBER для устранения дублей
```sql
-- Если нужна одна запись на пользователя — берём последнюю
WITH latest_records AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY created_at DESC) as rn
    FROM user_events
)
SELECT * FROM latest_records WHERE rn = 1;
```

### Паттерн 3: Когортный запрос (Retention)
```sql
-- Retention по когортам (месяц первой сессии)
SELECT 
    DATE_TRUNC('month', first_session) as cohort_month,
    DATE_DIFF('month', first_session, session_date) as period,
    COUNT(DISTINCT user_id) * 100.0 / MAX(cohort_size) as retention_rate
FROM user_sessions
JOIN (
    SELECT user_id, MIN(session_date) as first_session,
           COUNT(DISTINCT user_id) OVER (PARTITION BY DATE_TRUNC('month', MIN(session_date))) as cohort_size
    FROM user_sessions GROUP BY user_id
) cohorts USING (user_id)
GROUP BY 1, 2
ORDER BY 1, 2;
```

---

## 🔗 Связанные заметки

- [[14 SQL, события и корректность данных]] — базовые концепции событийных данных
- [[11 Метрики продукта — полная система]] — что считаем с помощью этих запросов
- [[DataviewJS — Снимок по доменам]] — Inbox: применение аналогичного подхода в Dataview

> [!note] #review
> Объясни проблему Fan-out своими словами. Что произойдёт, если таблицу заказов (1 строка = 1 заказ) JOIN-нуть с таблицей тегов (1 товар = несколько тегов)?
> Назови три ситуации, когда нужно использовать CTE перед JOIN.
