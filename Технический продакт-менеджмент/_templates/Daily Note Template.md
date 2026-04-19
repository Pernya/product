---
title: "<% tp.file.title %>"
date: <% tp.date.now("YYYY-MM-DD") %>
tags: [daily, log, journal]
---
# 🗓 <% tp.date.now("YYYY-MM-DD, dddd") %>

> [!info] Фокус дня (Что главное на сегодня?)
> <% tp.file.cursor(1) %>

## 🎯 Сделано / Изучено сегодня
*Dataview автоматически находит задачи с сегодняшней датой завершения на Канбан-доске и в других файлах:*

```dataview
TASK
FROM "Технический продакт-менеджмент"
WHERE contains(text, "<% tp.date.now("YYYY-MM-DD") %>") AND completed = true
```

## 🔬 Инсайты, Идеи и Эксперименты
*Записывайте сюда мысли, которые пришли по ходу изучения, или гипотезы (A/B тесты), которые хочется проверить в работе.*
- <% tp.file.cursor(2) %>

## 🔗 Новые заметки
*Какие новые файлы вы создали сегодня:*

```dataview
LIST
FROM "Технический продакт-менеджмент"
WHERE file.cday = date("<% tp.date.now("YYYY-MM-DD") %>")
  AND file.name != this.file.name
```
