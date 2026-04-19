---
title: "DataviewJS — Снимок по доменам"
date_created: 2026-04-19
kind: "source"
domain: "vault"
source_url: ""
status: "inbox"
processed: false
tags:
  - inbox
  - dataview
  - dashboard
  - snippet
---

# 📊 DataviewJS — Умный снимок по доменам

> [!info] Источник
> Извлечено из `01 Study Dashboard.md` — продвинутый DataviewJS-скрипт, который считает заметки по доменам с разбивкой на practice/done/active. Не дублируется в Мастер-дашборде.

> [!tip] Как использовать
> Скопируй блок кода в `00 Мастер-дашборд.md` в раздел "Снимок по доменам" — он покажет живую таблицу с прогрессом по всем трём доменам.

---

## Скрипт (вставить в Мастер-дашборд)

~~~dataviewjs
const domains = [
  ["🏢 Enterprise Architecture", "Технический продакт-менеджмент/Архитектура предприятия"],
  ["🤖 ML / Data Science", "Технический продакт-менеджмент/Машинное обучение и Data Science"],
  ["📊 Product Analytics", "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ"]
];

const rows = domains.map(([name, folder]) => {
  const pages = dv.pages(`"${folder}"`).where(p => p.file.ext === "md");
  const practice = pages.where(p => p.kind === "practice");
  const done = pages.where(p => (p.status ?? "").toLowerCase() === "done");
  const active = pages.where(p => ["active", "todo", "review"].includes((p.status ?? "").toLowerCase()));
  const pct = pages.length > 0 ? Math.round(done.length / pages.length * 100) : 0;
  return [name, pages.length, practice.length, done.length, active.length, pct + "%"];
});

dv.table(["Домен", "Всего", "Практик", "✅ Done", "🔄 Open", "% готово"], rows);
~~~

---

## Также из 01 Study Dashboard: Очередь на повторение с полем `review_due`

> [!warning] Требует поля `review_due` в frontmatter
> Для работы этого блока нужно добавить поле `review_due: YYYY-MM-DD` в заметки.

~~~dataview
TABLE WITHOUT ID
  file.link as "Заметка",
  module as "Модуль",
  review_due as "Повторить до",
  mastery as "Уровень мастерства"
FROM "Технический продакт-менеджмент"
WHERE status = "review" OR (review_due AND date(review_due) <= date(today))
SORT review_due ASC
~~~

---

## ➡️ Следующий шаг
- [ ] Вставить DataviewJS-скрипт в `00 Мастер-дашборд.md`
- [ ] Добавить поле `review_due` в шаблон `TPM - Теоретическая заметка.md`

**Связанные файлы:**
- [[00 Мастер-дашборд]]
- [[Система статусов и мастерства]]
- [[_templates/TPM - Теоретическая заметка]]
