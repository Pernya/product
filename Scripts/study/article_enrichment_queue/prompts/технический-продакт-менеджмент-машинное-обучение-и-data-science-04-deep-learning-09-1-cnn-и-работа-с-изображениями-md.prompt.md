# Article Enrichment Pack

TARGET_PATH: /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Технический продакт-менеджмент/Машинное обучение и Data Science/04 Deep Learning/09.1 CNN и работа с изображениями.md
TITLE: 09.1 CNN и работа с изображениями

## Objective

Улучшить эту Obsidian-note так, чтобы она стала глубже, яснее и полезнее для студента технического продакт-менеджмента.

## Quality Bar

- Дай более глубокое объяснение, а не поверхностный пересказ.
- Добавь причинно-следственную логику, trade-offs и failure modes.
- Добавь минимум один короткий прикладной кейс или пример.
- Добавь разделы или подпункты про anti-patterns, типовые ошибки команды и вопросы для PM.
- Сохраняй хороший Obsidian-стиль: frontmatter, заголовки, wikilinks, callouts.
- Не придумывай внешние источники и не добавляй ложные цитаты.
- Можно улучшать структуру, но не ломай существующие поля frontmatter без причины.
- Если уместно, усили note для повторения: добавь более точные вопросы, distinctions и operational heuristics.

## Current Note Snapshot

- body word count: `879`
- resolved context notes: `4`
- unresolved refs: `0`

## Current Frontmatter

```yaml
title: 09.1 CNN и работа с изображениями
kind: method
module: Deep Learning
domain: ml
learning_stage: core
pm_value: high
source_pages: 11, 20
source_docs:
- 07 Нейронные сети.pdf
depends_on:
- 09 Нейронные сети и deep learning
tags:
- technical-product-management
- machine-learning
- cnn
- computer-vision
- ml
- review
- review/ml
- review/concepts
study_read: false
study_practiced: false
review_group: Deep Learning
review_interval_days: 0
completion_state_auto: not-started
```

## Current Note

```markdown
---
title: 09.1 CNN и работа с изображениями
kind: method
module: Deep Learning
domain: ml
learning_stage: core
pm_value: high
source_pages: 11, 20
source_docs:
- 07 Нейронные сети.pdf
depends_on:
- 09 Нейронные сети и deep learning
tags:
- technical-product-management
- machine-learning
- cnn
- computer-vision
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

# 09.1 CNN и работа с изображениями

> [!summary]
> CNN - основной инструмент для computer vision задач, где нужно автоматически извлекать визуальные признаки из изображений и видео. Для техпродакта важнее не “знать названия архитектур”, а понимать тип CV-задачи, стоимость разметки, метрики качества и реальные ограничения inference.

## Зачем это техпродакту
- Полезен для OCR, детекции объектов, визуального контроля качества, moderation и image search.
- Нужно понимать, что CV-задачи требуют не только модели, но и датасета, разметки, inference-ограничений и hardware budget.

## Где CNN вообще нужен
Визуальные задачи стоит сначала разделять по типу решения:

| Тип задачи | Что предсказываем | Типичный выход | Что важно в продукте |
| --- | --- | --- | --- |
| Classification | один или несколько классов для изображения | label / probability | moderation, defect yes/no, category assignment |
| Detection | объекты и их координаты | boxes + labels | безопасность, inventory, visual search |
| Segmentation | пиксельная маска области | mask / contour | медицина, quality control, map layers |
| OCR / document vision | текст и структура документа | text / fields / layout | KYC, invoices, forms, knowledge extraction |

Первая полезная проверка для TPM: вы точно решаете нужный тип задачи? Часто команда говорит “надо распознавать изображение”, хотя реально вопрос стоит как `classification`, `detection` или `OCR`, а это уже разные данные, метрики и бюджеты.

## Почему CNN работает
- Свёртки ищут локальные паттерны: контуры, углы, текстуры.
- Feature maps позволяют строить иерархию признаков от простого к сложному.
- Pooling и downsampling уменьшают размерность и делают признаки устойчивее к сдвигам.
- Многослойный head превращает extracted features в конкретное решение: class, box, mask или embedding.

Практический вывод: CNN сильна там, где структура в пространстве действительно важна. Если у вас маленький табличный датасет или задача сводится к нескольким формальным правилам, CNN может быть чрезмерной.

## Данные и разметка
В CV-проектах чаще всего bottleneck не в модели, а в данных.

Что надо проверить:
- хватает ли изображений и вариативности;
- соответствует ли разметка целевой постановке;
- есть ли редкие, но важные классы;
- есть ли train-prod mismatch по освещению, устройствам, углам, качеству картинки;
- как дорого и долго расширять датасет.

### Типы разметки
- classification labels;
- bounding boxes;
- pixel masks;
- text regions и semantic fields.

Чем детальнее аннотация, тем выше цена датасета и дольше feedback loop. Это напрямую влияет на roadmap.

## Метрики по типу CV-задачи

| Задача | Базовые метрики | Что ещё смотреть |
| --- | --- | --- |
| Classification | accuracy, precision, recall, F1 | confusion matrix, segment quality, class imbalance |
| Detection | IoU, mAP, precision/recall | false negatives на критичных объектах, latency |
| Segmentation | IoU, Dice | качество на границах, устойчивость по сценам |
| OCR | CER, WER, field accuracy | document-level success, post-processing effort |

Ключевая мысль: одна “accuracy” почти никогда не описывает бизнес-качество CV-системы. Для product use case обычно важнее:
- сколько критичных объектов пропущено;
- сколько ложных алертов даёт система;
- какова стоимость ручной проверки;
- где проходит threshold decision.

## Inference-ограничения
Даже сильная модель может быть плохим продуктовым решением, если:
- latency слишком высока;
- модель не помещается на edge-device;
- throughput не выдерживает поток изображений;
- стоимость GPU-инференса съедает unit economics;
- нет стабильного serving/runtime path.

Полезно сразу фиксировать:
- online vs batch use case;
- cloud vs edge deployment;
- допустимый response time;
- объём трафика;
- budget на inference и storage.

## Как применять
- Чётко формулируй CV-задачу: classification, detection, segmentation или OCR - это разные пайплайны.
- Оценивай не только качество модели, но и latency/throughput inference на целевом устройстве или сервисе.
- Проверяй, есть ли достаточная вариативность и качество размеченных изображений.

## Transfer learning как default choice
Во многих product-сценариях не нужно учить всё с нуля. Обычно разумнее:
- взять pretrained backbone;
- доразметить прикладной датасет;
- донастроить head или часть слоёв;
- быстро сравнить baseline vs custom improvement.

Для TPM это означает:
- ниже стоимость старта;
- быстрее первая проверка use case;
- легче защитить инвестицию в пилот.

## Типовые поломки CV-проектов
- модель учится на артефактах разметки, а не на реальном сигнале;
- классы несбалансированы, но команда смотрит только на среднюю accuracy;
- датасет чистый, а production-картинки шумные;
- threshold выбран без учёта цены ошибки;
- inference path не проверили на реальной нагрузке;
- data pipeline не умеет собирать hard cases для следующей итерации.

## Decision checklist для техпродакта
- какая именно CV-задача решается;
- что является unit of prediction: image, object, page, frame;
- сколько стоит разметка и кто её делает;
- какая цена false positive и false negative;
- нужен ли realtime;
- можем ли мы начать с transfer learning и маленького pilot.

## Артефакты и результаты
- CV problem framing.
- Image dataset and labeling spec.
- Inference constraints и deployment target.
- Quality metric tree по типу задачи.
- Error review protocol и plan по добору hard examples.

## Предпосылки
- [[09 Нейронные сети и deep learning]]

## Инфографика и опорные слайды
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/neural/p-11.png|900]]
![[Технический продакт-менеджмент/Машинное обучение и Data Science/_assets/slides/neural/p-20.png|900]]

## Источники
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/_source/07 Нейронные сети.pdf|07 Нейронные сети.pdf]]

## Связанные заметки
- [[09.2 RNN, GAN и трансформеры]]
- [[09.3 Инструменты разработки deep learning]]
- [[10 MLOps и жизненный цикл модели]]

```

## Related Context

### 09 Нейронные сети и deep learning
- relation: `depends_on`
- path: `/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Технический продакт-менеджмент/Машинное обучение и Data Science/04 Deep Learning/09 Нейронные сети и deep learning.md`
- summary: Нейронные сети - это отдельный класс моделей, который нужен там, где табличных признаков и классических методов уже недостаточно для сложных паттернов.
- headings:
  - Зачем это техпродакту
  - Смысл заметки
  - Перцептрон и многослойность
  - CNN
  - Transfer learning
  - RNN и последовательности

### 09.2 RNN, GAN и трансформеры
- relation: `same_module`
- path: `/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Технический продакт-менеджмент/Машинное обучение и Data Science/04 Deep Learning/09.2 RNN, GAN и трансформеры.md`
- summary: Последовательностные и генеративные модели работают там, где важен контекст, память по времени или создание нового контента: тексты, временные ряды, генерация данных. Здесь полезно не смешивать всё в один “AI-класс”, а различать три семейства: `RNN/LSTM` для последовательностей, `GAN` для генерации и `transformers` для длинного контекста и foundation-style систем.
- headings:
  - Зачем это техпродакту
  - Быстрая decision matrix
  - RNN и последовательности
  - Что важно помнить
  - Когда это особенно полезно
  - Что проверять в проекте

### 09.3 Инструменты разработки deep learning
- relation: `same_module`
- path: `/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Технический продакт-менеджмент/Машинное обучение и Data Science/04 Deep Learning/09.3 Инструменты разработки deep learning.md`
- summary: Deep learning tooling - это уже не просто Python stack: здесь появляются фреймворки обучения, GPU/CUDA и инженерные решения под тяжёлые вычисления. Для TPM это означает, что качество модели нельзя обсуждать отдельно от среды выполнения, reproducibility, стоимости эксперимента и handoff в production.
- headings:
  - Зачем это техпродакту
  - Из каких слоёв состоит DL-tooling
  - Framework layer
  - GPU и CUDA
  - Что реально добавляет GPU
  - Что приносит сложность

### 09.4 GenAI, LLM, RAG, prompt engineering и fine-tuning
- relation: `same_module`
- path: `/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Технический продакт-менеджмент/Машинное обучение и Data Science/04 Deep Learning/09.4 GenAI, LLM, RAG, prompt engineering и fine-tuning.md`
- summary: GenAI для техпродакта - это не “просто подключить LLM”, а выбрать режим интеграции модели в продукт: chat, extraction, summarization, agentic flow, ranking, generation with grounding. Ключевой вопрос всегда один: где заканчивается модель и начинается product system, который делает выводы управляемыми, проверяемыми и экономически оправданными.
- headings:
  - Где это находится в общей картине
  - Основные способы интеграции
  - Prompt-only
  - RAG
  - Fine-tuning
  - Prompt engineering

## Unresolved References

_None._

## Output Contract

Верни полный улучшенный markdown note в следующем формате:

```text
TARGET_PATH: /Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/Технический продакт-менеджмент/Машинное обучение и Data Science/04 Deep Learning/09.1 CNN и работа с изображениями.md
```markdown
<FULL NOTE MARKDOWN WITH FRONTMATTER>
```
```

## Extra Guidance

- Пиши приятным и понятным тоном для студента, но без воды.
- Если note уже содержит PlantUML, не удаляй его без причины; при необходимости можешь улучшить surrounding explanation.
- Если видишь пробел в prerequisite logic, аккуратно добавь bridge между текущей note и зависимыми темами.
