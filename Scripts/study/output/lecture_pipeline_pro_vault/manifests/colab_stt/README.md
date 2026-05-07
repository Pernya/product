# Colab STT Handoff

1. Open `lecture_kinescope_retry_colab.ipynb` in Google Colab.
2. Upload one manifest from `quickstart/` first, or a larger batch from `batches/`.
3. Run all notebook cells and download `colab_stt_results.zip`.
4. Back locally, run:
   `python3 Scripts/study/lecture_colab_stt_sync.py import --results-manifest /path/to/colab_stt_results.zip`

Files in this folder:
- `colab_stt_jobs_remaining.json`: all remaining video-tail jobs.
- `colab_stt_quickstart_batches.json`: shortest-first batches for fast progress.
- `colab_stt_batches.json`: more balanced packing by batch duration.
- `colab_stt_progress_snapshot.json`: current local progress at export time.

Recommended starting point:
- `quickstart/quick-01.json`
- `quickstart/quick-02.json`
- `quickstart/quick-03.json`
