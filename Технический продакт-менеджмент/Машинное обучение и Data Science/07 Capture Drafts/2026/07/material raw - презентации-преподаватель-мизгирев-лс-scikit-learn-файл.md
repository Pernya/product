---
title: "Материал - Архитектор данных (Data Architect Pro) - Презентации (преподаватель Мизгирев Л.С.) - Scikit-learn Файл - raw capture"
kind: "capture"
domain: "cross-domain"
status: "raw"
processed: false
capture_source: "lecture-sync"
capture_type: "material"
capture_stage: "raw"
platform: "bmstu-lms"
course: "Архитектор данных (Data Architect Pro)"
lecture_date: ""
domain_candidate: "Машинное обучение и Data Science"
source_item_id: "bmstu-data-arch-webinars-d0ff80338fa1d9"
source_url: "https://sdo.bmstu.ru/mod/resource/view.php?id=14067"
artifact_path: "Технический продакт-менеджмент/Машинное обучение и Data Science/_source/lectures/bmstu-data-arch/2026/07/презентации-преподаватель-мизгирев-лс-scikit-learn-файл/scikit-learn-2.pdf"
transcript_status: "pdf_text_extracted_python"
integration_targets:
  - "[[Технический продакт-менеджмент/Машинное обучение и Data Science/00 Навигация/00 Карта темы|домен ML]]"
  - "[[Технический продакт-менеджмент/Машинное обучение и Data Science/00 Навигация/02 Бауманка - Архитектор данных (Data Architect Pro): карта курса|карта курса]]"
tags:
  - "technical-product-management"
  - "lecture-capture"
  - "bmstu-lms"
  - "bmstu"
  - "ml"
  - "data-architecture"
---

# Контекст
- курс: Архитектор данных (Data Architect Pro)
- платформа: bmstu-lms
- domain candidate: Машинное обучение и Data Science
- item kind: material
- source item: `bmstu-data-arch-webinars-d0ff80338fa1d9`
- source ref: https://sdo.bmstu.ru/mod/resource/view.php?id=14067
- content type: resource
- lecture date: -
- artifact path: Технический продакт-менеджмент/Машинное обучение и Data Science/_source/lectures/bmstu-data-arch/2026/07/презентации-преподаватель-мизгирев-лс-scikit-learn-файл/scikit-learn-2.pdf

# Интеграция в vault
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/00 Навигация/00 Карта темы|домен ML]]
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/00 Навигация/02 Бауманка - Архитектор данных (Data Architect Pro): карта курса|карта курса]]

# Raw Text
Архитектор данных (Data Architect
Pro)
Тема: Scikit-Learn
Мизгирев Лев Сергеевич
Преподаватель-практик МГТУ им. Н.Э. Баумана
О преподавателе
• преподаватель-практик МГТУ им. Н.Э. Баумана с высшим 
образованием по специальности «Информационные 
системы и технологии»
• 2-х летний опыт преподавания дисциплин в сфере 
информационных технологий и технического английского 
языка
• прошел профессиональную переподготовку по 
специальности «Переводчик в сфере профессиональной 
коммуникации (английский язык)»
• более 3-х лет работает ведущим программистом в группе IT-
компаний
Мизгирев Лев Сергеевич

Сегодня на занятии
3
2
1 Основные компоненты Sklearn
Построение и оценка модели
3 Ансамбли
4 Кластеризация
4
Scikit-Learn
Scikit-learn (Sklearn) - это библиотека машинного обучения
для языка программирования Python
Основные особенности:
● Простота использования и эффективность
● Поддержка различных алгоритмов машинного обучения
● Активное сообщество и обширная документация
Подзаголовок в одну строку

5
Scikit-Learn
• sklearn.datasets: Загрузка и создание наборов данных
• sklearn.preprocessing: Предобработка данных
• sklearn.model_selection: Разбиение данных и оценка моделей
• sklearn.linear_model: Линейные модели
sklearn.* (любые другие модели)
• sklearn.ensemble: Ансамбли моделей
• sklearn.cluster: Кластеризация
• sklearn.decomposition: Разложение данных
• sklearn.metrics: Оценка качества моделей
Основные компоненты Sclearn
6
Scikit-Learn
Модуль для загрузки готовых датасетов
Sclearn.datasets

7
Scikit-Learn
Модуль для предобработки 
данных - стандартизация, 
нормализация, маппинг на 
нормальное распределение, 
кодировка и многое другое
Sclearn.preprocessing

8
Scikit-Learn
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, 
random_state=42)
Разделение данных на тренировочную и тестовую выборки для 
проверки качества модели.
Sklearn.model_selection
9
Scikit-Learn
Типичный код создания и обучения модели
Построение модели (на примере линейной регрессии)

10
Scikit-Learn
Расчет среднеквадратичной ошибки
Оценка модели (sklearn.metrics)

11
Scikit-Learn
Модель классификации “Случайный лес”, но поддерживаются все 
виды ансемблирования - стекинг, беггинг и бустинг
Ансамбли (sklearn.ensemble)

12
Scikit-Learn
Методы кластеризации (на примере KMeans)
Кластеризация (sklearn.cluster)

13
Scikit-Learn
PCA используется для уменьшения размерности данных
Уменьшение размерности (sklearn.decomposition)

14
Scikit-Learn
Резюме
• Sklearn - мощный инструмент для машинного обучения в
Python
• Подходит для большинства задач машинного обучения
• Легко интегрируется с другими библиотеками Python
do.bmstu.ru

# Что интегрировать в vault
- темы:
- термины:
- задачи и кейсы:
- формулы и ограничения:
- ссылки на target notes:
