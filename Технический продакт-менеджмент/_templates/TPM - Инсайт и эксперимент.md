---
title: "<% tp.file.title %>"
date_created: <% tp.date.now("YYYY-MM-DD") %>
kind: "insight"
domain: "<% await tp.system.suggester(["product-analytics", "enterprise-architecture", "ml-data-science"], ["product-analytics", "enterprise-architecture", "ml-data-science"], false, "Выберите домен:") %>"
status: "active"
hypothesis_status: "<% await tp.system.suggester(["idea", "running", "confirmed", "rejected"], ["idea", "running", "confirmed", "rejected"], false, "Статус гипотезы:") %>"
tags:
  - technical-product-management
  - insight
---
# 💡 <% tp.file.title %>

> [!info] Источник инсайта
> **Откуда:** <% tp.file.cursor(1) %>
> **Дата:** <% tp.date.now("YYYY-MM-DD") %>

## Гипотеза
Мы верим, что...

## Ожидаемый результат
Если мы сделаем **[действие]**, то **[метрика]** изменится на **[величину]** в течение **[срок]**.

## Метод проверки
- [ ] Определить целевую метрику
- [ ] Определить размер выборки (MDE = %)
- [ ] Запустить эксперимент / найти подтверждающие данные
- [ ] Дата старта:
- [ ] Дата окончания:

## Результат
> [!success] Подтверждено / [!failure] Опровергнуто
> 

## Следующий шаг
- 
