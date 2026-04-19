---
title: "01 Study Dashboard"
kind: "index"
domain: "vault"
status: "evergreen"
tags:
  - technical-product-management
  - dashboard
  - study
  - dataview
---

# 01 Study Dashboard

> [!summary]
> Главный рабочий экран для обучения: отсюда видны текущий фокус, практика, очередь на повторение и недавний прогресс.

## Как пользоваться
1. Открыть сегодняшнюю заметку через [[daily/00 Daily Notes|Daily Notes]] или Calendar.
2. Выбрать 1 домен и 1 практикум.
3. Двигать `status` у note/exercise: `todo -> active -> review -> done`.
4. В конце недели открыть weekly review и пересобрать следующий фокус.

## Быстрые входы
- [[00 Home]]
- [[02 Study Workflow]]
- [[daily/00 Daily Notes|Daily Notes]]
- [[weekly/00 Weekly Reviews|Weekly Reviews]]

## Активный фокус
```dataview
TABLE WITHOUT ID
  file.link as "Note",
  module as "Module",
  domain as "Domain",
  pm_value as "PM Value",
  status as "Status"
FROM "Технический продакт-менеджмент"
WHERE status = "active" OR status = "todo"
SORT pm_value DESC, file.name ASC
```

## Очередь на повторение
```dataview
TABLE WITHOUT ID
  file.link as "Note",
  module as "Module",
  review_due as "Review Due",
  mastery as "Mastery"
FROM "Технический продакт-менеджмент"
WHERE status = "review" OR (review_due AND date(review_due) <= date(today))
SORT review_due ASC
```

## Последние выполненные практики
```dataview
TABLE WITHOUT ID
  file.link as "Exercise",
  module as "Module",
  date_completed as "Completed"
FROM "Технический продакт-менеджмент"
WHERE kind = "practice" AND date_completed
SORT date_completed DESC
LIMIT 15
```

## Снимок по доменам
```dataviewjs
const domains = [
  ["Enterprise Architecture", "Технический продакт-менеджмент/Архитектура предприятия"],
  ["ML / Data Science", "Технический продакт-менеджмент/Машинное обучение и Data Science"],
  ["Product Analytics", "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ"]
];

const rows = domains.map(([name, folder]) => {
  const pages = dv.pages(`"${folder}"`).where(p => p.file.ext === "md");
  const practice = pages.where(p => p.kind === "practice");
  const done = pages.where(p => (p.status ?? "").toLowerCase() === "done");
  const active = pages.where(p => ["active", "todo", "review", "draft"].includes((p.status ?? "").toLowerCase()));
  return [name, pages.length, practice.length, done.length, active.length];
});

dv.table(["Domain", "Notes", "Practice", "Done", "Open"], rows);
```

## Последние daily notes
```dataview
LIST
FROM "daily"
WHERE file.name != "00 Daily Notes"
SORT file.name DESC
LIMIT 7
```

## Последние weekly reviews
```dataview
LIST
FROM "weekly"
WHERE file.name != "00 Weekly Reviews"
SORT file.name DESC
LIMIT 6
```
