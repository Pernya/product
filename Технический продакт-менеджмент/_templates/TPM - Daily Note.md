---
title: "<% tp.date.now("YYYY-MM-DD") %>"
date: <% tp.date.now("YYYY-MM-DD") %>
week: "<% tp.date.now("WW") %>"
tags:
  - daily
  - log
---
# 🗓 <% tp.date.now("dddd, D MMMM YYYY") %>

> [!info] Фокус дня
> 

---
## Inbox

- [ ] 

---
## 🔁 Повторить сегодня (#review)

```dataview
LIST
FROM "Технический продакт-менеджмент"
WHERE contains(tags, "review")
  AND (
    review_interval = 1
    OR (review_interval = 3 AND date(date_modified) <= date(today) - dur(3 days))
    OR (review_interval = 7 AND date(date_modified) <= date(today) - dur(7 days))
    OR (review_interval = 14 AND date(date_modified) <= date(today) - dur(14 days))
  )
SORT date_modified ASC
LIMIT 5
```

---
## ✅ Изучено сегодня

```dataview
TASK
FROM "Технический продакт-менеджмент"
WHERE contains(text, "<% tp.date.now("YYYY-MM-DD") %>") AND completed = true
```

---
## 📥 Inbox (необработанные материалы)

```dataview
LIST
FROM "Технический продакт-менеджмент/Inbox"
WHERE processed = false
SORT date_created ASC
```

---
## 💡 Инсайты и мысли дня

- 

---
## 📝 Новые заметки созданы сегодня

```dataview
LIST
FROM "Технический продакт-менеджмент"
WHERE file.cday = date("<% tp.date.now("YYYY-MM-DD") %>")
  AND file.name != this.file.name
SORT file.name ASC
```
