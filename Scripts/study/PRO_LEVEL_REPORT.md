# PRO-level upgrade report

## Что теперь есть

### 1. Lecture pipeline как полноценный engine
- Отдельный `lecture_pipeline_pro.py`, который можно запускать локально, импортировать в Colab или вставлять в notebook.
- Единая архитектура `PipelineConfig -> LecturePipeline -> PipelineResult`.
- Автоматический flow: inventory/discovery -> download -> extraction/transcription -> Markdown report -> JSON manifest -> JSONL audit log.
- Resume/force/dry-run режимы.
- Пер-хостовые cookies и headers.
- Ограничения по глубине discovery, числу child-ссылок и максимальному размеру скачивания.
- Безопасная распаковка ZIP с защитой от Zip Slip.
- SHA-256, размер файла, extractor, elapsed time и manifest для каждого артефакта.
- Scoring ссылок, чтобы при HTML discovery выше поднимались Kinescope, m3u8, pdf, pptx, docx, captions, Yandex Disk, iSpring и MTS Link.
- JSONL audit log для диагностики и повторяемости.

### 2. Colab notebooks
- `lecture_batch_pipeline_colab_pro.ipynb`: batch-режим для списка источников.
- `lecture_extractor_colab_pro.ipynb`: one-off режим для одного источника.
- Оба notebook самодостаточные: внутри есть полный engine code.

### 3. Flashcards generator
- `generate_term_flashcards_pro.py`.
- JSON report для CI/cron.
- Anki-compatible CSV export.
- Regex include/exclude по секциям.
- Min-total-cards guardrail.
- Сохранены dry-run/check/atomic write/stale cleanup.

### 4. Review sync
- `sync_review_status_pro.py`.
- Backup snapshots перед изменениями.
- Regex include/exclude по путям.
- Frontmatter diff mode.
- JSON report, dry-run/check, skip folders.

### 5. Tests
- `test_pro_tools.py` покрывает критичные места:
  - dedup/parse sources;
  - Zip Slip protection;
  - captions extraction;
  - escaped pipe в Markdown table;
  - review helpers;
  - локальный end-to-end pipeline на `.txt` файле;
  - report frontmatter.

## Проверки

```text
7 passed
```

Также выполнена компиляция Python-файлов и code-cells в новых notebooks.

## Рекомендуемый запуск

### Batch Colab
Откройте `lecture_batch_pipeline_colab_pro.ipynb`, заполните `SOURCES`, при необходимости `COOKIE_HEADER_BY_HOST`, затем запустите все ячейки.

### Local lecture pipeline
```bash
python lecture_pipeline_pro.py --sources-file sources.txt --output-root lecture_output --course "HSE" --domain product-analytics
```

### Flashcards
```bash
python generate_term_flashcards_pro.py --root /path/to/vault --json-report reports/flashcards.json --anki-csv exports/terms.csv
```

### Review sync
```bash
python sync_review_status_pro.py --root /path/to/vault/Технический\ продакт-менеджмент --backup-dir backups/review-sync --json-report reports/review-sync.json
```
