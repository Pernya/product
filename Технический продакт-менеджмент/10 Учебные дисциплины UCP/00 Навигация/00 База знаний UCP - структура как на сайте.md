---
title: "База знаний UCP - структура как на сайте"
kind: "moc"
domain: "technical-product-management"
status: "active"
source_url: "https://baza-znaniy-ucp.vercel.app/"
capture_source: "baza-znaniy-ucp.vercel.app"
created: 2026-06-28
tags:
  - ucp
  - hse
  - study/atlas
  - vault/governance
---

# База знаний UCP - структура как на сайте

> [!danger] Правило пересборки
> Эта папка повторяет структуру сайта UCP: `САП`, `МУЦП`, `Low Code`, `Разработка ПО`, `ЦБМ`, `Лидерство`. Но она не заменяет canonical domains. Course hubs ведут в устойчивые заметки доменов и фиксируют экзаменационные маршруты.

> [!important] Рабочий вход
> Для учебы открывать не эту справочную карту, а [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/00 Навигация/00 UCP cockpit - дисциплины, экзамены, повторение|00 UCP cockpit - дисциплины, экзамены, повторение]].

## Почему структура именно такая

Рекомендации из присланных документов сводятся к трем жестким принципам:

- один стартовый вход через [[Home]];
- дисциплины и источники не смешиваются с evergreen notes;
- навигация строится через MOC/Atlas, progressive summarization и active recall, а не через хаотичную папочную глубину.

Сайт UCP дает удобный внешний порядок дисциплин. Поэтому внутри vault теперь есть один слой, который повторяет сайт, а все знания маршрутизируются в домены.

## Дисциплины сайта

| Сайт | Course hub в vault | Canonical domain | Статус |
|---|---|---|---|
| [САП](https://baza-znaniy-ucp.vercel.app/sap/web) | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/САП/00 Навигация/САП - карта курса и экзаменационный маршрут|САП - карта курса]] | [[Технический продакт-менеджмент/Архитектура предприятия/00 Навигация/03 ВШЭ - Совершенствование архитектуры предприятия: карта курса и связи|03 ВШЭ - САП]] -> [[Технический продакт-менеджмент/Архитектура предприятия/00 Навигация/00 Карта темы|Архитектура предприятия]] | covered |
| [МУЦП](https://baza-znaniy-ucp.vercel.app/mucp/web) | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/МУЦП/00 Навигация/МУЦП - карта курса и экзаменационный маршрут|МУЦП - карта курса]] | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/00 Навигация/02 Канонический маршрут - продуктовая аналитика, бизнес-анализ и МУЦП|Product analytics + МУЦП]] | covered |
| [Low Code](https://baza-znaniy-ucp.vercel.app/lowcode/web) | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Low Code/00 Навигация/Low Code - карта курса и экзаменационный маршрут|Low Code - карта курса]] | [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/08 Low-code, automation и AI-инструменты/60 Low-code, no-code и citizen development|Low-code cluster]] | new gap closed |
| [Разработка ПО](https://baza-znaniy-ucp.vercel.app/dev/web) | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Разработка ПО/00 Навигация/Разработка ПО - карта курса и экзаменационный маршрут|Разработка ПО - карта курса]] | [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/00 Навигация/00 Карта темы|Инженерная база]] | covered |
| [ЦБМ](https://baza-znaniy-ucp.vercel.app/cbm/web) | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/ЦБМ/00 Навигация/ЦБМ - карта курса и экзаменационный маршрут|ЦБМ - карта курса]] | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/00 Навигация/83 ВШЭ - Цифровые бизнес-модели: карта курса и соответствие notes|Цифровые бизнес-модели]] | covered |
| [Лидерство](https://baza-znaniy-ucp.vercel.app/leadership/web) | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Лидерство в корпоративной среде/00 Навигация/Лидерство в корпоративной среде - карта курса и экзаменационный маршрут|Лидерство в корпоративной среде - карта курса]] | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Лидерство в корпоративной среде/00 Навигация/82 ВШЭ - Лидерство в корпоративной среде|82 ВШЭ - Лидерство в корпоративной среде]] | covered |

## Экспорты сайта

Подробный source inventory: [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/00 Навигация/01 UCP source inventory|01 UCP source inventory]].

Registry карточек без дублей: [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/00 Навигация/02 UCP flashcards dedup registry|02 UCP flashcards dedup registry]].

Новый видимый вход по лидерству: [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Лидерство в корпоративной среде/00 Навигация/00 Leadership cockpit - экзамен, практика, повторение|00 Leadership cockpit]].

Главный cockpit по всем дисциплинам: [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/00 Навигация/00 UCP cockpit - дисциплины, экзамены, повторение|00 UCP cockpit - дисциплины, экзамены, повторение]].

Предметные cockpit-экраны: [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/САП/00 Навигация/00 САП cockpit - экзамен, практика, повторение|00 САП cockpit]], [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/МУЦП/00 Навигация/00 МУЦП cockpit - экзамен, практика, повторение|00 МУЦП cockpit]], [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/ЦБМ/00 Навигация/00 ЦБМ cockpit - экзамен, практика, повторение|00 ЦБМ cockpit]], [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Лидерство в корпоративной среде/00 Навигация/00 Leadership cockpit - экзамен, практика, повторение|00 Leadership cockpit]].

| Дисциплина | База знаний | RAG / вопросы |
|---|---|---|
| САП | [База знаний САП.md](https://baza-znaniy-ucp.vercel.app/downloads/sap/baza-znaniy-sap.md) | [RAG-данные САП.md](https://baza-znaniy-ucp.vercel.app/downloads/sap/rag-dannye-sap.md) |
| МУЦП | [База знаний МУЦП.md](https://baza-znaniy-ucp.vercel.app/downloads/mucp/baza-znaniy-mucp.md) | [RAG-данные и формулы МУЦП.md](https://baza-znaniy-ucp.vercel.app/downloads/mucp/rag-dannye-i-formuly-mucp.md) |
| Low Code | [База знаний Low Code.md](https://baza-znaniy-ucp.vercel.app/downloads/lowcode/baza-znaniy-low-code.md) | [Low Code для RAG.md](https://baza-znaniy-ucp.vercel.app/downloads/lowcode/baza-znaniy-low-code-rag.md) |
| Разработка ПО | [База знаний Разработка ПО.md](https://baza-znaniy-ucp.vercel.app/downloads/dev/baza-znaniy-razrabotka-po.md) | [Вопросы и ответы Разработка ПО.md](https://baza-znaniy-ucp.vercel.app/downloads/dev/voprosy-i-otvety-razrabotka-po.md) |
| ЦБМ | [База знаний ЦБМ.md](https://baza-znaniy-ucp.vercel.app/downloads/cbm/baza-znaniy-cbm.md) | [RAG-данные ЦБМ.md](https://baza-znaniy-ucp.vercel.app/downloads/cbm/rag-dannye-cbm.md) |
| Лидерство | [База знаний Лидерство.md](https://baza-znaniy-ucp.vercel.app/downloads/leadership/baza-znaniy-liderstvo.md) | [RAG-данные Лидерство.md](https://baza-znaniy-ucp.vercel.app/downloads/leadership/rag-dannye-liderstvo.md) |

## Рабочий маршрут

1. Для экзамена открывать course hub конкретной дисциплины.
2. Для глубокого понимания переходить в canonical domain notes.
3. Для повторения использовать `03 Повторение`, flashcards и вопросники.
4. Для новых материалов сначала создавать capture/source card, потом переносить смысл в canonical note.

## Карта потока

```mermaid
flowchart LR
    Site["UCP site structure"] --> Course["10 Учебные дисциплины UCP"]
    Course --> SAP["САП"]
    Course --> MUCP["МУЦП"]
    Course --> LowCode["Low Code"]
    Course --> Dev["Разработка ПО"]
    Course --> CBM["ЦБМ"]
    Course --> Lead["Лидерство"]
    SAP --> EA["Архитектура предприятия"]
    MUCP --> Product["Продуктовая аналитика и бизнес-анализ"]
    CBM --> Product
    Lead --> Product
    Dev --> Engineering["Инженерная база"]
    LowCode --> Engineering
    Engineering --> Review["Flashcards / Review / Practice"]
    Product --> Review
    EA --> Review
```

## Контроль полноты

- [x] Создать UCP-атлас как на сайте.
- [x] Добавить course hubs по 6 дисциплинам.
- [x] Закрыть явный gap по Low Code через новый canonical cluster.
- [x] Перенести старые HSE course links для совпадающих UCP-дисциплин в этот атлас как `up/related`. ✅ 2026-06-29
- [x] Сгенерировать отдельные flashcards и targeted exam-bank по Low Code после стабилизации notes.
- [x] Для САП создать отдельный HSE overlay-note внутри EA-домена.
- [x] Добавить реальный UCP-раздел `Лидерство в корпоративной среде` с 10 темами, справочником, глоссарием, шпаргалкой и банком кейсов. ✅ 2026-06-29
