---
title: "14 Каталог команд shell, git, curl и окружения"
kind: "resource"
module: "Языки и скриптинг"
domain: "software-engineering"
learning_stage: "advanced"
pm_value: "high"
source_pages: ""
source_docs:
  - "mstu bash_command_catalog.rst"
  - "mstu BASH_COMMANDS.md"
depends_on:
  - "12 Bash и Unix-инструменты для техпродакта"
related:
  - "63 Command Deck - Bash, Docker, kubectl, SQL"
status: "evergreen"
mastery: "understood"
date_created: 2026-04-19
tags:
  - technical-product-management
  - software-engineering
  - bash
  - resource
---

# 14 Каталог команд shell, git, curl и окружения

> [!summary]
> Это не просто список команд, а рабочий каталог по типовым ситуациям: старт среды, проверка зависимостей, запуск стека, health checks, git-операции и pre-release проверка.

## 1. Окружение и Python venv
```bash
pwd
ls -la
git status --short --branch

python3 --version
python3 -m venv .venv
source .venv/bin/activate
which python
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r docs/requirements-docs.txt
deactivate
```

Когда нужно:
- первый запуск проекта;
- локальная отладка;
- подготовка к документационному pipeline.

## 2. Проверка инструментов
```bash
command -v docker
command -v kubectl
command -v dot
command -v plantuml

dot -V
plantuml -version
```

Смысл:
- не тратить время на загадочный баг, если нужный CLI вообще не установлен.

## 3. Быстрые HTTP-проверки
```bash
curl -fsS http://localhost:8000/health
curl -fsS http://localhost:8000/readiness
curl -I http://localhost:8080
curl -I http://localhost:6875
```

Что проверяют:
- API живо;
- API готово;
- reverse proxy отвечает;
- Docmost/документация доступны.

## 4. Git-команды для аккуратной работы
```bash
git fetch --all --prune
git checkout main
git pull --ff-only

git checkout -b feature/docs-improvement
git add <files>
git commit -m "docs: improve handbook"
git push origin feature/docs-improvement

git log --oneline --decorate -n 20
git diff --stat
```

## 5. CI parity локально
```bash
python3 -m py_compile scripts/generate_docs.py scripts/publish_to_docmost.py docs/scripts/generate_code_reference.py
python3 scripts/generate_docs.py --clean --skip-html > /tmp/docs_build.log 2>&1
rg -n "WARNING" /tmp/docs_build.log
```

Это хороший пример локального preflight до PR или релиза.

## Как повторять
- раздели команды на блоки по смыслу;
- к каждой команде проговаривай: что она проверяет, где запускается, что будет считаться нормой.
