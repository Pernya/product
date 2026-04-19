---
title: "All Review Notes"
kind: "index"
domain: "cross-domain"
status: "evergreen"
tags:
  - technical-product-management
  - review
  - dataview
---

# All Review Notes

```dataview
TABLE WITHOUT ID
  file.link as "Review Note",
  module as "Module",
  domain as "Domain",
  pm_value as "PM Value"
FROM "Технический продакт-менеджмент"
WHERE kind = "review"
SORT file.name ASC
```
