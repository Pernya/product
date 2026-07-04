---
title: "Материал - Наука о данных для бизнеса - Дополнительные материалы - Boston housing2 ru.pdf - raw capture"
kind: "capture"
domain: "cross-domain"
status: "raw"
processed: false
capture_source: "lecture-sync"
capture_type: "material"
capture_stage: "raw"
platform: "moodle-hse"
course: "Наука о данных для бизнеса"
lecture_date: ""
domain_candidate: "Продуктовая аналитика и бизнес-анализ"
source_item_id: "hse-data-science-for-business-2063075bb055eb"
source_url: "https://hse.ispringlearn.ru/content/info/358303/from/358126"
artifact_path: "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/_source/lectures/hse-data-science-for-business/2026/07/дополнительные-материалы-boston-housing2-rupdf/bostonhousing2ru.pdf"
transcript_status: "pdf_text_extracted_python"
integration_targets:
  - "[[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Наука о данных для бизнеса/00 Навигация/79 ВШЭ - Наука о данных для бизнеса|79 ВШЭ - DS для бизнеса]]"
  - "[[Технический продакт-менеджмент/Машинное обучение и Data Science/00 Навигация/00 Карта темы|ML/DS карта темы]]"
tags:
  - "technical-product-management"
  - "lecture-capture"
  - "moodle-hse"
  - "hse"
  - "product-analytics"
  - "moodle"
  - "data-science-for-business"
---

# Контекст
- курс: Наука о данных для бизнеса
- платформа: moodle-hse
- domain candidate: Продуктовая аналитика и бизнес-анализ
- item kind: material
- source item: `hse-data-science-for-business-2063075bb055eb`
- source ref: https://hse.ispringlearn.ru/proxy/learn-cnode-0/content/10123069-b4okW-433MJ-hYT5U/eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiIsImtpZCI6ImtpZDEifQ.eyJhdSI6ImlzbHJ1LTEwMTIzMDY5IiwidXUiOiI2ZDY0YmExMS1hNWM0LTExZjAtODFlZS03YWY4NzZjMDU2MTYiLCJjayI6IjEwMTIzMDY5LWI0b2tXLTQzM01KLWhZVDVVIiwiY2kiOiJlNGZiMjI0YS0xMTY4LTExZjEtYjg4OS1hYTBkNzAwMDcyNWUiLCJhbSI6MSwiZXQiOjE3ODM3OTE3ODZ9.oFWn_Odx3ex3ttGWlCUkQFxiB2QK6SJXl2XwWYy2GmE/support/Boston+housing2+ru.pdf
- content type: pdf
- lecture date: -
- artifact path: Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/_source/lectures/hse-data-science-for-business/2026/07/дополнительные-материалы-boston-housing2-rupdf/bostonhousing2ru.pdf

# Интеграция в vault
- [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Наука о данных для бизнеса/00 Навигация/79 ВШЭ - Наука о данных для бизнеса|79 ВШЭ - DS для бизнеса]]
- [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Наука о данных для бизнеса/01 Концепты/79.2 Regression for business - model quality, overfitting, feature design и regularization|79.2 Regression for business]]
- [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Наука о данных для бизнеса/02 Практика/79.P1 Практика и домашние задания - DS use cases|79.P1 DS use cases]]
- [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Наука о данных для бизнеса/02 Практика/79.P2 Boston housing - EDA, regression и MAE|79.P2 Boston housing]]
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/00 Навигация/00 Карта темы|ML/DS карта темы]]

# Raw Text
Стоимость жилья в Бостоне 
В наборе данных содержатся данные бюро переписи населения США по стоимости частных домов в 
Бостоне. Набор данных получен из репозитория StatLib1.  
Каждая строка в наборе данных – это один район (census tract) в Бостоне. Цель вашей работы – 
исследовать зависимости в данных и построить максимально точную модель для предсказания 
стоимости жилья в каждом районе (MEDV – это медианная стоимость частного дома в районе). 
Набор данных содержится в файле boston_housing.xlsx  
 
Ссылки 
Harrison, D. and Rubinfeld, D.L. (1978) Hedonic prices and the demand for clean air. J. Environ. 
Economics and Management 5, 81–102. 
Задание 
1. Проведите разведочный анализ данных для выявления проблем в данных (пропуски, выбросы). 
Используйте графические и количественные методы для выявления предикторов для целевой 
переменной (MEDV). Линейны ли эти зависимости? Есть ли взаимодействия между предикторами? 
2. Разделите данные на обучающую и тестовую выборки. Используйте обучающую выборку для 
построения и сравнения между собой нескольких моделей для прогнозирования MEDV 
(отличающихся наборами предикторов, алгоритмом, параметрами алгоритма). Постарайтесь также 
рассмотреть нелинейные модели и модели с взаимодействием предикторов. Выбрав лучшую модель, 
проверьте ее на тестовой выборке, используя показатель MAE. Если для построения модели была 
преобразована целевая переменная, не забудьте перед расчетом MAE преобразовать ее обратно. 
3. Если в разведочном анализе были обнаружены выбросы, попробуйте очистить от выбросов 
обучающую выборку и перестроить модель на очищенных данных. Проверьте модель на тестовых 
данных (без удаления выбросов из них). Помогла ли очистка данных получить лучший результат? 
 
 
1 http://lib.stat.cmu.edu/datasets/

# Что интегрировать в vault
- темы:
- термины:
- задачи и кейсы:
- формулы и ограничения:
- ссылки на target notes:
