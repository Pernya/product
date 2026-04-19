---
title: "All ML Exercises"
kind: "index"
domain: "machine-learning"
status: "evergreen"
tags:
  - technical-product-management
  - machine-learning
  - practice
  - dataview
---

# All ML Exercises

```dataview
TABLE WITHOUT ID
  file.link as "Exercise",
  module as "Module",
  choice(status, status, "active") as "Status",
  pm_value as "PM Value",
  date_completed as "Completed"
FROM "Технический продакт-менеджмент/Машинное обучение и Data Science"
WHERE kind = "practice"
SORT file.name ASC
```
