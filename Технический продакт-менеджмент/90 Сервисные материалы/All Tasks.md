---
title: "All Tasks"
kind: "index"
domain: "cross-domain"
status: "evergreen"
tags:
  - technical-product-management
  - tasks
  - dataview
---

# All Tasks

```dataview
TABLE WITHOUT ID
  file.link as "Note",
  choice(status, status, "active") as "Status",
  module as "Module",
  domain as "Domain",
  pm_value as "PM Value"
FROM "Технический продакт-менеджмент"
WHERE file.ext = "md" AND (status = null OR status != "done")
SORT pm_value DESC, file.name ASC
```
