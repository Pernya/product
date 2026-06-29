---
title: "UCP source inventory"
kind: "source-index"
domain: "technical-product-management"
status: "active"
source_url: "https://baza-znaniy-ucp.vercel.app/"
retrieved_at: 2026-06-28
tags:
  - ucp
  - source-index
  - study-pipeline
---

# UCP source inventory

> [!info] Назначение
> Это индекс источников сайта UCP. Полные markdown-экспорты не помещаются в canonical layer: они должны попадать в `_source` или оставаться внешними ссылками, а смысл переносится в course hubs и evergreen notes.

> [!success] Offline mirror
> Полный markdown mirror зафиксирован в [[Технический продакт-менеджмент/_source/ucp-site/2026-06-28/README|UCP site offline mirror 2026-06-28]]. Integrity hashes лежат в `SHA256SUMS`.

> [!success] Leadership mirror
> Раздел `leadership/web` добавлен отдельным mirror: [[Технический продакт-менеджмент/_source/ucp-site/2026-06-29/README|UCP leadership source mirror 2026-06-29]]. Это закрывает gap между новым UCP-разделом и старым mirror 2026-06-28.

## Использованные публичные источники

| Дисциплина | Файл | Объем выгрузки | Что извлечено в vault |
|---|---|---:|---|
| САП | [База знаний САП.md](https://baza-znaniy-ucp.vercel.app/downloads/sap/baza-znaniy-sap.md) | ~155k chars | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/САП/00 Навигация/САП - карта курса и экзаменационный маршрут|САП course map]] |
| САП | [RAG-данные САП.md](https://baza-znaniy-ucp.vercel.app/downloads/sap/rag-dannye-sap.md) | ~239k chars | темы, вопросы, шпаргалки, ловушки |
| МУЦП | [База знаний МУЦП.md](https://baza-znaniy-ucp.vercel.app/downloads/mucp/baza-znaniy-mucp.md) | ~126k chars | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/МУЦП/00 Навигация/МУЦП - карта курса и экзаменационный маршрут|МУЦП course map]] |
| МУЦП | [RAG-данные и формулы МУЦП.md](https://baza-znaniy-ucp.vercel.app/downloads/mucp/rag-dannye-i-formuly-mucp.md) | ~61k chars | формулы, темы, кейсы, A/B details |
| Low Code | [База знаний Low Code.md](https://baza-znaniy-ucp.vercel.app/downloads/lowcode/baza-znaniy-low-code.md) | ~83k chars | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Low Code/00 Навигация/Low Code - карта курса и экзаменационный маршрут|Low Code course map]], новый canonical cluster |
| Low Code | [Low Code для RAG.md](https://baza-znaniy-ucp.vercel.app/downloads/lowcode/baza-znaniy-low-code-rag.md) | ~64k chars | AI agents, RAG, n8n, glossary |
| Разработка ПО | [База знаний Разработка ПО.md](https://baza-znaniy-ucp.vercel.app/downloads/dev/baza-znaniy-razrabotka-po.md) | ~142k chars | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Разработка ПО/00 Навигация/Разработка ПО - карта курса и экзаменационный маршрут|Dev course map]] |
| Разработка ПО | [Вопросы и ответы Разработка ПО.md](https://baza-znaniy-ucp.vercel.app/downloads/dev/voprosy-i-otvety-razrabotka-po.md) | ~34k chars | exam route, Q/A targets |
| ЦБМ | [База знаний ЦБМ.md](https://baza-znaniy-ucp.vercel.app/downloads/cbm/baza-znaniy-cbm.md) | ~129k chars | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/ЦБМ/00 Навигация/ЦБМ - карта курса и экзаменационный маршрут|ЦБМ course map]] |
| ЦБМ | [RAG-данные ЦБМ.md](https://baza-znaniy-ucp.vercel.app/downloads/cbm/rag-dannye-cbm.md) | ~119k chars | формулы, glossary, bank Q/A |
| Лидерство | [База знаний Лидерство.md](https://baza-znaniy-ucp.vercel.app/downloads/leadership/baza-znaniy-liderstvo.md) | ~177k chars | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Лидерство в корпоративной среде/00 Навигация/Лидерство в корпоративной среде - карта курса и экзаменационный маршрут|Лидерство course map]], 10 topic notes |
| Лидерство | [RAG-данные Лидерство.md](https://baza-znaniy-ucp.vercel.app/downloads/leadership/rag-dannye-liderstvo.md) | ~215k chars | terms, models, cheat sheet, exam/case bank |

## Что не делаем автоматически

- Не копируем все markdown-выгрузки в основной graph как evergreen notes.
- Не заменяем существующие доменные notes большими конспектами сайта.
- Не создаем второй root вместо [[Home]].
- Не плодим дубли МУЦП/ЦБМ, если existing course notes уже покрывают тему.

## Следующий intake

- [x] Если нужен полный offline mirror, положить markdown-файлы в `_source/ucp-site/2026-06-28`. ✅ 2026-06-29
- [x] После offline mirror добавить `source_hash`, чтобы отслеживать изменения сайта. ✅ 2026-06-29
- [x] Сгенерировать flashcards только после dedup с existing `95 Flashcards`: source-of-truth decks зафиксированы в [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/00 Навигация/02 UCP flashcards dedup registry|02 UCP flashcards dedup registry]]. ✅ 2026-06-29
- [x] Добавить `leadership/web` как полноценный UCP source: 10 тем, справочник, глоссарий, шпаргалка, экзамен, кейсы. ✅ 2026-06-29
