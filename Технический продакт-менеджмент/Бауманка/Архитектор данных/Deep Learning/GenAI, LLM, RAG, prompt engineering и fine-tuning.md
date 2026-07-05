---
title: 09.4 GenAI, LLM, RAG, prompt engineering и fine-tuning
kind: method
module: Deep Learning
domain: ml
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- 07 Нейронные сети.pdf
- 'roadmap: PM for AI/GenAI'
source_origin: Central University
source_unit: target-architecture
depends_on:
- 09.2 RNN, GAN и трансформеры
- 10 MLOps и жизненный цикл модели
related:
- 10.2 Drift, bias, cold start и мониторинг продуктовых моделей
- Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Эксперименты и причинность/31.2 Product ML, uplift и policy layer
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- machine-learning
- genai
- llm
- rag
- prompt-engineering
- finetuning
- ml
- review
- review/ml
- review/concepts
study_read: false
study_practiced: false
review_group: Deep Learning
review_interval_days: 0
completion_state_auto: not-started
---

# 09.4 GenAI, LLM, RAG, prompt engineering и fine-tuning

> [!summary]
> GenAI для техпродакта - это не “просто подключить LLM”, а выбрать режим интеграции модели в продукт: chat, extraction, summarization, agentic flow, ranking, generation with grounding. Ключевой вопрос всегда один: где заканчивается модель и начинается product system, который делает выводы управляемыми, проверяемыми и экономически оправданными.

## Где это находится в общей картине
Transformers из [[09.2 RNN, GAN и трансформеры]] дали архитектурную основу. Но продукту нужен следующий уровень:
- как встроить LLM в продукт;
- как давать модели контекст;
- как ограничивать hallucination risk;
- как измерять качество и стоимость;
- когда нужен prompt-only подход, а когда RAG или fine-tuning.

## Основные способы интеграции
### Prompt-only
Самый быстрый старт:
- есть инструкция;
- есть входной текст;
- модель генерирует ответ.

Подходит, когда:
- low-risk scenario;
- нужен быстрый prototyping;
- нет сложного приватного knowledge layer;
- качество можно контролировать post-processing или human review.

### RAG
Retrieval-Augmented Generation добавляет внешнее знание:
1. запрос пользователя;
2. retrieval релевантных документов;
3. сбор контекста;
4. генерация ответа на основе найденных источников.

Подходит, когда:
- нужно grounding на внутренних данных;
- важна актуальность;
- знания часто обновляются;
- нельзя или невыгодно fine-tune модель под весь knowledge corpus.

### Fine-tuning
Полезен, когда:
- нужен устойчивый стиль или формат ответа;
- задача повторяема и специализирована;
- prompt-only уже не вытягивает;
- нужен лучший контроль над поведением на узком классе задач.

Но fine-tuning не заменяет свежие знания. Для knowledge-heavy corporate assistant RAG часто всё равно нужен.

## Prompt engineering
Prompt engineering нужен не как набор “магических слов”, а как дисциплина:
- чёткая роль модели;
- явный формат ответа;
- правила отказа;
- критерии качества;
- ограничения на источники;
- примеры good / bad outputs.

Сильный prompt:
- уменьшает ambiguity;
- задаёт структуру;
- фиксирует allowed behavior;
- снижает стоимость последующего парсинга и QA.

## RAG: на что смотреть техпродакту
### Data layer
Нужно понять:
- какие документы идут в индекс;
- как часто индекс обновляется;
- как режутся chunks;
- как хранятся метаданные;
- какие фильтры на уровне tenant / security.

### Retrieval quality
Если retrieval плохой, генерация будет умной, но бесполезной.

Нужно смотреть:
- recall retrieval;
- релевантность;
- качество chunking;
- access control на знания.

### Answer quality
Нужно проверить:
- groundedness;
- factuality;
- citation behavior;
- refusal behavior;
- latency;
- cost per request.

## Fine-tuning: когда оправдан
Fine-tuning полезен, если продукт хочет:
- стандартизированный стиль;
- специфическую схему ответа;
- domain-specific transformations;
- better adherence на повторяющихся инструкциях.

Не нужно бросаться в fine-tuning, если проблема на самом деле в:
- плохом retrieval;
- слабом prompt contract;
- грязных входных данных;
- неясной policy layer.

## Product architecture для LLM
Почти всегда нужна не только модель, но и surrounding system:
- retrieval;
- policy and safety checks;
- memory/session handling;
- tool calling;
- fallback strategy;
- logging and evaluation;
- human escalation.

Это и есть причина, почему GenAI продуктовая архитектура ближе к системе, чем к одной модели.

## Основные риски
- hallucinations;
- prompt injection;
- leakage приватных данных;
- высокая стоимость inference;
- latency;
- evaluation drift;
- unfair or unsafe outputs;
- отсутствие reproducibility.

## Что должен фиксировать техпрод
- use case и ценность;
- допустимый уровень ошибки;
- где нужен grounding;
- какие данные можно передавать модели;
- кто owner prompts, retrieval corpus и evaluation;
- какой fallback при неуверенности модели;
- как измеряется online quality.

## Когда выбрать что
### Prompt-only
Для:
- внутренних черновиков;
- summarization low-risk контента;
- prototyping.

### RAG
Для:
- knowledge assistants;
- enterprise search;
- support co-pilot;
- policy / docs / internal wiki assistants.

### Fine-tuning
Для:
- узких repetitive tasks;
- строгих output formats;
- domain-specific response behavior.

### RAG + fine-tuning
Когда одновременно нужны:
- свежие знания;
- специфическое поведение модели.

## Связанные заметки
- [[09.2 RNN, GAN и трансформеры]]
- [[10 MLOps и жизненный цикл модели]]
- [[10.2 Drift, bias, cold start и мониторинг продуктовых моделей]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Эксперименты и причинность/31.2 Product ML, uplift и policy layer]]
