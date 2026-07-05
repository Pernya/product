---
title: "UCP exam coverage audit"
kind: "service"
domain: "technical-product-management"
status: "active"
source_url: "https://baza-znaniy-ucp.vercel.app/"
created: 2026-06-28
tags:
  - ucp
  - exam
  - coverage
  - flashcards
---

# UCP exam coverage audit

> [!summary]
> Аудит экзаменационного покрытия по структуре сайта UCP. Цель - не плодить карточки вслепую, а понимать, где уже есть review-layer, где нужен dedup, а где есть реальный gap.

## Coverage matrix

| Дисциплина | Source bank | Current coverage | Gap | Следующее действие |
|---|---|---|---|---|
| САП | `База знаний САП`, `RAG-данные САП`, тренировочные тесты, банк теории, ловушки | EA mini-book, ArchiMate playbook, `99 Вопросы`, EA flashcards, targeted UCP test bank на 112 карточек | Основной UCP-gap закрыт без raw dump; риск дублей снижен через отдельный targeted layer | расширять только по missed questions |
| МУЦП | `База знаний МУЦП`, RAG/formulas, темы 1-17 | `81.*`, `96 шпаргалка`, `97 банк вопросов` на 242 карточки, terms, все `81.*` размечены как course-layer | Риск дублей между `81.*` карточками и core product analytics снижен router/dedup-слоем | не создавать второй банк; добавлять только missed questions |
| Low Code | теория, test bank 152 questions, RAG, n8n, AI/RAG | создан cluster `60-62`, создана первая колода `95 Термины - Low Code...`, создана targeted exam-bank колода | Полная колода по всем 152 вопросам пока не нужна, чтобы не плодить дубли | расширять только по missed questions |
| Разработка ПО | `База знаний Разработка ПО`, `Вопросы и ответы Разработка ПО` | Engineering notes, `95 Термины`, `95 Экзамен - ответы из скриншотов`, targeted UCP test bank на 65 карточек | Полный импорт не нужен; покрыты основные тестовые ловушки 1-8 | расширять только по missed questions |
| ЦБМ | `База знаний ЦБМ`, RAG, formulas, glossary, bank Q/A | `84-92`, `95 Термины - ЦБМ`, practice notes, targeted UCP exam bank на 84 карточки | Полный банк 250+ Q/A не импортирован целиком, чтобы не плодить дубли | расширять только по missed questions |

## Что уже закрыто

- Course atlas: [[Технический продакт-менеджмент/90 Сервисные материалы/99 Архив/2026-07-05 UCP legacy navigation/00 База знаний UCP - структура как на сайте|База знаний UCP]]
- Source inventory: [[Технический продакт-менеджмент/90 Сервисные материалы/99 Архив/2026-07-05 UCP legacy navigation/01 UCP source inventory|UCP source inventory]]
- SАП overlay: [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/00 Навигация/03 ВШЭ - Совершенствование архитектуры предприятия: карта курса и связи|03 ВШЭ - САП]]
- САП exam bank: [[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/90 Сервисные материалы/95 Flashcards/95 Экзамен - САП UCP test bank|95 Экзамен - САП UCP test bank]]
- Product analytics router: [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/00 Навигация/03 Router - слои, дубли и правила пересборки|03 Router - слои, дубли и правила пересборки]]
- МУЦП exam bank: [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Модели управления цифровым продуктом/03 Повторение/97 МУЦП - банк экзаменационных вопросов]]
- Dev exam bank: [[Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/90 Сервисные материалы/95 Flashcards/95 Экзамен - Разработка ПО UCP test bank]]
- ЦБМ exam bank: [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Цифровые бизнес-модели/03 Повторение/96 ЦБМ - экзаменационный банк UCP]]
- Low Code canonical cluster:
  - [[Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/08 Low-code, automation и AI-инструменты/60 Low-code, no-code и citizen development]]
  - [[Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/08 Low-code, automation и AI-инструменты/61 n8n и workflow automation как операционный слой]]
  - [[Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/08 Low-code, automation и AI-инструменты/62 AI-агенты, RAG и low-code production readiness]]
- Low Code first flashcards: [[Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/90 Сервисные материалы/95 Flashcards/95 Термины - Low Code, n8n и AI-агенты]]
- Low Code exam bank: [[Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/90 Сервисные материалы/95 Flashcards/95 Экзамен - Low Code test bank]]

## Targeted next cards

Не создавать еще одну большую колоду сразу. Следующий порядок:

- [x] `САП`: targeted UCP test bank по ловушкам ArchiMate/TOGAF, governance, data/infra и неверным вариантам.
- [x] `Dev`: targeted UCP test bank по тестам 1-8, без полного дублирования source Q/A.
- [x] `Low Code`: отдельная exam bank колода по test bank, без повторения терминов из первой колоды.
- [x] `ЦБМ`: targeted UCP exam bank по формулам, провалам, marketplace/subscription/AI edge cases.
- [x] `МУЦП`: банк на 242 карточки покрывает UCP-export; дальше только missed questions после практики.

## Правило генерации карточек

Карточка создается только если выполняется одно из условий:

- вопрос есть в UCP bank и не покрыт existing flashcards;
- вопрос проверяет типовую ловушку экзамена;
- вопрос связан с формулой, decision rule или классификацией;
- вопрос не является пересказом уже существующей evergreen note.
