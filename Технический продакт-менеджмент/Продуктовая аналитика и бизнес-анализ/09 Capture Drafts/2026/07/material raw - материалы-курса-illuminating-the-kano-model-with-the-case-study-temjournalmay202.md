---
title: "Материал - Научно-исследовательский семинар \"Основы проведения продуктовых исследований\" - Материалы курса - Illuminating the Kano Model with the case study TEMJournalMay2023_614_622_ дополнительно для чтения.pdf - raw capture"
kind: "capture"
domain: "cross-domain"
status: "raw"
processed: true
capture_source: "lecture-sync"
capture_type: "material"
capture_stage: "raw"
platform: "moodle-hse"
course: "Научно-исследовательский семинар \"Основы проведения продуктовых исследований\""
lecture_date: ""
domain_candidate: "Продуктовая аналитика и бизнес-анализ"
source_item_id: "hse-product-research-basics-fb7f1519e70e7d"
source_url: "https://hse.ispringlearn.ru/content/info/358315/from/358126"
artifact_path: "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/_source/lectures/hse-product-research-basics/2026/07/материалы-курса-illuminating-the-kano-model-with-the-case-study-temjournalmay202/illuminatingthekanomodelwiththecasestudytemjournalmay2023_614_622_дополнительнодлячтения.pdf"
transcript_status: "pdf_text_extracted_python"
integration_targets:
  - "[[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Основы проведения продуктовых исследований/00 Навигация/76 ВШЭ - Основы проведения продуктовых исследований|76 ВШЭ - исследования]]"
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/04 Покрытие материалов Бауманка и ВШЭ|карта покрытия]]"
tags:
  - "technical-product-management"
  - "lecture-capture"
  - "moodle-hse"
  - "hse"
  - "product-analytics"
  - "moodle"
  - "product-research"
---

# Контекст
- курс: Научно-исследовательский семинар "Основы проведения продуктовых исследований"
- платформа: moodle-hse
- domain candidate: Продуктовая аналитика и бизнес-анализ
- item kind: material
- source item: `hse-product-research-basics-fb7f1519e70e7d`
- source ref: https://hse.ispringlearn.ru/proxy/learn-cnode-0/content/10123069-mppyG-ix1at-PQdz6/eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiIsImtpZCI6ImtpZDEifQ.eyJhdSI6ImlzbHJ1LTEwMTIzMDY5IiwidXUiOiI2ZDY0YmExMS1hNWM0LTExZjAtODFlZS03YWY4NzZjMDU2MTYiLCJjayI6IjEwMTIzMDY5LW1wcHlHLWl4MWF0LVBRZHo2IiwiY2kiOiJjMzM0NjM3Mi1hZGJhLTExZjAtYWVmNy04NjU3ZmJiMDFjODciLCJhbSI6MSwiZXQiOjE3ODM3OTA0ODl9.BuDdsbEYykhYhUbIe72tbi_PYj5HI9Sp9UgrMg1Vb-A/support/Illuminating+the+Kano+Model+with+the+case+study+TEMJournalMay2023_614_622_+%D0%B4%D0%BE%D0%BF%D0%BE%D0%BB%D0%BD%D0%B8%D1%82%D0%B5%D0%BB%D1%8C%D0%BD%D0%BE+%D0%B4%D0%BB%D1%8F+%D1%87%D1%82%D0%B5%D0%BD%D0%B8%D1%8F..pdf
- content type: pdf
- lecture date: -
- artifact path: Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/_source/lectures/hse-product-research-basics/2026/07/материалы-курса-illuminating-the-kano-model-with-the-case-study-temjournalmay202/illuminatingthekanomodelwiththecasestudytemjournalmay2023_614_622_дополнительнодлячтения.pdf

# Интеграция в vault
- [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Основы проведения продуктовых исследований/00 Навигация/76 ВШЭ - Основы проведения продуктовых исследований|76 ВШЭ - исследования]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/04 Покрытие материалов Бауманка и ВШЭ|карта покрытия]]

# Нормализованный разбор

## Коротко
Статья не столько объясняет саму модель Kano, сколько показывает операционный слой её применения: как из парных ответов `functional / dysfunctional` получить классификацию атрибутов, вычислить `better / worse`, оценить силу категории и увидеть, где традиционный способ агрегации даёт ложный `indifferent`.

## Темы
- модель Kano как способ связать степень выполнения атрибута с удовлетворённостью;
- дизайн Kano-опроса: парные вопросы по каждому атрибуту и обязательная демография;
- таблица оценки `A / O / M / I / R / Q` и переход от отдельных ответов к итоговой категории;
- расчёт `better`, `worse`, `category strength`, `total strength`;
- spreadsheet workflow для ручной обработки анкет;
- ограничения метода: ties, смешанные сегменты, маленькая выборка, некачественные ответы респондентов.

## Термины
- `Attractive (A)` — неожиданный атрибут, который повышает удовлетворённость, но не вызывает сильного недовольства при отсутствии.
- `One-dimensional (O)` — линейный атрибут: чем лучше выполнен, тем выше удовлетворённость.
- `Must-be (M)` — базовое ожидание; наличие почти не радует, отсутствие резко ухудшает опыт.
- `Indifferent (I)` — атрибут, который для пользователя почти не влияет на оценку.
- `Reverse (R)` — атрибут, наличие которого снижает удовлетворённость.
- `Questionable (Q)` — противоречивый или сомнительный ответ, который не стоит интерпретировать как нормальный сигнал.
- `Functional question` — вопрос о реакции пользователя, если атрибут есть.
- `Dysfunctional question` — вопрос о реакции пользователя, если атрибута нет.
- `Better / SI / SII` — индекс роста удовлетворённости при наличии атрибута.
- `Worse / DSI / DDI` — индекс падения удовлетворённости при отсутствии атрибута.
- `Category strength` — разница между долями двух самых частых категорий.
- `Total strength` — доля ответов, попавших в `A + O + M`, то есть общая ценность атрибута вне indifferent/reverse noise.

## Формулы и правила
$$
Better = \frac{A + O}{A + O + M + I}
$$

$$
Worse = \frac{M + O}{A + O + M + I}
$$

Некоторые авторы ставят для `Worse` отрицательный знак, чтобы индекс жил в диапазоне `0 ... -1`.

$$
Total\ strength = \frac{A + O + M}{A + O + M + I + R}
$$

- `Category strength = % top-1 category - % top-2 category`.
- Традиционное правило финальной категории: выбрать самую частую категорию.
- Альтернативное правило из статьи: если `A + O + M > I + Q + R`, выбирать максимум внутри `A/O/M`; иначе максимум внутри `I/Q/R`. Это снижает риск, когда полезный атрибут получает итоговый `I` только потому, что голоса за `A`, `O` и `M` раскололись.

## Кейс статьи
- Объект: настольная лампа.
- Источник атрибутов: сайты крупных магазинов.
- Выбрано 9 атрибутов: lamp shade, on/off switch, light bulb, linen lamp shade, USB charging ports, LED bulb, power cord, extra-long power cord, faux silk lamp shade.
- Выборка: 25 ответов из соцсети; демография ограничена возрастом.
- Важная оговорка автора: опрос нужен для демонстрации анализа, а не как достаточно репрезентативная база для реальной разработки лампы.

## Что показали результаты
- `Must-be`: `on/off switch`, `light bulb`.
- `Attractive`: `LED bulb`.
- `Indifferent`: `power cord`, `extra-long power cord`, `faux silk lamp shade`.
- `USB charging ports` дали tie между `Attractive` и `Indifferent`.
- `Lamp shade` в традиционном способе вышел как `Indifferent`, но по альтернативному правилу превратился в tie `Must-be + Attractive`.
- `Power cord` показал методологическую проблему: многие респонденты считали его обязательным, но итоговая агрегация всё равно дала `Indifferent`.

## Задачи и практическая польза
- Собрать список атрибутов до опроса через interviews, complaints, market scan или VoC.
- Сконструировать для каждого атрибута пару `functional / dysfunctional` вопросов.
- Собрать таблицу оценивания в spreadsheet и проставить `A/O/M/I/R/Q` по каждому респонденту.
- Сравнить традиционную и альтернативную категоризацию.
- Отдельно смотреть на низкий `category strength`: это маркер смешанных сегментов, маленькой выборки или неудачной формулировки атрибута.
- Сегментировать результаты по демографии, а не смешивать всё в один итог.
- Отлавливать "ленивых" респондентов, которые отвечают `indifferent` почти на всё.

## Q&A
**Q: Зачем в Kano нужны два вопроса на один атрибут?**  
**A:** Потому что удовлетворённость нелинейна: реакция на наличие атрибута и на его отсутствие может быть принципиально разной.

**Q: Почему атрибут может получить итоговый `Indifferent`, хотя многие считают его обязательным?**  
**A:** Потому что традиционный метод берёт только самую частую одиночную категорию, а полезные сигналы могут расколоться между `A`, `O` и `M`.

**Q: Что показывает `category strength`?**  
**A:** Насколько уверенно одна категория выигрывает у второй; низкое значение означает слабую дифференциацию и риск смешанных сегментов.

**Q: Когда Kano-опрос вреден?**  
**A:** Когда атрибуты сформулированы слишком расплывчато, выборка нерелевантна, а команда пытается строить продуктовые решения на маленьком демонстрационном sample.

**Q: Какой главный operational insight статьи?**  
**A:** Сама анкета — только полдела; ценность появляется на этапе нормализации ответов, формул и правил принятия итоговой категории.

# Raw Text
TEM Journal. Volume 12, Issue 2, pages 614-622, ISSN 2217-8309, DOI: 10.18421/TEM122-04, M ay 2023. 
614               TEM Journal – Volume 12 / Number 2 / 2023. 
Illuminating the Kano Model 
with a Case Study
Matthew Barsalou P
1 
P
1 
PQPLUS,  Level 22, West Tower, Bahrain Financial Harbour P.O. Box 20705, Manama, Bahrain 
Abstract – The Kano Model is a well -researched 
approach to rating the attributes of products and 
services. However, much of the research available 
consists of research conducted to identify attributes for 
products and services and evaluations of the Kano 
Model with other approaches. This paper seeks to 
study the analysis of Kano Model results. This paper 
uses a case study of the analysis of Kano Model survey 
results from a survey conducted only to gather data for 
the analysis. The data was analysed using a 
spreadsheet with formulas to perform the necessary 
calculations.  Attributes were rated using Kano Model 
criteria. Several results were tied and an attribute was 
rated as indifferent, even though many respondents 
viewed the attribute as must -be or attractive, 
indicating a need to refine Kano Model evaluation 
criteria.  
Keywords – Kano Model, p roduct attributes, pervice 
attributes, attractive quality, case study. 
1. Introduction
There is a relationship between customer 
satisfaction and the competitiveness of organizations  
[1]. Organizations seek to stay competitive by 
winning new orders for products and services by 
offering quality attributes that bring satisfaction to 
the customer and the Kano Model is used for analysis 
of customer satisfaction aspects for a product or 
service as well as the identification of attributes that 
are desirable to customers. 
DOI: 10.18421/TEM122-04 
34TUhttps://doi.org/10.18421/TEM122-04U34T 
Corresponding author: Matthew Barsalou 
QPLUS,  Level 22, West Tower, Bahrain Financial Harbour 
P.O. Box 20705, Manama, Bahrain  
Email: 34TUmatthew.a.barsalou@gmail.comU34T 
Received:   08 February 2023. 
Revised:     07 May 2023. 
Accepted:  12 May 2023. 
Published: 29 May 2023. 
© 20 23 Matthew Barsalou ; published by 
UIKTEN. This work is licensed under the Creative 
Commons Attribution -NonCommercial-NoDerivs 4.0 
License.
 The article is published with open access atU
https://www.temjournal.com/ 
The Kano Model was originally developed by 
professor Noriaki Kano [2].   
The Kano Model is a two- dimensional model that 
identifies nonlinear attributes that relate to customer 
satisfaction using five attribute classifications to 
identify attractive quality attributes. The attribute 
classifications consist of attractive attributes that 
bring delight to the customer, one -dimensional 
attributes related to performance, must -be attributes 
that are the basic expectations of the customer [3], 
indifferent attributes that don’t concern the customer 
unless they are missing, and reverse attributes that 
would decrease customer satisfaction if they were 
present. The Kano Model identifies both attributes 
customers want and attributes that customers do not 
want and captures the unstated needs of customers. 
The Kano Model can capture the VoC (Voice of the 
Customer), which is useful for developing products 
that a customer will want [4]. 
The Kano Model has  been extensively researched 
and both publications on the Kano Model and 
citations of publications on the Kano Model have 
been rapidly increasing [5]. The literature provides 
illustrations of the Kano Model used across a wide 
range of industries. There are also variations on the 
Kano model in the literature. For example , the Kano 
model has been combined with QFD (Quality 
Function Deployment) [6]. 
The emphasis of many Kano Model papers is on 
identifying attributes for a product or service or 
exploring a variation on the Kano Model. This paper 
seeks to illustrate the analysis of Kano Model results 
using a case study based on a Kano Model survey 
conducted only to generate data for the analysis. 
2. Literature Review
T
he Kano Model is used for identifying and 
pri
oritizing attributes for products and services. The 
Kano Model depicted in Figure 1 shows the 
relationship between the degree of fulfillment of 
various types of attributes and customer satisfaction. 
The X-axis depicts degree of fulfillment and the Y -
axis depicts the level of customer satisfaction [7]. 
The attractive attributes increase satisfaction, must -
be attributes are unnoticed unless absent, in which 
case the absence brings dissatisfaction, and one-
dimensional attributes are performance attributes that 
bring satisfaction as they increase [8]. 
TEM Journal. Volume 12, Issue 2, pages 614-622, ISSN 2217-8309, DOI: 10.18421/TEM122-04, May 2023. 
TEM Journal – Volume 12 / Number  2 / 2023.                                                                                                                              615 
 
 
Figure 1. Kano Model  
(Reproduced from a 2019 paper by Materla and Cudney. 
Reprinted with permission from ASQ © 2019 ASQ, www.asq.org 
All rights reserved. No further distribution allowed without 
permission.) 
 
A survey is used to rate attributes for the Kano 
Model; however, the first step in using the Kano 
Model is identification of the needs and expectations 
of customers to use as attributes in the survey. The 
survey must collect demographic data as some 
demographic groups may have preferences that differ 
from other demographic groups.  
For example, a study found that males are 
indifferent to camera weight, while females consider 
low-weight to be a must-be attribute [9]. 
A Kano Model survey uses paired questions asking 
customers how they feel if an attribute is present and 
how the customers would feel if the attribute was not 
present [10], with the first question being a 
functional question and the second question being a 
dysfunctional question [11]. 
An example of a functional question is “How 
would you feel if the online platform offers low -cost 
design?” and an example of a dysfunctional question 
is “How would you feel if the online platform doesn't 
offer low cost design?” [ 12]. The possible functional 
and dysfunctional question answers consist of I like it 
that way, it must be that way, I am neutral, I can live 
with it that way, and I dislike it that way [13]. 
Evaluation of the survey results requires use of a 
table [14] such as the one shown below in Table 1. 
Each question had a functional and dysfunctional 
version and where the two results meet is the rating. 
The ratings consist of Q (Questionable), A 
(Attractive), I (Indifferent), M (Must -be), O (one -
dimensional) and R(Reverse) [15].  
 
Table 1. Kano evaluation table reproduced from a 2019 paper by Materla and Cudney  .  
(Reprinted with permission from ASQ © 2019 ASQ, www.asq.org All rights reserved. No further distribution allowed without 
permission). 
 
 
 
Attractive requirements are not articulated by the 
customer, but cause customer delight when present 
and may be unnoticed if they are not present. For 
example, an attractive attribute in a vehicle is an 
automated window cleaning [ 16]. Must-be attributes 
are not expressed, but must be present and are 
unnoticed if present . However, must -be attributes 
cause dissatisfaction i f they are not present. For a 
hotel, a must -be attribute would be a Wi -Fi and 
access to the internet [ 17]. One -dimensional 
attributes exhibit a linear relationship between the 
performance of an attribute and customer 
satisfaction, with satisfaction creasing as 
performance increases [18]. Indifferent attributes 
have no impact on satisfaction; regardless of whether 
they are present or not. For a television, an 
indifferent attribute would be sound that originates 
from two locations on the television instead of just 
one location [19].  
Reverse attributes will be unnoticed if absent, but 
cause dissatisfaction when present . A hot pepper in 
food could be an example of a reverse attribute [20]. 
Questionable attributes are excluded from the Kano 
Model. They may be the result of responses that 
contradict each other  [21].  
The attributes within the Kano Model can drift 
over tim e. For example, an attractive attribute may 
eventually become one -dimensional and then finally 
a must -be attribute [ 22]. The expect ed change over 
time is indifferent attributes becoming attractive and 
then one -directional, and finally must -be; however, 
importance goes from must -be to one -dimensional, 
attractive, and then indifferent [23].  
A value for best and worst is calculated for each 
attribute. The best is sometimes referred to as SI 
(Satisfactions Index) and the worst may be referred 
to as DSI (Dissat isfaction Index) [24] and best may 
also be SII (Satisfaction Increment Index) and worse 
may be DDI (Dissatisfaction Decrement Index [25]. 

TEM Journal. Volume 12, Issue 2, pages 614-622, ISSN 2217-8309, DOI: 10.18421/TEM122-04, May 2023. 
616                                                                                                                               TEM Journal –  Volume 12 / Number 2 / 2023. 
The formula for best is 
 
𝐴+𝑂
𝐴+𝑂+𝑀+𝐼 (Lio et al. 2015). 
 
The formula for worst is 
 
𝑀+𝑂
𝐴+𝑂+𝑀+𝐼 (Lio et al. 2015). 
 
Some authors use  the negative sign in the formula 
for worst, either with the  negative one in the formula 
[26], or with a negative sign before the formula. The 
resulting values for best and worst range from zero to 
one if a negative sign is not used. The values range 
from zero to one for best and zero to negative one for 
worst when a negative sign is used . The results for  
best and worst may be converted to parentage. 
Results of the Kano Model are displayed in a table  
used in the paper  [27], with the  attribute type with 
the most results listed as the final category; however, 
more than one attribute ma y be listed as the final 
factor when there is an equal number of occurrences 
for two or more attribute types.  
There is an alternative method for determi ning the 
final category with the maximum value used for A, 
O, or M if the sum of A, O, and M is greater than the 
sum of I, Q, and R, or the maximum value for I, Q, or 
R if the sum of A, O, and M, is less than the sum of I, 
Q, and R. This is done because de tailed questions 
may get many A, M, O, and I results, with the final 
category being I even though most respondents 
viewed attribute as A, M, or O [ 28], which may 
result in a different final attribute type than when 
using the traditional method [29]. 
The ta ble may also contain SI and DSI or better 
and worse results, as well as category strength and 
total strength [ 30]. The category strength is the 
difference between the percentage for the attribute 
type with the highest value and the attribute type 
with the second highest value and a low value for 
category strength is an indication that two values 
were equal or close, which is an indication that 
different market segments were combined, or the 
sample size was too small to differentiate between 
attributes. The total strength is calculated as  
 
𝐴+𝑂+𝑀
𝑀+𝑂+𝐴+𝐼+𝑅. 
 
The attributes in the table may be coded, such as 
A1 [31] or 1 [32], representing the term feature in 
place of attribute. The better and worse values, 
representing satisfaction and dissatisfaction, are 
plotted in a scatter plot with four quadrants with the 
identifier for the attribute. The top of the plot 
represents a high degree of customer satisfaction and 
the bottom represents a lower degree of customer 
satisfaction. The left -side of the plot represents no 
degree of fulfillment of an attribute and the right side 
represents full fulfillment of an attribute [33]. 
The upper left corner can be viewed as bonuses or 
wow factors [34] and is the area to concentrate on 
[35]. The upper right corner is related to performance 
and should be maintained, while the lower -right 
corner can be given a low priority [ 36] as attributes 
here can be viewed as nice to have. 
 
3. Methodology 
 
This paper uses a case study methodology. A case 
study is a type of qualitative research where the 
description and analysis pertain to an individual unit 
such as one event and is used to provide a greater 
deeper degree of depth and understanding [ 37]. The 
case study method was selected because a case study 
is ideal for current real -life events with a focus on 
both how and why [38]. 
This case study uses a table lamp as an example. 
To identify attributes for the Kan o Model example, 
big box department store websites were searched for 
table lamps and the listed attributes were copied to 
Table 2. 
 
Table 2. Potential attributes (by author) 
 
 
 
     There were nine attributes selected for the Kano 
Model study. These were lamp shade, on/off switch, 
light bulb, linen lamp shade, USB charging ports, 
LED bulb, power cord, extra -long power cord, and 
faux silk lamp shade. The survey was posted on a 
social media site and had 25 responses. However, the 
purpose of the survey was only to generate real data 
for explaining the Kano Model and may not be  
sufficiently representative for actually using the 
results to develop a table lamp. This survey collected 
demographic data consis ting of age. Additional 
demographic data could have been collected; 
however, the purpose of the survey was only to 
illustrate analysis of the Kano Model results, 
demographic data was limited to age only. 
 
 

TEM Journal. Volume 12, Issue 2, pages 614-622, ISSN 2217-8309, DOI: 10.18421/TEM122-04, May 2023. 
TEM Journal – Volume 12 / Number  2 / 2023.                                                                                                                              617 
Table 3. Questions for the table lamp survey (by author) 
 
 
 
4. Results 
 
A table in a worksheet was created for evaluating 
the survey results. The respondent number was listed 
on the left side, followed by the question number 
based on the number in the survey form. The 
functional and dysfunctional questions were then 
listed together with an identifier number for the 
attribute. Table 4 shows the worksheet for the first 
attribute only. 
 
 
Table 4. Survey analysis worksheet (by author) 
 

TEM Journal. Volume 12, Issue 2, pages 614-622, ISSN 2217-8309, DOI: 10.18421/TEM122-04, May 2023. 
618                                                                                                                               TEM Journal –  Volume 12 / Number 2 / 2023. 
The worksheet was then filtered by respondent and 
question number, with an “X” placed under the 
respondent’s answer in the survey. The work sheet 
was then filtered by both respondent number and the 
attribute number in the question. This was done to 
determine the rating based on the Kano Model 
evaluation table previously shown in Table 1. Table 
5 depicts the first respondent’s answers to the 
functional and dysfunctional questions for the first 
attribute. In this example, the first respondent’s 
rating for the first attribute is M for must-be. 
 
 
Table 5. Example of responses from respondent one for attribute one (by author)  
 
 
 
Once the worksheet was updated with all responses 
and ratings, the table was filtered by the functional 
question for each using the question number (see 
Table 6). The ratings were then copied to a new 
worksheet. 
 
 
Table 6. Worksheet filtered by functional questions (by author) 
 
 
 
Once in the new worksheet, the ratings under each 
question were sorted alphabetically to make it easier 
to count the number of occurrences for each rating. 
Table 7 shows the worksheet for sorting  would look 
before the contents of the worksheet are sorted. 
 
Table 7. Worksheet for sorting ratings (by author)
 

TEM Journal. Volume 12, Issue 2, pages 614-622, ISSN 2217-8309, DOI: 10.18421/TEM122-04, May 2023. 
TEM Journal – Volume 12 / Number  2 / 2023.                                                                                                                              619 
 
Once the number of occurrences of each category 
was identified, the results for each attribute w ere 
listed in Table 8. The category with the most results 
was then listed under final category.  
For attribute one, which was lamp shade, the most 
common rating was I for indifferent and this was 
listed under traditional final category. 
 
 
Table 8. Evaluation of Kano Model attributes (by author) 
 
 
 
The sums of A, O, and M, as well as the sums of I, 
Q, and R, were identified and listed in the table. The 
alternative final category is based on the higher value 
for A, O, and M versus I, Q, and R. For the lamps 
shade, A, O, and M had a higher sum; therefore, the 
highest value of A, O, and M would be the final 
category using the alternative method. In this case, M 
and A were tied with 6 occurrences each; therefore, 
they were both selected as the final category 
according to the alternative method.  
The categ ory that occurs the most is found by  
identifying the percentage of responses for the 
category that had the most responses. This is 
category I with 8 responses and the percentage for 
attribute I is  
 
8
1+6+3+6+8+1*100, 
 
which equals 32%.  
 
 
The second most c ommonly occurring category is 
M or A , as they each had 6 responses.  The second 
highest percentage for the 2 attributes with 6 
occurrences each would be  
 
6
1+6+3+6+8+1*100, 
 
which equals 24% each.  
Category strength indicates the value of the 
attribute whe n considering the final category and is 
identified by determining the percent of the two 
highest categories and then finding  the difference 
between the two percentages.  
The difference between 32% and 24%  is 8; 
therefore, strength is 8%, indicating low 
differentiation between the most frequently occurring 
result and the next lower number of occurrences, 
which in this case, were tied. Total strength is 
determined using M, O, and A to identify the overall 
value for an attribute determining the percent of 
responses that were M, O, and A for each attribute  
[39]. For the first attribute, this would be 
 
6+3+6
1+6+3+6+8+1*100, 
 
which equals 62.5%. 
The attributes that make the product or service 
better are identified by adding A + O and dividing by 
A + O + M + I and are listed under better. The better 
value for the first attribute would be  
 
6 + 3
6+3+ 6+8*100, 
 
which equals 39.1%. 
The attributes that make the product or service 
worse are identified by adding O + M and dividing 
by A + O + M + I. The first attribute would be  
 
3+6
6+3+ 6+8*100, 
 
which equals 39.1%. 
The better and worse results are then plotted with 
better on the y -axis with higher values representing 
higher customer satisfaction and worse on the x -axis, 
with the degree of achievement being represented by 
higher values as shown in Figure 2. 
 

TEM Journal. Volume 12, Issue 2, pages 614-622, ISSN 2217-8309, DOI: 10.18421/TEM122-04, May 2023. 
620                                                                                                                               TEM Journal –  Volume 12 / Number 2 / 2023. 
 
 
Figure 2. Kano Model results (by author) 
 
 
5. Discussion 
 
A survey was conducted to collect data for the 
Kano Model. The sample size was small and may not 
consist of those who would actually be interested in 
purchasing a table lamp; however, the resulting 
analysis illustrates the use of the Kano Model.  
A large amount of data needed to be processed to 
analyze the Kano Model survey results. Using a 
spreadsheet with filters for identifying the responses 
and classifying the ratings was helpful. Additional 
use of filters made it possible to quickly sum the 
results and  enter them into the evaluation table. 
Formulas in the cells took care of performing the 
many required calculations.  
Based on the Kano Model, a table lamp must have 
an on/off switch and a light bulb. This makes sense 
as a light bulb is needed for a lamp to function and an 
on/off switch is needed unless the lamp is supposed 
to be continuously lit.   
A power cord, extra-long power cord, and faux silk 
lamp shade were found to be indifferent. The 
classification of a power cord as indifferent was 
unexpected as a power cord is needed for a lamp. 
Nine respondents rated a power cord as a must -be 
attribute; however, there were 11 respondents who 
rated the power cord as indifferent, and even one that 
rated the power cord as a reverse attribute. One 
potential explanat ion for this could be that 
respondents assumed there would be an alternative 
supply of power such as a battery. 
The LED bulb was rated as an attractive attribute. 
The results of the USB charging ports were tied as 
attractive and indifferent using both the traditional 
method and the alternative method.  
A lamp shade was rated as indifferent attribute 
using the traditional method and tied as must -be and 
attractive using the alternative method. There were 
six occurrences each for must -be and attractive and 
eight for indifferent and the indifferent results would 
have over whelmed the results from respondents who 
wanted a lamp shade, but were divided between 
must-be and attractive, which illustrates the value of 
using the alternative method. 
The power cord exampl e presents an opportunity 
for further research. The number of responses who 
rated the power cord as must -be, one -dimensional, 
and attractive were tied with the number of responses 
that rated the power cord as indifferent and reverse 
and the one response that was questionable tipped the 
scales towards an overall rating of indifferent, 
indicating a need to further refine the alternative 
formula for final category to ensure needed attributes 
are not discarded.  
One respondent rated everything as indifferent. 
This could presumably happen when a respondent 
has no interest in the product or service being 
evaluated, or the respondent is simply failing to put 
effort into the responses.  
An opportunity for further study would be to 
identify a method or criteria for d etecting such 
responses as well as a course of action to take when 
such responses are detected. An additional 
refinement of the Kano Model could be criteria for 
selecting an attribute when two attributes are tied.  
 

TEM Journal. Volume 12, Issue 2, pages 614-622, ISSN 2217-8309, DOI: 10.18421/TEM122-04, May 2023. 
TEM Journal – Volume 12 / Number  2 / 2023.                                                                                                                              621 
6. Conclusion 
 
This case study demonstrated the analysis of Kano 
Model data using a spreadsheet for processing the 
data, which is an aspect of the Kano Model that is 
neglected in the literature where the emphasis may be 
on identifying attributes for a product or service,  or 
integration of the Kano Model with another 
methodology.  
The spreadsheet approach was well -suited for the 
analysis of the Kano Model survey results. However, 
potential improvement points were  found when 
observing the final results. Some r esults were ti ed 
between two categories and an attribute that was 
desired by many respondents, a power cord, was still 
rated as only indifferent using both the traditional 
and the alternative evaluation method.  
The Kano Model is well -researched and is an 
effective meth od for identifying product or service 
attributes. However, further refinement of the 
evaluation criteria should be undertaken to deal with 
tied responses, situations where an attribute desired 
by many is still rated as indifferent, and respondents 
who do not properly answer the questions. 
 
References   
 
[1]. Thusyanthy, V., & Tharanikaran, V. (2017). 
Antecedents and outcomes of customer satisfaction: a 
comprehensive review.  International Journal of 
Business and Management, 12(4), 144-156. 
[2]. Marouni, H. (2014). The  Certified Manager of 
Quality/Organizational Excellence Handbook.  Quality 
Progress, 47(6), 68. 
[3]. Basirian, P. P., & Mishra, S. (2022). Reaching Full 
Potential. Quality Progress, 55(4), 12-17. 
[4]. Sharif Ullah, A. M. M., & Tamaki, J. I. (2011). 
Analysis of Kano‐model‐based customer needs for 
product development.  Systems Engineering,  14(2), 
154-172.   Doi: 10.1002/sys.20168. 
[5]. Luor, T., Lu, H. P., Chien, K. M., & Wu, T. C. 
(2015). Contribution to quality research: A literature 
review of Kano's model from 1998 t o 2012.  Total 
Quality Management & Business Excellence,  26, 234-
247. Doi: 10.1080/14783363.2012.733264. 
[6]. Chang, K. C., & Chen, M. C. (2011). Applying the 
Kano model and QFD to explore customers' brand 
contacts in the hotel business: A study of a hot spring 
hotel. Total Quality Management, 22(1), 1-27.  
Doi: 10.1080/14783363.2010.529358. 
[7]. Hamilton, M., & Caruso, B. (2010). VOICE OF THE 
CUSTOMER High Priority.  Quality progress , 43(2), 
24-31. 
[8]. Shen, Y., Kokkranikal, J., Christensen, C. P., &  
Morrison, A. M. (2021). Perceived importance of and 
satisfaction with marina attributes in sailing tourism 
experiences: A kano model approach.  Journal of 
Outdoor Recreation and Tourism, 35, 100402.  
Doi: 10.1016/j.jort.2021.100402. 
 
[9]. Zhu, D.S., C.T. Lin, C .H. Tsai & J.F. Wu. (2010). A 
Study on the Evaluation of Customers’ Satisfacti on- 
The Perspective of Quality.  International Journal for 
Quality Research, 4(2), 105-116. 
[10]. Fekry, A. A., El Zafarany, A. M., & Shamseldin, A. 
K. M. (2014). Develop an environmental assessment 
technique for human comfort requirements in 
buildings. HBRC Journal, 10(1), 1-9.  
Doi: 10.1016/j.hbrcj.2013.05.013. 
[11]. Sunmola, F. T., & Shehu, Y. U. (2020). A case study 
on performance features of electronic tendering 
systems. Procedia Manufacturing, 51, 1586-1591. 
 Doi: 10.1016/j.promfg.2020.10.221. 
[12]. Montenegro, J. F., Contreras, P. A., & Sáenz, F. 
(2021). Hybridization of the Kano model and bu siness 
model canvas: aeronautical and metalworking 
industry in Bogota, Colombia. Heliyon, 7(10).  
Doi: 10.1016/j.heliyon.2021.e08097. 
[13]. Matzler, K., & Hinterhuber, H. H. (1998). How to 
make product development projects more successful 
by integrating Kano's model of customer satisfaction 
into quality function 
deployment. Technovation, 18(1), 25-38. 
 Doi: 10.1016/S0166-4972(97)00072-2. 
[14]. Fofan, A. C., Oliveira, L. A. B. D., Melo, F. J. C. D., 
Jerônimo, T. D. B., & Medeiros, D. D. D. (2019). An 
integrated methodology using PROMETHEE and 
Kano’s Model to rank strategic 
decisions. Engineering Management Journal , 31(4), 
270-283.    Doi: 10.1080/10429247.2019.1655351. 
[15]. Bilgili, B., Erciş, A., & Ünal, S. (2011). Kano model 
application in new product development an d customer 
satisfaction (adaptation of traditional art of tile 
making to jewelries). Procedia-Social and Behavioral 
Sciences, 24, 829-846.  
Doi: 10.1016/j.sbspro.2011.09.058. 
[16]. Kohli, A., & Singh, R. (2021). An assessment of 
customers’ satisfaction for emerging technologies in 
passenger cars using Kano model.  Vilakshan-XIMB 
Journal of Management, 18(1), 76-88. 
Doi: 10.1108/XJM-08-2020-0103. 
[17]. Chiang, C. F., Chen, W. Y., & Hsu, C. Y. (2019). 
Classifying technological innovation attributes for 
hotels: an app lication of the Kano model.  Journal of 
Travel & Tourism Marketing, 36(7), 796-807. 
Doi: 10.1080/10548408.2019.1575786. 
[18]. Singh, R. K., Elrod, C. C., & Cudney, E. A. (2012). 
Comparative analysis of quality function deployment 
methodologies: A case study analysis.  Quality 
Management Journal, 19(1), 7-23. 
[19]. Lee, M. C., & Newcomb, J. F. (1997). Applying the 
Kano methodology to meet customer requirements: 
NASA's microgravity science program.  Quality 
Management Journal, 4(3), 95-106. 
Doi: 10.1080/10686967.1997.11918805. 
[20]. Chen, L. S., Liu, C. H., Hsu, C. C., & Lin, C. S. 
(2010). C -Kano model: A novel approach for 
discovering attractive quality elements.  Total Quality 
Management, 21(11), 1189-1214. 
Doi: 10.1080/14783363.2010.529347. 
[21].  Shahin, A., & Ebrahimi, S. (2021). Revising the 
interrelationship matrix of house of quality by the 
Kano model. The TQM Journal, 33(4), 804-822. 
TEM Journal. Volume 12, Issue 2, pages 614-622, ISSN 2217-8309, DOI: 10.18421/TEM122-04, May 2023. 
622                                                                                                                               TEM Journal –  Volume 12 / Number 2 / 2023. 
[22]. Madzík, P. (2018). Increasing accuracy of the Kano 
model–a case study.  Total Quality Management & 
Business Excellence, 29, 387-409. 
[23]. Ko, H. T., Lu, H. P., & Yu, H. (2012). Comparative 
analysis of experience- oriented customer needs based 
on the Kano model: an empirical study.  The Service 
Industries Journal, 32(12), 1973-1990. 
Doi: 10.1080/02642069.2010.545885. 
[24]. Salahuddin, M., & Lee, Y. A. (202 1). Identifying 
key quality features for wearable technology 
embedded products using the Kano 
model. International Journal of Clothing Science and 
Technology, 33(1), 93-105. 
Doi: 10.1108/IJCST-08-2019-0130.  
[25]. Kuo, Y. F. (2004). Integrating Kano’s model into  
web-community service quality.  Total Quality 
Management & Business Excellence , 15(7), 925- 939. 
Doi: 10.1080/14783360410001681854. 
[26]. Low, S., Tan, K. C., Peacock, B., Loh, S. K., & Ping, 
C. Y. (2015). A proposed Kano- inspired framework 
applied to job satisfa ction for mature 
Singaporeans. Procedia Manufacturing,  3, 4892-
4899. Doi:  10.1016/j.promfg.2015.07.619. 
[27]. Audiverth, H. L. F., de Oliveira Garcia, A., Salvucci 
Celeste Ormenese, R. D. C., & Bertoldo Pacheco, M. 
T. (2021). Use of the Kano model and sensory 
evaluation in the development of an iron supplement 
for women. Journal of Sensory Studies, 36(4).  
Doi: 10.1111/joss.12655. 
[28]. Berger, C, R. Blauth, D. Boger, C. Bolster, G. 
Burchill, W. DuMouchel, F. Pouliot, R. Richter, A. 
Rubinoff, D. Shen, M. Timko, and D. Walden. (1993). 
Kano's methods for understanding customer -defined 
quality. Center for quality management journal , 2(4), 
3-36. 
[29]. Wardy, W., Mena, B., Nongtaodum, S., No, H. K., & 
Prinyawiwatkul, W. (2014). Exploring the Drivers of 
Purchase Intent and Consume r Satisfaction of 
Chicken Eggs Using Principal Component Analysis 
and the K ano Model.  Journal of Sensory 
Studies, 29(6), 463-473.Doi: 10.1111/joss.12127. 
[30]. Materla, T., & Cudney, E. A. (2019). An exploration 
of patient satisfaction attributes using the Kano  
model. The Journal for Quality and 
Participation, 42(3), 18-26. 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
[31]. Tesavrita, C., & Suryadi, D. (2012). Identification of 
Herzberg's Motivator -Hygiene Factors for SME's 
Workers: Case Study of SME in Bandung, 
Indonesia. Procedia Economics and Finance , 4, 299-
303. Doi: 10.1016/S2212-5671(12)00344-9. 
[32]. Mao, J., Xie, L., Zhao, Q., Xiao, M., Tu, S., Sun, W., 
& Zhou, T. (2022). Demand analysis of an intelligent 
medication administration system for older adults 
with chronic diseases based on the Kano 
model. International Journal of Nursing 
Sciences, 9(1), 63-70.  
Doi: 10.1016/j.ijnss.2021.12.012. 
[33]. Löfgren, M., & Witell, L. (2008). Two decades of 
using Kano's theory of attractive quality: a literature 
review. Quality Management Journal , 15(1), 59- 75. 
Doi: 10.1080/10686967.2008.11918056. 
[34]. Mills, R., Newnes, L. B., & Nassehi, A. (2016). 
Balancing global customer needs and profitability 
using a novel business model for new model 
programmes in the automotive industry.  Procedia 
CIRP, 52, 56-61. Doi: 10.1016/j.procir.2016.08.004 
[35]. Mourtzis, D., Vlachou, E., Siganakis, S., 
Zogopoulos, V., Kaya, M., & Bayrak, I. T. (2017). 
Mobile feedback gathering app for frugal product 
design. Procedia Cirp, 60, 151-156. 
Doi: 10.1016/j.procir.2017.01.042. 
[36]. Pai, F. Y., Yeh, T. M., & Tang, C. Y. (2018). 
Classifying restaurant service quality attributes by 
using Kano model and IPA approach.  Total Quality 
Management & Business Excellence,  29, 301 -328. 
Doi: 10.1080/14783363.2016.1184082. 
[37]. Simon, A., Sohal, A., &  Brown, A. (1996). 
Generative and case study research in quality 
management: Part I: theoretical considerations. 
International Journal of Quality & Reliability 
Management, 13(1), 32-42. 
[38]. Verleye, K. (2019). Designing, writing -up and 
reviewing case study res earch: an equifinality 
perspective. Journal of Service Management , 30(5), 
549-576. Doi: 10.1108/JOSM-08-2019-0257.  
[39]. Robinson, C. (2009). At Your Request: How is Kano 
Survey Prepared and Analyzed?. Journal for Quality 
and Participation, 31(3), 1-3.

# Что интегрировать в vault
- темы:
  - Kano как исследовательский метод для классификации продуктовых атрибутов по типу удовлетворённости.
  - Spreadsheet-анализ Kano-опроса и проверка устойчивости итоговой категории.
- термины:
  - `functional / dysfunctional question`, `A/O/M/I/R/Q`, `better`, `worse`, `category strength`, `total strength`.
- задачи и кейсы:
  - кейс настольной лампы на 9 атрибутов и 25 ответов;
  - задача сравнить традиционную и альтернативную финальную категоризацию;
  - задача выявлять tie, mixed segments и careless respondents.
- формулы и ограничения:
  - `Better = (A + O) / (A + O + M + I)`;
  - `Worse = (M + O) / (A + O + M + I)`;
  - `Total strength = (A + O + M) / (A + O + M + I + R)`;
  - ограничения: OCR не восстановил содержимое таблиц и scatter plot полностью, выборка маленькая и нерепрезентативная.
- ссылки на target notes:
  - [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Основы проведения продуктовых исследований/01 Концепты/76.2 Kano survey analysis - paired questions, better-worse и category strength|76.2 Kano survey analysis]]
  - [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Основы проведения продуктовых исследований/00 Навигация/76 ВШЭ - Основы проведения продуктовых исследований|76 ВШЭ - исследования]]
  - [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/04 Приоритизация и roadmap/23 Системные фреймворки приоритизации|23 Системные фреймворки приоритизации]]

## Осталось недоразобранным
- OCR дал только упоминания `Table 2-8` и `Figure 2`, но не восстановил их содержимое в пригодном для точного переноса виде.
- Не извлечена отдельная возрастная сегментация ответов: статья лишь сообщает, что возраст собирался как демография.
- Не сверстан отдельный reference note по библиографии статьи.
- В этом course cluster ещё не сведены вместе соседние Kano-источники:
  - [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/09 Capture Drafts/2026/07/material raw - материалы-курса-the_kano_model_how_to_delight_your_customers_дополнительно-для-ч|The Kano Model: How to Delight Your Customers]]
  - [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/09 Capture Drafts/2026/07/material raw - материалы-курса-обязательно-для-чтения-model-udovletvorennosti-potrebitelya-n-ka|Model удовлетворённости потребителя Н. Kano]]
  - [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/09 Capture Drafts/2026/07/material raw - материалы-курса-обязательно-для-чтения-применение-метода-кано-для-оценки-удовлет|Применение метода Кано для оценки удовлетворённости]]
