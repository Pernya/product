---
title: 09.3 Инструменты разработки deep learning
kind: tooling
module: Deep Learning
domain: tooling
learning_stage: core
pm_value: high
source_pages: 10, 14, 22, 30, 36
source_docs:
- 07 Нейронные сети.pdf
- 02 Языки программирования и среды выполнения.pdf
- 03 Библиотеки Python для ИИ и Big Data.pdf
depends_on:
- 09 Нейронные сети и deep learning
- 03 Языки, среды выполнения и ML-стек
- 04 Python-библиотеки для анализа данных и ML
tags:
- technical-product-management
- machine-learning
- tensorflow
- cuda
- gpu
- tooling
- review
- review/tooling
- review/concepts
study_read: false
study_practiced: false
review_group: Deep Learning
review_interval_days: 0
completion_state_auto: not-started
---

# 09.3 Инструменты разработки deep learning

> [!summary]
> Deep learning tooling - это уже не просто Python stack: здесь появляются фреймворки обучения, GPU/CUDA и инженерные решения под тяжёлые вычисления. Для TPM это означает, что качество модели нельзя обсуждать отдельно от среды выполнения, reproducibility, стоимости эксперимента и handoff в production.

## Зачем это техпродакту
- Позволяет оценивать, что именно делает DL use case дорогим: не только модель, но и инфраструктура обучения/инференса.
- Нужен для оценки build-vs-buy и ожиданий по срокам экспериментов.

## Из каких слоёв состоит DL-tooling

| Слой | Что сюда входит | Что должен понимать техпрод |
| --- | --- | --- |
| Framework | TensorFlow, training loop, tensor ops | как быстро команда может итерировать и переносить эксперименты |
| Accelerator | GPU, CUDA, drivers | где bottleneck по вычислениям и почему локально “не едет” |
| Environment | Python env, libs, versions, containers | насколько воспроизводимы результаты |
| Data and artifacts | datasets, checkpoints, embeddings, configs | можно ли повторить run и сравнить версии |
| Serving | inference runtime, API, batch pipelines | как модель реально попадёт в продукт |

## Framework layer
В исходных материалах акцент идёт на `TensorFlow`, и для курса этого достаточно как языка разговора о DL-stack.

Практически важно другое:
- framework определяет скорость prototyping;
- ecosystem влияет на готовые модели и reusable components;
- качество tooling влияет на reproducibility и team velocity.

Для TPM полезно не выбирать framework “по вкусу”, а задавать вопросы:
- есть ли готовые pretrained assets;
- умеет ли команда поддерживать этот стек;
- насколько просто перевести research в serving;
- не создаём ли platform debt на ровном месте.

## GPU и CUDA
DL почти сразу упирается в hardware path.

### Что реально добавляет GPU
- ускоряет матричные операции и обучение;
- делает feasible training больших сетей;
- сокращает время экспериментального цикла.

### Что приносит сложность
- совместимость драйверов и runtime;
- зависимость от конкретной версии CUDA;
- дефицит GPU-capacity;
- высокая цена training и inference.

Для TPM это означает: вопрос “успеем ли мы” часто скрывает вопрос “есть ли у нас вычислительный путь и budget”.

## Reproducibility как обязательный слой
Сильный DL-stack должен позволять ответить:
- на каких данных обучили модель;
- какие параметры использовали;
- какой код и commit были у run;
- какой checkpoint пошёл дальше;
- можно ли воспроизвести результат через неделю.

Минимальный reproducibility checklist:
- versioned dataset reference;
- config file или явные hyperparameters;
- environment snapshot;
- сохранённые artifacts;
- owner и цель run.

## Training environment
Даже хороший research run легко ломается при переходе между средами:
- local notebook;
- remote GPU;
- shared cluster;
- CI training job;
- production inference image.

Поэтому early decision про среду важен не меньше выбора модели.

### Что стоит уточнить заранее
- где будет проходить обучение;
- как команда делит GPU между проектами;
- как хранятся checkpoints;
- как long-running jobs перезапускаются;
- как логируются ошибки и метрики.

## Pretrained vs custom training
Для product-planning это одна из главных развилок.

### Pretrained / transfer-first
Подходит, когда:
- задача типовая;
- данных мало;
- нужен быстрый pilot;
- можно адаптировать готовую architecture.

### Custom training
Нужен, когда:
- домен сильно отличается;
- критичен edge-case performance;
- есть свои данные и budget;
- готовые модели не закрывают задачу.

Rule of thumb для TPM: по умолчанию начинать с transfer / pretrained path и только потом доказывать, зачем нужен full custom stack.

## Как применять
- Оценивай, нужен ли команде full DL stack или достаточно pre-trained models/API.
- Если есть GPU dependence, считай бюджет на обучение и support среды отдельно.
- Уточняй, как команда будет воспроизводить эксперименты и переносить модель между средами.

## Handoff в production
Tooling не заканчивается на обучении.

Нужно понять:
- как модель будет сериализована;
- где будет inference;
- кто владеет API/serving;
- как обновляется версия;
- как выглядит rollback;
- есть ли контракт между research и platform/MLops.

Если этого нет, команда может иметь красивый notebook, но не иметь deployable system.

## Типовые поломки
- модель обучается только в одном локальном окружении;
- никто не может повторить лучший run;
- upgrade библиотеки ломает compatibility;
- training budget съедается exploratory chaos;
- latency инференса узнают слишком поздно;
- serving path не согласован с платформенной командой.

## Артефакты и результаты
- DL tooling decision record.
- Compute budget и hardware dependency list.
- Framework/runtime compatibility matrix.
- Reproducibility checklist.
- Research-to-production handoff note.

## Предпосылки
- [[09 Нейронные сети и deep learning]]
- [[03 Языки, среды выполнения и ML-стек]]
- [[04 Python-библиотеки для анализа данных и ML]]

## Инфографика и опорные слайды
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/neural/p-30.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/neural/p-36.png|900]]

![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/lang_runtime/p-10.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/lang_runtime/p-14.png|900]]

![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/python_libs/p-14.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/python_libs/p-22.png|900]]

## Источники
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/_source/07 Нейронные сети.pdf|07 Нейронные сети.pdf]]
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/_source/02 Языки программирования и среды выполнения.pdf|02 Языки программирования и среды выполнения.pdf]]
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/_source/03 Библиотеки Python для ИИ и Big Data.pdf|03 Библиотеки Python для ИИ и Big Data.pdf]]

## Связанные заметки
- [[10 MLOps и жизненный цикл модели]]
- [[10.1 MLflow, CI-CD и monitoring]]
