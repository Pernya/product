---
title: "Материал - Наука о данных для бизнеса - Задания - Задание для семинара 4: boston housing - raw capture"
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
source_item_id: "hse-data-science-for-business-798d5c4298b91f"
source_url: "https://hse.ispringlearn.ru/content/info/358303/from/358126"
artifact_path: "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/_source/lectures/hse-data-science-for-business/2026/07/задания-задание-для-семинара-4-boston-housing/заданиедлясеминара4bostonhousing.pdf"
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
- source item: `hse-data-science-for-business-798d5c4298b91f`
- source ref: https://hse.ispringlearn.ru/proxy/learn-cnode-0/content/10123069-r76S0-ZHfrF-rf69p/eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiIsImtpZCI6ImtpZDEifQ.eyJhdSI6ImlzbHJ1LTEwMTIzMDY5IiwidXUiOiI2ZDY0YmExMS1hNWM0LTExZjAtODFlZS03YWY4NzZjMDU2MTYiLCJjayI6IjEwMTIzMDY5LXI3NlMwLVpIZnJGLXJmNjlwIiwiY2kiOiJkODY5MDc4OC0xMTY2LTExZjEtOGQ5Zi01NmRkMTIzNTY5NjkiLCJhbSI6MSwiZXQiOjE3ODM3OTE0MjB9.UacEpIBCWXfP12A6CY2OS92R966A2GO_4hp4S5Q-SrM/support/%D0%97%D0%B0%D0%B4%D0%B0%D0%BD%D0%B8%D0%B5+%D0%B4%D0%BB%D1%8F+%D1%81%D0%B5%D0%BC%D0%B8%D0%BD%D0%B0%D1%80%D0%B0+4%3A+boston+housing.pdf
- content type: pdf
- lecture date: -
- artifact path: Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/_source/lectures/hse-data-science-for-business/2026/07/задания-задание-для-семинара-4-boston-housing/заданиедлясеминара4bostonhousing.pdf

# Интеграция в vault
- [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Наука о данных для бизнеса/00 Навигация/79 ВШЭ - Наука о данных для бизнеса|79 ВШЭ - DS для бизнеса]]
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
