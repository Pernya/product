---
title: "UCP site offline mirror 2026-06-28"
kind: "source-mirror"
domain: "technical-product-management"
status: "archived"
source_url: "https://baza-znaniy-ucp.vercel.app/"
retrieved_at: 2026-06-28
mirrored_at: 2026-06-29
tags:
  - ucp
  - source
  - source-mirror
---

# UCP site offline mirror 2026-06-28

> [!warning]
> Это `_source`-слой, а не учебный маршрут. Не читать отсюда как из основного vault. Canonical маршруты живут в [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/00 Навигация/00 База знаний UCP - структура как на сайте|00 База знаний UCP - структура как на сайте]] и доменных notes.

## Состав mirror

| Файл | Дисциплина | Тип |
|---|---|---|
| `downloads__sap__baza-znaniy-sap.md` | САП | база знаний |
| `downloads__sap__rag-dannye-sap.md` | САП | RAG/export |
| `downloads__mucp__baza-znaniy-mucp.md` | МУЦП | база знаний |
| `downloads__mucp__rag-dannye-i-formuly-mucp.md` | МУЦП | RAG/formulas |
| `downloads__lowcode__baza-znaniy-low-code.md` | Low Code | база знаний |
| `downloads__lowcode__baza-znaniy-low-code-rag.md` | Low Code | RAG/export |
| `downloads__dev__baza-znaniy-razrabotka-po.md` | Разработка ПО | база знаний |
| `downloads__dev__voprosy-i-otvety-razrabotka-po.md` | Разработка ПО | Q/A |
| `downloads__cbm__baza-znaniy-cbm.md` | ЦБМ | база знаний |
| `downloads__cbm__rag-dannye-cbm.md` | ЦБМ | RAG/export |

## Integrity

SHA-256 hashes зафиксированы в `SHA256SUMS`.

Проверка из корня vault:

```bash
cd "Технический продакт-менеджмент/_source/ucp-site/2026-06-28"
shasum -a 256 -c SHA256SUMS
```

## Правило использования

- Если нужен смысл курса, читать course hubs и canonical notes.
- Если нужно сверить формулировку источника, открывать конкретный файл mirror.
- Если сайт UCP изменится, делать новый dated mirror, а не перезаписывать этот.
