from pathlib import Path
import json
import zipfile
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lecture_pipeline_pro import (
    PipelineConfig,
    LecturePipeline,
    filter_discovered_urls,
    parse_kinescope_player_options,
    parse_sources,
    safe_extract_zip,
    extract_caption,
    render_report,
    stable_id,
)
from lecture_pipeline_batch_vault import transcript_warning
from hse_schedule_sync import is_recording_item, map_event_to_route, matches_target_dates, parse_ics_events, resolve_child_lecture_date
from generate_term_flashcards_pro import split_markdown_table_row, parse_table
from sync_review_status_pro import compute_completion_state, normalize_tags, parse_interval


def test_parse_sources_dedup_and_comments():
    assert parse_sources('''\n# nope\nhttps://a\nhttps://a\n/path/file.pdf\n''') == ['https://a', '/path/file.pdf']


def test_safe_zip_blocks_zip_slip(tmp_path: Path):
    z = tmp_path / 'bad.zip'
    with zipfile.ZipFile(z, 'w') as zf:
        zf.writestr('../evil.txt', 'evil')
        zf.writestr('ok/good.txt', 'good')
    extracted = safe_extract_zip(z, tmp_path / 'out')
    assert [p.name for p in extracted] == ['good.txt']
    assert not (tmp_path / 'evil.txt').exists()


def test_caption_extractor_removes_timing(tmp_path: Path):
    p = tmp_path / 'a.vtt'
    p.write_text('WEBVTT\n\n1\n00:00:00.000 --> 00:00:02.000\nПривет мир\n', encoding='utf-8')
    assert extract_caption(p) == 'Привет мир'


def test_markdown_table_escaped_pipe():
    row = r'| A\|B | Definition | [[Src]] |'
    assert split_markdown_table_row(row)[0] == 'A|B'
    cards = parse_table(['| Term | Definition | Source |', '| --- | --- | --- |', row])
    assert cards[0].term == 'A|B'
    assert cards[0].source_link == '[[Src]]'


def test_review_helpers():
    assert normalize_tags('#a b, c') == ['a', 'b', 'c']
    assert parse_interval('x <!--SR:!2025-01-01,7,--> y <!--SR:!2025-01-01,21,-->') == 21
    assert compute_completion_state(True, True, 21) == 'mastered'


def test_local_text_pipeline(tmp_path: Path):
    source = tmp_path / 'lecture.txt'
    source.write_text('A/B test? MDE = 5%. Домашнее задание: посчитать lift.', encoding='utf-8')
    cfg = PipelineConfig(output_root=tmp_path / 'out', whisper_model='tiny')
    result = LecturePipeline(cfg).process_source(str(source), course='Course', domain='product-analytics')
    assert result.ok
    assert result.report_path
    report = Path(result.report_path).read_text(encoding='utf-8')
    assert 'Raw Text' in report
    assert 'product-analytics' in report


def test_render_report_frontmatter():
    report = render_report('T', 'local.txt', 'MDE = 5%\nQuestion?', {'path': 'local.txt', 'extractor': 'plain'}, domain='x')
    assert 'engine_version' in report
    assert 'metrics_or_formula_lines' in report


def test_mts_link_filter_drops_shell_noise():
    urls = [
        'https://my.mts-link.ru/forms',
        'https://static.webinar.ru/new/js/main.js',
        'https://my.mts-link.ru/j/bmstu/18900251840',
        'https://disk.yandex.ru/d/yb1vQC1Ve6sXjA',
    ]
    filtered = filter_discovered_urls(urls, base_url='https://my.mts-link.ru/j/bmstu/18900251840')
    assert 'https://my.mts-link.ru/forms' not in filtered
    assert 'https://static.webinar.ru/new/js/main.js' not in filtered
    assert 'https://my.mts-link.ru/j/bmstu/18900251840' in filtered
    assert 'https://disk.yandex.ru/d/yb1vQC1Ve6sXjA' in filtered


def test_transcript_warning_renders_lines():
    block = transcript_warning('needs-stt-runtime', ['First', 'Second'])
    assert '> [!warning]' in block
    assert '> - First' in block
    assert '> - Second' in block


def test_parse_kinescope_player_options_extracts_audio():
    html = """
    <script>
    var playerOptions = {"playlist":[{"title":"Lecture 1","meta":{"duration":"120.5"},"sources":{"hls":{"q0":"https://kinescope.io/abc/master.m3u8?audio_only=1","src":"https://kinescope.io/abc/master.m3u8"}}}]};
    </script>
    """
    meta = parse_kinescope_player_options(html)
    assert meta["title"] == "Lecture 1"
    assert meta["duration_seconds"] == 120.5
    assert meta["audio_only_url"].endswith("audio_only=1")
    assert meta["stream_url"].endswith("master.m3u8")


def test_parse_ics_events_extracts_url_and_times():
    text = """BEGIN:VCALENDAR
BEGIN:VEVENT
UID:abc
DTSTART:20260507T100000Z
DTEND:20260507T113000Z
SUMMARY:Встреча «Цифровые бизнес-модели. Лекция.»
DESCRIPTION:Ссылка:\\nhttps://hse.ispringlearn.ru/app/user-portal/training/session/xyz/view
END:VEVENT
END:VCALENDAR
"""
    events = parse_ics_events(text)
    assert len(events) == 1
    assert events[0].uid == "abc"
    assert events[0].session_url.endswith("/xyz/view")
    assert events[0].summary.startswith("Встреча")


def test_map_event_to_route_matches_alias():
    config_path = Path(__file__).resolve().parent / "lecture_pipeline_batch_config.json"
    from lecture_pipeline_batch_vault import load_route_configs
    _, hse_routes, _ = load_route_configs(config_path, Path(__file__).resolve().parents[2])
    event = parse_ics_events(
        """BEGIN:VCALENDAR
BEGIN:VEVENT
UID:abc
DTSTART:20260507T100000Z
DTEND:20260507T113000Z
SUMMARY:Встреча «Цифровые бизнес-модели. Лекция.»
DESCRIPTION:https://hse.ispringlearn.ru/app/user-portal/training/session/xyz/view
END:VEVENT
END:VCALENDAR
"""
    )[0]
    route_id, status = map_event_to_route(event, hse_routes)
    assert status == "mapped"
    assert route_id == "hse-475724-digital-business-models"

    engineering_event = parse_ics_events(
        """BEGIN:VCALENDAR
BEGIN:VEVENT
UID:def
DTSTART:20260507T100000Z
DTEND:20260507T113000Z
SUMMARY:Занятие «Разработка программного обеспечения. Лекция.»
DESCRIPTION:https://hse.ispringlearn.ru/app/user-portal/training/session/abc/view
END:VEVENT
END:VCALENDAR
"""
    )[0]
    engineering_route_id, engineering_status = map_event_to_route(engineering_event, hse_routes)
    assert engineering_status == "mapped"
    assert engineering_route_id == "hse-442298-engineering"

    architecture_event = parse_ics_events(
        """BEGIN:VCALENDAR
BEGIN:VEVENT
UID:ghi
DTSTART:20260507T100000Z
DTEND:20260507T113000Z
SUMMARY:Вебинар «Совершенствование архитектуры предприятия. Лекция.»
DESCRIPTION:https://hse.ispringlearn.ru/app/user-portal/training/session/ghi/view
END:VEVENT
END:VCALENDAR
"""
    )[0]
    architecture_route_id, architecture_status = map_event_to_route(architecture_event, hse_routes)
    assert architecture_status == "mapped"
    assert architecture_route_id == "hse-enterprise-architecture-improvement"


def test_schedule_helpers_resolve_and_match_dates():
    child = {
        "title": "Лекция 02.04.2026",
        "lecture_date": "",
        "ref": "https://kinescope.io/example/master.m3u8",
        "content_type": "link",
    }
    resolved = resolve_child_lecture_date(child)
    assert resolved == "2026-04-02"
    assert is_recording_item(child)
    assert matches_target_dates(resolved, ["2026-04-01"])
    assert not matches_target_dates(resolved, ["2026-04-10"])
