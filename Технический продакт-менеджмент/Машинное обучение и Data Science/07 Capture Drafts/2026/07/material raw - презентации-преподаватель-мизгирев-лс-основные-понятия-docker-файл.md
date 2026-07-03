---
title: "Материал - Архитектор данных (Data Architect Pro) - Презентации (преподаватель Мизгирев Л.С.) - Основные понятия Docker Файл - raw capture"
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
source_item_id: "bmstu-data-arch-webinars-bd03d8a7efc6e0"
source_url: "https://sdo.bmstu.ru/mod/resource/view.php?id=15044"
artifact_path: "Технический продакт-менеджмент/Машинное обучение и Data Science/_source/lectures/bmstu-data-arch/2026/07/презентации-преподаватель-мизгирев-лс-основные-понятия-docker-файл/7-docker.pdf"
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
- source item: `bmstu-data-arch-webinars-bd03d8a7efc6e0`
- source ref: https://sdo.bmstu.ru/mod/resource/view.php?id=15044
- content type: resource
- lecture date: -
- artifact path: Технический продакт-менеджмент/Машинное обучение и Data Science/_source/lectures/bmstu-data-arch/2026/07/презентации-преподаватель-мизгирев-лс-основные-понятия-docker-файл/7-docker.pdf

# Интеграция в vault
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/00 Навигация/00 Карта темы|домен ML]]
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/00 Навигация/02 Бауманка - Архитектор данных (Data Architect Pro): карта курса|карта курса]]

# Raw Text
Архитектор данных (Data Architect 
Pro)
Тема: Основные понятия Docker
Мизгирев Лев Сергеевич
Преподаватель-практик МГТУ им. Н.Э. Баумана
О преподавателе
• преподаватель-практик МГТУ им. Н.Э. Баумана с высшим 
образованием по специальности «Информационные системы и 
технологии»
• 2-х летний опыт преподавания дисциплин в сфере 
информационных технологий и технического английского языка
• прошел профессиональную переподготовку по специальности 
«Переводчик в сфере профессиональной коммуникации 
(английский язык)»
• более 3-х лет работает ведущим программистом в группе IT-
компаний
Мизгирев Лев Сергеевич

Сегодня на занятии
3
2
1
Введение в Docker
Основные команды
3
Dockerfile
4
Docker compose
4
Введение в Docker
Из чего состоит?
1. Образы
2. Контейнеры
3. Volumes
4. Networks 

5
Введение в Docker
Образ
• Read-only шаблон с набором инструкций, предназначенных для создания контейнера
• Образ состоит из неизменяемых слоев, каждый из которых добавляет/удаляет/изменяет 
файлы из предыдущего слоя
• Неизменяемость слоев позволяет их использовать совместно в разных образах

6
Введение в Docker
Контейнеры
Контейнер - это запущенный образ
 

7
Введение в Docker
Установка Docker
# Скачиваем скрипт установки docker
curl -fsSL https://get.docker.com -o get-docker.sh 
# запускаем скрипт
sudo sh get-docker.sh
# добавляем текущего пользователя в группу docker (чтобы использовать 
команды без sudo)
sudo usermod -aG docker $USER
 
8
Основные команды
docker ps
Отображает список запущенных контейнеров
$ docker ps
CONTAINER ID          IMAGE                COMMAND
05ba9499f696           nginx "nginx -g 'daemon of…”
CREATED                   STATUS                     PORTS
About a minute ago  Up About a minute  0.0.0.0:8888->80/tcp 
NAMES
affectionate_bouman
$ docker ps –a – отображает список всех контейнеров в системе
 
9
Основные команды
Запускает контейнер с Alpine Linux и установленным ruby 
docker run --rm -it -v `pwd`:/app ruby:2.7-alpine ash
 
10
Основные команды
Запускает команду в контейнере из образа
$ docker run IMAGE [COMMAND]
ruby:2.7-alpine – запускаемый образ
ash – команда для запуска консоли
Если команда не указана, запускается команда по умолчанию, которая указана в 
конфигурации образа
docker run --rm -it -v `pwd`:/app ruby:2.7-alpine ash
 
11
Основные команды
При установке параметра --rm контейнер после остановки будет удален.
$ docker ps –a 
# запомнить количество контейнеров
$ docker run --rm ruby:2.7-alpine
$ docker ps –a 
# количество контейнеров не изменилось
$ docker run ruby:2.7-alpine
# появился остановленный контейнер со статусом «Exited (0) X seconds ago»
docker run --rm -it -v `pwd`:/app ruby:2.7-alpine ash
 
12
Основные команды
Комбинация параметров i и t позволяет запустить контейнер в интерактивном 
режиме, таким образом вам станет доступной консоль внутри контейнера. 
$ docker run --rm ruby:2.7-alpine ash
$ docker run --rm -it ruby:2.7-alpine ash
docker run --rm -it -v `pwd`:/app ruby:2.7-alpine ash
 
13
Основные команды
   (pwd -     )  Монтирует локальную папку выводит путь к текущей директории в
 /app  папку внутри контейнера
docker run --rm -it -v `pwd`:/app ruby:2.7-alpine ash
 
14
Основные команды
$ docker run --rm –p 8888:80 nginx
Cвязывает локальный порт хостовой машины с портом приложения в 
контейнере
$ docker run --rm nginx
# открыть в браузере localhost 
$ docker run --rm –p 8888:80 nginx
# открыть в браузере localhost 
# открыть в браузере localhost:8888 
docker run: параметр -p
 

15
Основные команды
$ docker run --rm -d -p 8888:80 nginx
Запускает контейнер в фоновом режиме, STDOUT приложения не 
выводится
 
docker run: параметр -d
 
16
Основные команды
$ docker run --rm -p 8888:80 nginx
• скачивает образ
• создает контейнер
• инициализирует файловую систему и монтирует read-only образ
• инициализирует сеть/мост
• запускает указанный процесс
• обрабатывает и выдает вывод приложения
 
Что делает docker при запуске образа?
 
17
Основные команды
Останавливает работу контейнера
$ docker ps 
$ docker stop 05ba9499f696
$ docker ps 
# Отсутствует запущенный контейнер с ID 05ba9499f696
# http://localhost:8888 стал недоступен
 
docker stop [container]
 
18
Основные команды
Останавливает работу контейнера
$ docker ps 
$ docker stop 05ba9499f696
$ docker ps 
# Отсутствует запущенный контейнер с ID 05ba9499f696
# http://localhost:8888 стал недоступен
 
docker stop [container]
 
19
Основные команды
Отображает список доступных локально образов
docker images
 

20
Основные команды
$ docker run --rm -it -v $(pwd):/app ruby:2.7-alpine ash
$ cd app
$ touch file.txt
$ exit
$ nano file.txt
# что-нибудь написать, попытаться сохранить
Создание файлов внутри docker
 
21
Основные команды
$ ls -l
-rw-r--r-- 1 root root ... file.txt
# исправить права конкретному файлу
$ sudo chown user file.txt
# исправить права всем файлам в директории
$ sudo chown user -R dir
Решение проблемы c правами на файлы
 
22
Dockerfile
Инструкции для подготовки образа
Пример Dockerfile
 

23
Dockerfile
Инструкции для подготовки образа
docker build . –t app_name
Сборка образа из Dockerfile
$ docker build . –t hello_world
$ docker run --rm hello_world
 

24
Docker Compose 
Docker Compose
 ,    , Инструментальное средство предназначенное для решения задач
   связанных с развёртыванием проектов
 

25
Docker Compose 
Пример приложения
 

26
Docker Compose 
docker-compose.yml
 

27
Docker Compose 
Основные команды: up
$ docker-compose up
Создает все зависимости (сеть, volumes) 
для запуска сервисов, скачивает или 
собирает образы и запускает все сервисы 
docker-compose
 

28
Docker Compose 
Основные команды: ps
$ docker-compose ps
Выведет список запущенных контейнеров в рамках проекта
 

29
Docker Compose 
Основные команды: down
$ docker-compose down
docker-compose down = docker stop + docker rm (для каждого сервиса)
Останавливает все запущенные сервисы, удаляет контейнеры, сети, вольюмы 
и образы, созданные командой up
 

30
Docker Compose 
Основные команды: build
$ docker-compose build
Собирает образы всех сервисов проекта
 

31
Docker Compose 
Основные команды: run
$ docker-compose run --rm [service] [command]
Запуск команды в контейнере. Аргумент rm по аналогии с docker 
удаляет контейнер после остановки
 

32
Docker Compose 
Основные команды: logs
$ docker-compose logs -f [service]
Просмотр логов контейнера. -f выводит логи после запуска команды до 
остановки работы logs или контейнера
 

do.bmstu.ru

# Что интегрировать в vault
- темы:
- термины:
- задачи и кейсы:
- формулы и ограничения:
- ссылки на target notes:
