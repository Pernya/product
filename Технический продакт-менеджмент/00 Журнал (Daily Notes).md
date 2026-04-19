---
title: "00 Журнал (Daily Notes)"
tags: [dashboard, journal, aggregation]
---
# 📔 Сводный Журнал обучения и инсайтов

> [!summary] 
> На этом дашборде плагин **Dataview** автоматически собирает все ваши ежедневные записи (Daily Notes). Вам не нужно обновлять эту страницу руками — она всегда актуальна.

## 📅 Последние записи

```dataview
TABLE 
  date AS "Дата",
  length(file.tasks) AS "Всего задач в дне",
  length(filter(file.tasks, (t) => t.completed)) AS "Выполнено"
FROM "Технический продакт-менеджмент/Daily"
WHERE file.name != "Daily Note Template"
SORT date DESC
```

## 🔬 Лента инсайтов (Все эксперименты)
*Здесь автоматически собираются все пункты, записанные в ваших Daily-заметках под заголовком "Инсайты, Идеи и Эксперименты".*

```dataview
LIST item.text
FROM "Технический продакт-менеджмент/Daily"
FLATTEN file.lists as item
WHERE meta(item.section).subpath = "Инсайты, Идеи и Эксперименты"
```
