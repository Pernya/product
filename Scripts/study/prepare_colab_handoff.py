#!/usr/bin/env python3
"""Prepare a single user-facing folder for Colab lecture STT handoff."""
from __future__ import annotations

import json
import shutil
from pathlib import Path


VAULT_ROOT = Path(__file__).resolve().parents[2]
HANDOFF_DIR = Path.home() / "Downloads" / "LECTURE_COLAB_STT_HANDOFF"
RESULTS_DIR = HANDOFF_DIR / "put_results_here"
CURRENT_BATCH_SOURCE = Path.home() / "Downloads" / "colab_next_quick_batch.json"
NOTEBOOK_SOURCE = VAULT_ROOT / "Scripts" / "study" / "lecture_kinescope_retry_colab.ipynb"


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def main() -> int:
    HANDOFF_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    batch_target = HANDOFF_DIR / "1_upload_this_batch.json"
    notebook_target = HANDOFF_DIR / "2_open_this_notebook.ipynb"

    if not CURRENT_BATCH_SOURCE.exists():
        raise FileNotFoundError(f"Missing current Colab batch: {CURRENT_BATCH_SOURCE}")
    if not NOTEBOOK_SOURCE.exists():
        raise FileNotFoundError(f"Missing Colab notebook: {NOTEBOOK_SOURCE}")

    shutil.copy2(CURRENT_BATCH_SOURCE, batch_target)
    shutil.copy2(NOTEBOOK_SOURCE, notebook_target)

    batch = json.loads(batch_target.read_text(encoding="utf-8"))
    jobs = list(batch.get("jobs", []))
    summary_lines = [
        f"Batch: {batch.get('batch_id')}",
        f"Total duration: {batch.get('duration_minutes')} min",
        f"Jobs: {len(jobs)}",
        "",
    ]
    for index, job in enumerate(jobs, 1):
        duration = round(float(job.get("duration_minutes") or 0.0), 1)
        summary_lines.append(
            f"{index}. {job.get('job_id')} | {job.get('course_title')} | {job.get('title')} | {duration} min"
        )
    write_text(HANDOFF_DIR / "current_batch_summary.txt", "\n".join(summary_lines).rstrip() + "\n")

    readme = f"""# Lecture Colab STT Handoff

Эта папка — единая точка работы с Colab.

## Что загружать в Colab
1. Открой `2_open_this_notebook.ipynb` в Google Colab.
2. Загрузи в notebook файл `1_upload_this_batch.json`.
3. Перед запуском очисти старую очередь в Colab/Drive:
   - `/content/drive/MyDrive/lecture_stt_queue/queue.json`
   - `/content/drive/MyDrive/lecture_stt_queue/outbox/`
4. Запусти notebook сверху вниз.

## Куда класть результат
Скачай из Colab/Drive:

`/content/drive/MyDrive/lecture_stt_queue/outbox/colab_stt_results.zip`

И положи сюда:

`put_results_here/colab_stt_results.zip`

## Как импортировать в Obsidian
Дважды кликни `IMPORT_RESULT.command`.

Или выполни:

```bash
python3 "{VAULT_ROOT}/Scripts/study/lecture_colab_stt_sync.py" import --results-manifest "{RESULTS_DIR}/colab_stt_results.zip"
python3 "{VAULT_ROOT}/Scripts/study/prepare_colab_handoff.py"
```

## Текущая партия
Смотри `current_batch_summary.txt`.
"""
    write_text(HANDOFF_DIR / "README_FIRST.md", readme)

    command = f"""#!/bin/zsh
set -euo pipefail
RESULT="{RESULTS_DIR}/colab_stt_results.zip"
if [[ ! -f "$RESULT" ]]; then
  echo "Не найден результат: $RESULT"
  echo "Скачай colab_stt_results.zip из Colab и положи его в put_results_here/."
  exit 1
fi
cd "{VAULT_ROOT}"
python3 "Scripts/study/lecture_colab_stt_sync.py" import --results-manifest "$RESULT"
python3 "Scripts/study/prepare_colab_handoff.py"
echo ""
echo "Импорт завершён. Handoff-папка обновлена следующей партией."
"""
    command_path = HANDOFF_DIR / "IMPORT_RESULT.command"
    write_text(command_path, command)
    command_path.chmod(0o755)

    print(json.dumps({"handoff_dir": str(HANDOFF_DIR), "jobs_total": len(jobs)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
