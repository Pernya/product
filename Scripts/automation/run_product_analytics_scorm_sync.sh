#!/usr/bin/env bash
set -euo pipefail

VAULT_ROOT="/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан"

python3 "$VAULT_ROOT/Scripts/study/ispring_scorm_kinescope_extract.py" \
  --note-path "$VAULT_ROOT/Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/09 Capture Drafts/2026/07/material raw - дополнительные-материалы-онлайн-курс.md" \
  --cookie-file "$VAULT_ROOT/Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/_source/lectures/hse-product-analytics/_inventory/cookie_header.txt" \
  --output-dir "$VAULT_ROOT/Scripts/study/output/lecture_pipeline_pro_vault/manifests/colab_stt/product_analytics_scorm_online_course" \
  --downloads-next-quick "$HOME/Downloads/colab_next_scorm_product_analytics_batch.json" \
  "$@"
