---
title: 09.2 RNN, GAN и трансформеры
kind: method
module: Deep Learning
domain: ml
learning_stage: core
pm_value: high
source_pages: 21, 25, 28
source_docs:
- 07 Нейронные сети.pdf
depends_on:
- 09 Нейронные сети и deep learning
tags:
- technical-product-management
- machine-learning
- rnn
- gan
- transformers
- nlp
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

# 09.2 RNN, GAN и трансформеры

> [!summary]
> Последовательностные и генеративные модели работают там, где важен контекст, память по времени или создание нового контента: тексты, временные ряды, генерация данных. Здесь полезно не смешивать всё в один “AI-класс”, а различать три семейства: `RNN/LSTM` для последовательностей, `GAN` для генерации и `transformers` для длинного контекста и foundation-style систем.

## Зачем это техпродакту
- Это ядро многих NLP, forecasting и generative AI сценариев в продукте.
- Важно понимать разницу между RNN/LSTM, GAN и transformers, потому что это разные product/infra trade-offs.

## Быстрая decision matrix

| Семейство | Что хорошо умеет | Где особенно полезно | Главные ограничения |
| --- | --- | --- | --- |
| RNN / LSTM / GRU | читать порядок событий и коротко-средний контекст | forecasting, sequence classification, event streams | плохо держит длинные зависимости, сложнее масштабируется |
| GAN | синтезировать похожие данные и изображения | image generation, augmentation, style transfer | нестабильное обучение, сложная оценка качества |
| Transformers | работать с длинным контекстом и attention | NLP, multimodal, code, retrieval-aware systems | дорогое обучение и inference, требования к данным и infra |

## RNN и последовательности
RNN-ветка нужна там, где порядок принципиален:
- временные ряды;
- последовательности действий;
- токены текста;
- сенсорные сигналы.

### Что важно помнить
- состояние сети переносит информацию по шагам;
- LSTM/GRU появились как способ лучше держать зависимость во времени;
- sequence-модели часто упираются в длину контекста, качество окон и lag-структуру.

### Когда это особенно полезно
- churn / risk forecasting по history событий;
- прогноз спроса, нагрузки, продаж;
- классификация последовательности действий пользователя;
- простые NLP и time-series кейсы.

### Что проверять в проекте
- какая длина контекста действительно нужна;
- есть ли seasonality и regime changes;
- как формируются windows;
- есть ли baseline на rule-based или classical forecasting.

## GAN
GAN - это не “любая генерация”, а конкретная состязательная схема:
- генератор создаёт кандидата;
- дискриминатор пытается отличить real от fake;
- обе части улучшаются через соревнование.

### Где это бывает полезно
- image synthesis;
- style transfer;
- data augmentation;
- domain adaptation;
- анонимизация или synthetic datasets в узких сценариях.

### Главные практические риски
- unstable training;
- mode collapse;
- трудная интерпретация failure;
- тяжёлая online-оценка пользы для продукта.

### Как оценивать
Сама “красота картинки” недостаточна. Нужно смотреть:
- task utility;
- human review;
- diversity outputs;
- отсутствие критичных артефактов;
- downstream impact на реальную задачу.

## Transformers
Transformers используют attention вместо последовательной передачи памяти. Это меняет economics задачи:
- легче работать с длинным контекстом;
- проще масштабировать на большие корпуса;
- открывается путь к foundation models и мультимодальности.

### Где они доминируют
- NLP;
- search/ranking re-rankers;
- code tasks;
- GenAI;
- multimodal assistants.

### Что должен спрашивать TPM
- какой context window реально нужен;
- что важнее: качество, latency или цена;
- нужен ли prompt-only, fine-tuning или retrieval layer;
- можно ли обойтись smaller model или distilled variant;
- как решается privacy / grounding / hallucination risk.

## Не путать predictive и generative use case
Это разные классы продукта.

### Predictive
- forecast;
- classification;
- risk scoring;
- next-best-action.

Здесь важны:
- accuracy / recall / calibration;
- цена ошибки;
- segment quality;
- causal impact на workflow.

### Generative
- text generation;
- image generation;
- paraphrase;
- summarization.

Здесь уже важны:
- factuality;
- format adherence;
- safety;
- cost per request;
- human review and policy layer.

## Как применять
- Если задача про последовательность, проверяй длину контекста, формат данных и требуемую реакцию по времени.
- Не смешивай generative use case с predictive use case: метрики и риски там разные.
- Для LLM/transformer сценариев отдельно оценивай стоимость inference, приватность данных и explainability.

## Когда выбирать что

### Скорее RNN/LSTM
- есть временной ряд или event sequence;
- контекст ограничен;
- нужен компактный predictive pipeline;
- генеративность не нужна.

### Скорее GAN
- есть image-heavy generation task;
- качество оценивается визуально и через downstream utility;
- команда понимает цену нестабильного обучения.

### Скорее Transformer
- контекст длинный;
- задача текстовая или multimodal;
- нужен foundation-style режим работы;
- есть budget на inference и operational layer.

## Типовые ошибки
- называть любую AI-задачу “трансформером”;
- выбирать generative architecture там, где нужен forecast;
- не иметь baseline на classical ML/time-series;
- не считать inference cost и latency;
- не разделять offline качество и product usefulness.

## Артефакты и результаты
- Sequence/generative use-case map.
- Контекстные ограничения и выбранная архитектура.
- Метрики качества для генерации или sequence prediction.
- Decision matrix по семействам моделей.
- Risk note: cost, latency, privacy, safety, fallback.

## Предпосылки
- [[09 Нейронные сети и deep learning]]

## Инфографика и опорные слайды
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/neural/p-21.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/neural/p-25.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/neural/p-28.png|900]]

## Источники
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/_source/07 Нейронные сети.pdf|07 Нейронные сети.pdf]]

## Связанные заметки
- [[09.1 CNN и работа с изображениями]]
- [[09.4 GenAI, LLM, RAG, prompt engineering и fine-tuning]]
- [[09.3 Инструменты разработки deep learning]]
- [[10 MLOps и жизненный цикл модели]]
