#!/usr/bin/env python3
from __future__ import annotations

import argparse
import contextlib
import hashlib
import html
from html.parser import HTMLParser
from http.client import IncompleteRead
import io
import json
import logging
import os
from pathlib import Path
import re
import shutil
import ssl
import subprocess
import tempfile
import time
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from typing import Any
from urllib.parse import parse_qs, unquote, urlencode, urljoin, urlparse
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET
import zipfile

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - Python < 3.11 fallback
    import tomli as tomllib  # type: ignore


SCRIPT_DIR = Path(__file__).resolve().parent
VAULT_ROOT = Path(os.getenv("OBSIDIAN_VAULT", str(SCRIPT_DIR.parents[1]))).resolve()
QUEUE_ROOT = Path(os.getenv("AUTOMATION_QUEUE_ROOT", str(VAULT_ROOT / "automation"))).resolve()
DEFAULT_REGISTRY = SCRIPT_DIR / "lecture_sources.toml"
DEFAULT_STATE = QUEUE_ROOT / "state" / "lecture_sync_state.json"

SUPPORTED_TEXT_EXTENSIONS = {".txt", ".md", ".html", ".htm", ".srt", ".vtt"}
SUPPORTED_SLIDE_EXTENSIONS = {".pptx", ".pptm", ".ppt"}
SUPPORTED_DOCUMENT_EXTENSIONS = {".pdf", ".docx", ".doc", ".xls", ".xlsx"}
SUPPORTED_MEDIA_EXTENSIONS = {".mp3", ".mp4", ".m4a", ".wav", ".ogg", ".webm", ".mov", ".mkv"}
SUPPORTED_FILE_EXTENSIONS = (
    SUPPORTED_TEXT_EXTENSIONS
    | SUPPORTED_SLIDE_EXTENSIONS
    | SUPPORTED_DOCUMENT_EXTENSIONS
    | SUPPORTED_MEDIA_EXTENSIONS
)
PPTX_NAMESPACE = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
}
TOKEN_RE = re.compile(r"[\wА-Яа-яЁё-]{3,}", re.UNICODE)
UUID_SUFFIX_RE = re.compile(r"(?:\s*[-–—]\s*)?[0-9a-f]{8}(?:\s+[0-9a-f]{4}){3}\s+[0-9a-f]{12}$", re.IGNORECASE)
CSRF_TOKEN_RE = re.compile(r'<meta[^>]+name=["\']csrf-token["\'][^>]+content=["\']([^"\']+)', re.IGNORECASE)
URL_RE = re.compile(r"https?://[^\s\"'<>]+", re.IGNORECASE)
SCRIPT_STYLE_RE = re.compile(r"<(script|style|noscript)\b[^>]*>.*?</\1>", re.IGNORECASE | re.DOTALL)
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
DEFAULT_HTTP_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/135.0.0.0 Safari/537.36",
    "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
}
QUEUE_SCAN_FOLDERS = ("inbox", "processing", "done", "failed", "state", "results")
MAX_NESTED_DISCOVERY_LINKS = 8
MAX_REGEX_URL_SCAN_CHARS = 500_000
MAX_RAW_LINKS_PER_PAGE = 64
HTTP_RETRY_ATTEMPTS = 4
HTTP_RETRY_SLEEP_SECONDS = 1.5
SOURCE_RETRY_ATTEMPTS = 3
SOURCE_RETRY_SLEEP_SECONDS = 3.0
DOWNLOAD_RETRY_ATTEMPTS = 4
PDF_MIN_REASONABLE_BYTES = 8_192
MOODLE_MODULE_TYPES_FOR_DOWNLOAD = {"resource", "url", "folder", "page"}
CONTENT_TYPE_EXTENSION_HINTS = {
    "application/pdf": "pdf",
    "application/vnd.ms-powerpoint": "ppt",
    "application/vnd.openxmlformats-officedocument.presentationml.presentation": "pptx",
    "application/msword": "doc",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
    "application/vnd.ms-excel": "xls",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "xlsx",
    "text/plain": "txt",
    "text/html": "html",
}


@dataclass
class SourceConfig:
    source_id: str
    enabled: bool
    platform: str
    course: str
    domain_candidate: str
    raw_note_folder: Path
    source_folder: Path
    inventory_mode: str
    inventory_url: str | None
    inventory_path: Path | None
    inventory_snapshot_path: Path | None
    watch_folders: list[Path]
    include_text_patterns: list[str]
    include_url_patterns: list[str]
    exclude_text_patterns: list[str]
    exclude_url_patterns: list[str]
    integration_targets: list[str]
    tags: list[str]
    download_remote: bool
    queue_without_text: bool
    cookie_env: str | None
    headers_env: str | None
    browser_profile_dir: str | None
    chrome_root: Path | None
    cookie_snapshot_path: Path | None
    ispring_content_id: str | None
    ispring_parent_id: str | None
    notes_subdir_by_month: bool


@dataclass
class LectureItem:
    item_id: str
    title: str
    ref: str
    ref_kind: str
    lecture_date: str | None
    source_url: str | None
    artifact_path: Path | None
    discovered_at: str
    item_kind: str = "lecture"
    content_type: str | None = None


@dataclass
class MaterializeResult:
    note_path: Path
    note_created: bool
    note_updated: bool
    transcript_status: str
    has_extracted_text: bool
    artifact_path: Path | None


@dataclass(frozen=True)
class ArtifactCandidate:
    path: Path
    tokens: frozenset[str]


@dataclass
class ArtifactIndex:
    candidates: list[ArtifactCandidate]
    by_token: dict[str, list[int]]


_BROWSER_COOKIE_HEADER_CACHE: dict[tuple[str, str, str], str | None] = {}
_ARTIFACT_INDEX_CACHE: dict[str, ArtifactIndex] = {}
_QUEUE_TASK_IDS_CACHE: set[str] | None = None
_REMOTE_TEXT_CACHE: dict[tuple[str, str, tuple[tuple[str, str], ...]], str] = {}
_NESTED_LINK_CACHE: dict[tuple[str, str], list[tuple[str, str]]] = {}


class AnchorCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._current_href: str | None = None
        self._current_text: list[str] = []
        self.anchors: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "a":
            return
        attr_map = {key.lower(): value for key, value in attrs}
        href = (attr_map.get("href") or "").strip()
        if not href:
            return
        self._current_href = href
        self._current_text = []

    def handle_data(self, data: str) -> None:
        if self._current_href is None:
            return
        self._current_text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() != "a" or self._current_href is None:
            return
        text = clean_whitespace(" ".join(self._current_text))
        self.anchors.append((self._current_href, text))
        self._current_href = None
        self._current_text = []


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.chunks: list[str] = []
        self._skip_depth = 0

    def handle_data(self, data: str) -> None:
        if self._skip_depth:
            return
        if not data.strip():
            return
        self.chunks.append(data)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in {"script", "style", "noscript"}:
            self._skip_depth += 1
            return
        if tag.lower() in {"p", "div", "br", "li", "h1", "h2", "h3", "h4"}:
            self.chunks.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"script", "style", "noscript"}:
            self._skip_depth = max(0, self._skip_depth - 1)
            return
        if tag.lower() in {"p", "div", "li", "section", "article"}:
            self.chunks.append("\n")


class EmbeddedLinkCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._current_href: str | None = None
        self._current_text: list[str] = []
        self.links: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {key.lower(): value for key, value in attrs}
        tag_name = tag.lower()

        href = clean_whitespace(attr_map.get("href") or "")
        if tag_name == "a" and href:
            self._current_href = href
            self._current_text = []

        if tag_name in {"iframe", "frame", "embed", "object", "source", "video", "audio"}:
            for key in ("src", "data-src", "data-url", "poster"):
                value = clean_whitespace(attr_map.get(key) or "")
                if value:
                    self.links.append((value, ""))

        if tag_name in {"div", "section", "article", "button", "span"}:
            for key, value in attr_map.items():
                if not value:
                    continue
                normalized_key = key.lower()
                if normalized_key.startswith("data-") and ("url" in normalized_key or "href" in normalized_key or "src" in normalized_key):
                    link_value = clean_whitespace(value)
                    if link_value:
                        self.links.append((link_value, ""))

    def handle_data(self, data: str) -> None:
        if self._current_href is None:
            return
        self._current_text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() != "a" or self._current_href is None:
            return
        text = clean_whitespace(" ".join(self._current_text))
        self.links.append((self._current_href, text))
        self._current_href = None
        self._current_text = []


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def clean_whitespace(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def slugify(value: str, limit: int = 80) -> str:
    value = re.sub(r"[^\w\s-]", "", value, flags=re.UNICODE).strip().lower()
    value = re.sub(r"[-\s]+", "-", value)
    return value[:limit] or "lecture"


def safe_task_id(value: str) -> str:
    normalized = re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("._-")
    return normalized or "lecture_task"


def tokenize(value: str) -> set[str]:
    return {token.lower() for token in TOKEN_RE.findall(value)}


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def resolve_path(value: str | None) -> Path | None:
    if not value:
        return None
    candidate = Path(value).expanduser()
    if candidate.is_absolute():
        return candidate.resolve()
    return (VAULT_ROOT / candidate).resolve()


def to_vault_relative(path: Path | None) -> str:
    if path is None:
        return ""
    try:
        return path.resolve().relative_to(VAULT_ROOT).as_posix()
    except Exception:
        return str(path)


def load_registry(path: Path) -> list[SourceConfig]:
    if not path.exists():
        raise SystemExit(f"Registry file does not exist: {path}")

    data = tomllib.loads(path.read_text(encoding="utf-8"))
    items = data.get("source", [])
    if not isinstance(items, list):
        raise SystemExit("Registry must contain [[source]] entries.")

    configs: list[SourceConfig] = []
    for raw in items:
        if not isinstance(raw, dict):
            continue
        raw_note_folder = resolve_path(str(raw.get("raw_note_folder", "")).strip())
        if raw_note_folder is None:
            raise SystemExit("Each source must define raw_note_folder.")
        source_folder = resolve_path(str(raw.get("source_folder", "")).strip())
        if source_folder is None:
            source_folder = (raw_note_folder.parent / "_source" / "lectures" / str(raw.get("id", "source"))).resolve()

        inventory_path = resolve_path(str(raw.get("inventory_path", "")).strip())
        inventory_snapshot_path = resolve_path(str(raw.get("inventory_snapshot_path", "")).strip())
        if inventory_snapshot_path is None:
            inventory_snapshot_path = (source_folder / "_inventory" / f"{str(raw.get('id', 'source')).strip()}.html").resolve()
        cookie_snapshot_path = resolve_path(str(raw.get("cookie_snapshot_path", "")).strip())
        if cookie_snapshot_path is None and inventory_snapshot_path is not None:
            cookie_snapshot_path = (inventory_snapshot_path.parent / "cookie_header.txt").resolve()
        watch_folders = [path for path in (resolve_path(str(value)) for value in raw.get("watch_folders", [])) if path]
        configs.append(
            SourceConfig(
                source_id=str(raw.get("id", "")).strip(),
                enabled=bool(raw.get("enabled", False)),
                platform=str(raw.get("platform", "")).strip() or "unknown",
                course=str(raw.get("course", "")).strip() or str(raw.get("id", "")).strip(),
                domain_candidate=str(raw.get("domain_candidate", "")).strip() or raw_note_folder.parent.name,
                raw_note_folder=raw_note_folder,
                source_folder=source_folder,
                inventory_mode=str(raw.get("inventory_mode", "")).strip() or "directory_scan",
                inventory_url=str(raw.get("inventory_url", "")).strip() or None,
                inventory_path=inventory_path,
                inventory_snapshot_path=inventory_snapshot_path,
                watch_folders=watch_folders,
                include_text_patterns=[str(item) for item in raw.get("include_text_patterns", [])],
                include_url_patterns=[str(item) for item in raw.get("include_url_patterns", [])],
                exclude_text_patterns=[str(item) for item in raw.get("exclude_text_patterns", [])],
                exclude_url_patterns=[str(item) for item in raw.get("exclude_url_patterns", [])],
                integration_targets=[str(item) for item in raw.get("integration_targets", [])],
                tags=[str(item) for item in raw.get("tags", [])],
                download_remote=bool(raw.get("download_remote", False)),
                queue_without_text=bool(raw.get("queue_without_text", False)),
                cookie_env=str(raw.get("cookie_env", "")).strip() or None,
                headers_env=str(raw.get("headers_env", "")).strip() or None,
                browser_profile_dir=str(raw.get("browser_profile_dir", "")).strip() or None,
                chrome_root=resolve_path(str(raw.get("chrome_root", "")).strip()),
                cookie_snapshot_path=cookie_snapshot_path,
                ispring_content_id=str(raw.get("ispring_content_id", "")).strip() or None,
                ispring_parent_id=str(raw.get("ispring_parent_id", "")).strip() or None,
                notes_subdir_by_month=bool(raw.get("notes_subdir_by_month", True)),
            )
        )

    seen_ids: set[str] = set()
    for config in configs:
        if not config.source_id:
            raise SystemExit("Each source must define id.")
        if config.source_id in seen_ids:
            raise SystemExit(f"Duplicate source id: {config.source_id}")
        seen_ids.add(config.source_id)
    return configs


def load_state(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"version": 1, "sources": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(path: Path, state: dict[str, Any]) -> None:
    ensure_dir(path.parent)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        json.dump(state, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        temp_path = Path(handle.name)
    temp_path.replace(path)


def extract_date(value: str) -> str | None:
    def normalize_two_digit_year(year_2d: str) -> int:
        candidate = 2000 + int(year_2d)
        max_reasonable_year = datetime.now(timezone.utc).year + 1
        while candidate > max_reasonable_year:
            candidate -= 10
        return candidate

    patterns = [
        re.compile(r"\b(20\d{2})[-_.](\d{1,2})[-_.](\d{1,2})\b"),
        re.compile(r"\b(\d{1,2})[.](\d{1,2})[.](20\d{2})\b"),
        re.compile(r"\b(\d{1,2})[.](\d{1,2})[.](\d{2})\b"),
    ]
    for pattern in patterns:
        match = pattern.search(value)
        if not match:
            continue
        if pattern.pattern.startswith(r"\b(20"):
            year, month, day = match.groups()
        elif pattern.pattern.endswith(r"(20\d{2})\b"):
            day, month, year = match.groups()
        else:
            day, month, year_2d = match.groups()
            year = str(normalize_two_digit_year(year_2d))
        return f"{int(year):04d}-{int(month):02d}-{int(day):02d}"
    return None


def hash_item(source_id: str, ref: str, title: str) -> str:
    digest = hashlib.sha1(f"{source_id}|{ref}|{title}".encode("utf-8")).hexdigest()
    return f"{source_id}-{digest[:14]}"


def compile_patterns(values: list[str]) -> list[re.Pattern[str]]:
    return [re.compile(value, re.IGNORECASE) for value in values if value.strip()]


def matches_item(
    title: str,
    ref: str,
    include_text: list[re.Pattern[str]],
    include_url: list[re.Pattern[str]],
    exclude_text: list[re.Pattern[str]],
    exclude_url: list[re.Pattern[str]],
) -> bool:
    title_value = title or ""
    ref_value = ref or ""

    if include_text and not any(pattern.search(title_value) for pattern in include_text):
        if not include_url or not any(pattern.search(ref_value) for pattern in include_url):
            return False
    elif include_url and not any(pattern.search(ref_value) for pattern in include_url):
        if include_text and not any(pattern.search(title_value) for pattern in include_text):
            return False

    if any(pattern.search(title_value) for pattern in exclude_text):
        return False
    if any(pattern.search(ref_value) for pattern in exclude_url):
        return False
    return True


def persist_inventory_snapshot(source: SourceConfig, payload: str) -> None:
    if source.inventory_snapshot_path is None:
        return
    ensure_dir(source.inventory_snapshot_path.parent)
    if source.inventory_snapshot_path.exists():
        current = source.inventory_snapshot_path.read_text(encoding="utf-8", errors="replace")
        if current == payload:
            return
    source.inventory_snapshot_path.write_text(payload, encoding="utf-8")


def persist_cookie_snapshot(source: SourceConfig, cookie_header: str) -> None:
    if not source.cookie_snapshot_path or not cookie_header:
        return
    ensure_dir(source.cookie_snapshot_path.parent)
    source.cookie_snapshot_path.write_text(cookie_header, encoding="utf-8")


def load_cookie_snapshot(source: SourceConfig) -> str | None:
    if not source.cookie_snapshot_path or not source.cookie_snapshot_path.exists():
        return None
    value = source.cookie_snapshot_path.read_text(encoding="utf-8", errors="replace").strip()
    return value or None


def load_extra_headers(source: SourceConfig) -> dict[str, str]:
    if not source.headers_env:
        return {}
    raw = os.getenv(source.headers_env, "").strip()
    if not raw:
        return {}
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{source.headers_env} must contain valid JSON headers.") from exc
    if not isinstance(payload, dict):
        return {}
    return {str(key): str(value) for key, value in payload.items()}


def build_request_headers(source: SourceConfig, url: str) -> dict[str, str]:
    headers = dict(DEFAULT_HTTP_HEADERS)
    browser_cookie_header = load_browser_cookie_header(url, source)
    if browser_cookie_header:
        headers["Cookie"] = browser_cookie_header
    if source.cookie_env:
        cookie = os.getenv(source.cookie_env, "").strip()
        if cookie:
            headers["Cookie"] = cookie
    headers.update(load_extra_headers(source))
    return headers


def should_retry_http_error(exc: Exception) -> bool:
    if isinstance(exc, IncompleteRead):
        return True
    if isinstance(exc, HTTPError):
        return exc.code in {408, 425, 429, 500, 502, 503, 504}
    if isinstance(exc, URLError):
        reason = exc.reason
        if isinstance(reason, ssl.SSLError):
            return True
        return True
    return isinstance(exc, ssl.SSLError)


def urlopen_with_retries(request: Request, *, timeout: int) -> Any:
    last_error: Exception | None = None
    for attempt in range(1, HTTP_RETRY_ATTEMPTS + 1):
        try:
            return urlopen(request, timeout=timeout)
        except Exception as exc:
            last_error = exc
            if attempt >= HTTP_RETRY_ATTEMPTS or not should_retry_http_error(exc):
                raise
            time.sleep(HTTP_RETRY_SLEEP_SECONDS * attempt)
    if last_error is not None:
        raise last_error
    raise RuntimeError("urlopen_with_retries failed without an exception")


def read_response_text_with_retries(request: Request, *, timeout: int) -> str:
    last_error: Exception | None = None
    for attempt in range(1, HTTP_RETRY_ATTEMPTS + 1):
        try:
            with urlopen_with_retries(request, timeout=timeout) as response:
                charset = response.headers.get_content_charset() or "utf-8"
                return response.read().decode(charset, errors="replace")
        except Exception as exc:
            last_error = exc
            if attempt >= HTTP_RETRY_ATTEMPTS or not should_retry_http_error(exc):
                raise
            time.sleep(HTTP_RETRY_SLEEP_SECONDS * attempt)
    if last_error is not None:
        raise last_error
    raise RuntimeError("read_response_text_with_retries failed without an exception")


def read_remote_text(
    url: str,
    source: SourceConfig,
    *,
    extra_headers: dict[str, str] | None = None,
    persist_snapshot: bool = True,
) -> str:
    cache_headers = tuple(sorted((extra_headers or {}).items()))
    cache_key = (source.source_id, url, cache_headers)
    if cache_key in _REMOTE_TEXT_CACHE:
        payload = _REMOTE_TEXT_CACHE[cache_key]
        if persist_snapshot:
            persist_inventory_snapshot(source, payload)
        return payload

    headers = build_request_headers(source, url)
    if extra_headers:
        headers.update(extra_headers)
    request = Request(url, headers=headers)
    payload = read_response_text_with_retries(request, timeout=30)
    _REMOTE_TEXT_CACHE[cache_key] = payload
    if persist_snapshot:
        persist_inventory_snapshot(source, payload)
    return payload


def read_remote_json(
    url: str,
    source: SourceConfig,
    *,
    extra_headers: dict[str, str] | None = None,
    persist_snapshot: bool = False,
) -> Any:
    return json.loads(read_remote_text(url, source, extra_headers=extra_headers, persist_snapshot=persist_snapshot))


def post_form_json(
    url: str,
    source: SourceConfig,
    form_data: dict[str, Any],
    *,
    extra_headers: dict[str, str] | None = None,
) -> Any:
    headers = build_request_headers(source, url)
    if extra_headers:
        headers.update(extra_headers)
    headers.setdefault("Content-Type", "application/x-www-form-urlencoded; charset=UTF-8")
    request = Request(url, data=urlencode(form_data).encode("utf-8"), headers=headers, method="POST")
    payload = read_response_text_with_retries(request, timeout=30)
    return json.loads(payload)


def load_browser_cookie_header(url: str, source: SourceConfig) -> str | None:
    if not source.browser_profile_dir:
        return None
    try:
        import browser_cookie3  # type: ignore
    except Exception as exc:
        raise SystemExit(
            "browser_cookie3 is required for browser-backed sources. "
            "Use Scripts/automation/run_lecture_sync.sh or install browser-cookie3 in the active Python runtime."
        ) from exc

    chrome_root = source.chrome_root or (Path.home() / "Library/Application Support/Google/Chrome")
    cookie_file = chrome_root / source.browser_profile_dir / "Cookies"
    if not cookie_file.exists():
        raise SystemExit(f"{source.source_id}: cookie file does not exist: {cookie_file}")

    domain = urlparse(url).hostname or ""
    cache_key = (str(cookie_file), source.browser_profile_dir, domain)
    if cache_key in _BROWSER_COOKIE_HEADER_CACHE:
        cached_value = _BROWSER_COOKIE_HEADER_CACHE[cache_key]
        if cached_value:
            persist_cookie_snapshot(source, cached_value)
        return cached_value

    try:
        jar = browser_cookie3.chrome(cookie_file=str(cookie_file), domain_name=domain)
        parts = [f"{cookie.name}={cookie.value}" for cookie in jar if cookie.value]
        value = "; ".join(parts) if parts else None
    except Exception:
        value = load_cookie_snapshot(source)
        if value is None:
            raise

    if value:
        persist_cookie_snapshot(source, value)
    _BROWSER_COOKIE_HEADER_CACHE[cache_key] = value
    return value


def is_ispring_user_portal_source(source: SourceConfig) -> bool:
    if source.inventory_mode != "html_url" or not source.inventory_url:
        return False
    hostname = (urlparse(source.inventory_url).hostname or "").lower()
    return hostname.endswith("ispringlearn.ru")


def is_moodle_course_source(source: SourceConfig) -> bool:
    if source.inventory_mode != "html_url" or not source.inventory_url:
        return False
    parsed = urlparse(source.inventory_url)
    return parsed.path.rstrip("/").endswith("/course/view.php")


def url_origin(url: str) -> str:
    parsed = urlparse(url)
    if not parsed.scheme or not parsed.netloc:
        return ""
    return f"{parsed.scheme}://{parsed.netloc}"


def get_ispring_portal_url(source: SourceConfig) -> str:
    if not source.inventory_url:
        raise SystemExit(f"{source.source_id}: inventory_url is required for iSpring discovery.")
    origin = url_origin(source.inventory_url)
    if not origin:
        raise SystemExit(f"{source.source_id}: invalid iSpring inventory_url: {source.inventory_url}")
    return urljoin(origin, "/app/user-portal/courses")


def extract_csrf_token(html_text: str) -> str | None:
    match = CSRF_TOKEN_RE.search(html_text)
    return match.group(1) if match else None


def build_ispring_api_headers(portal_url: str, csrf_token: str) -> dict[str, str]:
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Referer": portal_url,
        "X-Requested-With": "FetchApiRequest",
        "X-Csrf-Token": csrf_token,
    }
    origin = url_origin(portal_url)
    if origin:
        headers["Origin"] = origin
    return headers


def normalize_casefold(value: str) -> str:
    return clean_whitespace(value).casefold()


def optional_text(value: Any) -> str:
    if value is None:
        return ""
    return clean_whitespace(str(value))


def score_title_match(expected_title: str, actual_title: str) -> int:
    expected = normalize_casefold(expected_title)
    actual = normalize_casefold(actual_title)
    if not expected or not actual:
        return 0
    if expected == actual:
        return 1000

    score = 0
    if expected in actual or actual in expected:
        score = 700

    expected_tokens = tokenize(expected)
    actual_tokens = tokenize(actual)
    if expected_tokens:
        overlap = expected_tokens & actual_tokens
        ratio = len(overlap) / len(expected_tokens)
        score = max(score, int(ratio * 100) + len(overlap) * 10)
    return score


def collect_ispring_cards(payload: Any) -> list[dict[str, Any]]:
    if not isinstance(payload, dict):
        return []

    cards: list[dict[str, Any]] = []
    last_viewed = payload.get("lastViewed")
    if isinstance(last_viewed, dict):
        cards.append(last_viewed)

    for key in ("required", "optional"):
        value = payload.get(key)
        if not isinstance(value, list):
            continue
        cards.extend(item for item in value if isinstance(item, dict))
    return cards


def dedupe_ispring_cards(cards: list[dict[str, Any]]) -> list[dict[str, Any]]:
    unique: dict[str, dict[str, Any]] = {}
    for card in cards:
        raw_id = clean_whitespace(str(card.get("id", "")))
        title = clean_whitespace(str(card.get("title", "")))
        if not raw_id or not title:
            continue
        existing = unique.get(raw_id)
        if existing is None or len(card) > len(existing):
            unique[raw_id] = card
    return list(unique.values())


def select_ispring_cards_for_source(source: SourceConfig, cards: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not cards:
        return []

    scored = [(score_title_match(source.course, str(card.get("title", ""))), card) for card in cards]
    best_score = max(score for score, _ in scored)
    if best_score < 60:
        return []
    return [card for score, card in scored if score == best_score]


def build_ispring_content_url(base_url: str, card: dict[str, Any]) -> str:
    raw_id = clean_whitespace(str(card.get("id", "")))
    content_type = clean_whitespace(str(card.get("contentType", "")))
    if not raw_id:
        return base_url
    if content_type == "learning_track":
        return urljoin(base_url, f"/app/user-portal/learning-track/{raw_id}")
    return urljoin(base_url, f"/content/info/{raw_id}")


def build_ispring_module_url(base_url: str, payload: dict[str, Any]) -> str:
    return urljoin(base_url, optional_text(payload.get("view_content_url", "")))


def resolve_ispring_module_ref(
    source: SourceConfig,
    base_url: str,
    course_url: str,
    csrf_token: str,
    content_payload: dict[str, Any],
) -> str:
    module_url = build_ispring_module_url(base_url, content_payload)
    content_key = optional_text(content_payload.get("key", ""))
    learning_path_id = optional_text(content_payload.get("learning_path_id", ""))
    if not content_key or not learning_path_id:
        return module_url

    view_payload = post_form_json(
        urljoin(base_url, "/view_content_item_ajax"),
        source,
        {"vc_cik": content_key, "vc_lpid": learning_path_id},
        extra_headers=build_ispring_api_headers(course_url, csrf_token),
    )
    redirect_url = optional_text(view_payload.get("redirect_url", ""))
    if redirect_url:
        return redirect_url

    view_options = view_payload.get("view_content_options")
    if isinstance(view_options, dict):
        download_url = optional_text(view_options.get("download_url", ""))
        if download_url:
            return urljoin(base_url, download_url)
        view_url = optional_text(view_options.get("view_url", ""))
        if view_url:
            return urljoin(base_url, view_url)
    return module_url


def build_ispring_module_title(section_title: str, module_title: str) -> str:
    if not section_title:
        return module_title
    if normalize_casefold(section_title) in normalize_casefold(module_title):
        return module_title
    return f"{section_title} - {module_title}"


def build_ispring_module_filter_text(section_title: str, module: dict[str, Any]) -> str:
    module_title = clean_whitespace(str(module.get("title", "")))
    module_description = clean_whitespace(str(module.get("description", "")))
    display_type = clean_whitespace(str(module.get("displayType", "")))
    module_type = clean_whitespace(str(module.get("type", "")))
    parts = [part for part in (section_title, module_title, module_description, display_type, module_type) if part]
    base_value = clean_whitespace(" ".join(parts))
    normalized = normalize_casefold(base_value)

    aliases: list[str] = []
    if "лекци" in normalized:
        aliases.append("лекция")
    if "семинар" in normalized:
        aliases.append("семинар")
    if "запис" in normalized or "record" in normalized:
        aliases.append("запись")
    if "webinar" in normalized or "вебинар" in normalized:
        aliases.append("webinar")
    if "презентац" in normalized:
        aliases.append("презентация")
    if "материал" in normalized:
        aliases.append("материал")
    if "задан" in normalized:
        aliases.append("задание")
    if "описан" in normalized:
        aliases.append("описание")
    return clean_whitespace(" ".join([base_value, *aliases]))


def collect_ispring_section_modules(payload: Any) -> list[tuple[str, dict[str, Any]]]:
    if not isinstance(payload, dict):
        return []
    data = payload.get("data")
    if not isinstance(data, dict):
        return []

    results: list[tuple[str, dict[str, Any]]] = []
    sections = data.get("sections")
    if not isinstance(sections, list):
        return results

    def walk_modules(section_title: str, values: list[Any]) -> None:
        for module in values:
            if not isinstance(module, dict):
                continue
            results.append((section_title, module))
            for child_key in ("modules", "items", "children"):
                nested = module.get(child_key)
                if isinstance(nested, list):
                    walk_modules(section_title, nested)

    for section in sections:
        if not isinstance(section, dict):
            continue
        section_title = clean_whitespace(str(section.get("title", "")))
        modules = section.get("modules")
        if not isinstance(modules, list):
            continue
        walk_modules(section_title, modules)
    return results


def normalize_moodle_section_title(title: str) -> str:
    value = clean_whitespace(title)
    value = re.sub(r"\s+\d{3,}$", "", value)
    return clean_whitespace(value)


def build_moodle_module_title(section_title: str, module_title: str) -> str:
    section = normalize_moodle_section_title(section_title)
    module = clean_whitespace(module_title)
    if not section:
        return module
    normalized_section = normalize_casefold(section)
    normalized_module = normalize_casefold(module)
    if normalized_section in normalized_module:
        return module
    if "вебинар" in normalized_section and "вебинар" in normalized_module:
        return module
    return f"{section} - {module}"


def moodle_module_type_from_ref(ref: str) -> str | None:
    match = re.search(r"/mod/([^/]+)/view[.]php$", urlparse(ref).path.lower())
    return match.group(1) if match else None


def is_moodle_module_ref(ref: str) -> bool:
    return moodle_module_type_from_ref(ref) is not None


def moodle_item_kind(module_type: str | None, title: str) -> str:
    normalized = normalize_casefold(title)
    if module_type in {"mtslink", "webinar"}:
        return "lecture"
    if any(token in normalized for token in ("вебинар", "лекци", "семинар", "запись")):
        return "lecture"
    return "material"


def inventory_dir_for_source(source: SourceConfig) -> Path:
    if source.inventory_snapshot_path is not None:
        return source.inventory_snapshot_path.parent
    return source.source_folder / "_inventory"


def persist_moodle_section_snapshot(source: SourceConfig, section_id: str, payload: str) -> None:
    target = inventory_dir_for_source(source) / "sections" / f"section-{slugify(section_id, limit=32)}.html"
    ensure_dir(target.parent)
    if target.exists() and target.read_text(encoding="utf-8", errors="replace") == payload:
        return
    target.write_text(payload, encoding="utf-8")


def extract_moodle_course_id(course_url: str) -> str:
    parsed = urlparse(course_url)
    return (parse_qs(parsed.query).get("id") or [""])[0]


def extract_moodle_section_links(course_html: str, course_url: str) -> list[tuple[str, str, str]]:
    course_id = extract_moodle_course_id(course_url)
    course_origin = url_origin(course_url)
    collector = AnchorCollector()
    collector.feed(course_html)
    sections: dict[str, tuple[str, str, str]] = {}

    for href, text in collector.anchors:
        resolved = urljoin(course_url, href).split("#", 1)[0]
        parsed = urlparse(resolved)
        if url_origin(resolved) != course_origin:
            continue
        if not parsed.path.rstrip("/").endswith("/course/view.php"):
            continue
        query = parse_qs(parsed.query)
        if course_id and (query.get("id") or [""])[0] != course_id:
            continue
        section_id = (query.get("section") or [""])[0]
        if not section_id:
            continue
        title = normalize_moodle_section_title(text) or f"section {section_id}"
        sections[section_id] = (section_id, title, resolved)

    def section_sort_key(entry: tuple[str, str, str]) -> tuple[int, str]:
        section_id = entry[0]
        return (int(section_id), section_id) if section_id.isdigit() else (9999, section_id)

    return sorted(sections.values(), key=section_sort_key)


def extract_moodle_module_links(section_html: str, section_url: str, section_title: str) -> list[LectureItem]:
    collector = AnchorCollector()
    collector.feed(section_html)
    discovered_at = utc_now()
    modules: dict[str, LectureItem] = {}

    for href, text in collector.anchors:
        resolved = urljoin(section_url, href).split("#", 1)[0]
        module_type = moodle_module_type_from_ref(resolved)
        if not module_type:
            continue
        title = build_moodle_module_title(section_title, text or guess_title_from_ref(resolved))
        if not title:
            continue
        modules[resolved] = LectureItem(
            item_id=hash_item("moodle", resolved, title),
            title=title,
            ref=resolved,
            ref_kind="url",
            lecture_date=extract_date(f"{title} {resolved}"),
            source_url=resolved,
            artifact_path=None,
            discovered_at=discovered_at,
            item_kind=moodle_item_kind(module_type, title),
            content_type=module_type,
        )
    return sorted(modules.values(), key=lambda item: (item.lecture_date or "9999-99-99", item.title.lower()))


def discover_from_moodle_course(source: SourceConfig) -> list[LectureItem]:
    if not source.inventory_url:
        return []

    course_url = source.inventory_url
    course_html = read_remote_text(course_url, source)
    include_text = compile_patterns(source.include_text_patterns)
    include_url = compile_patterns(source.include_url_patterns)
    exclude_text = compile_patterns(source.exclude_text_patterns)
    exclude_url = compile_patterns(source.exclude_url_patterns)

    section_payloads: list[tuple[str, str, str, str]] = [("0", source.course, course_url, course_html)]
    for section_id, section_title, section_url in extract_moodle_section_links(course_html, course_url):
        try:
            section_html = read_remote_text(section_url, source, persist_snapshot=False)
        except Exception:
            continue
        persist_moodle_section_snapshot(source, section_id, section_html)
        section_payloads.append((section_id, section_title, section_url, section_html))

    items: list[LectureItem] = []
    for _, section_title, section_url, section_html in section_payloads:
        for item in extract_moodle_module_links(section_html, section_url, section_title):
            title_for_filters = clean_whitespace(f"{section_title} {item.title} {item.content_type or ''}")
            if not matches_item(title_for_filters, item.ref, include_text, include_url, exclude_text, exclude_url):
                continue
            items.append(
                replace(
                    item,
                    item_id=hash_item(source.source_id, item.ref, item.title),
                    source_url=item.source_url or section_url,
                )
            )
    return dedupe_lecture_items(items)


def is_probable_html_ref(ref: str) -> bool:
    parsed = urlparse(ref)
    suffix = Path(parsed.path).suffix.lower()
    if suffix in {"", ".html", ".htm", ".php", ".aspx", ".jsp"}:
        return True
    path = parsed.path.lower()
    return "/content/info/" in path or "/app/user-portal/learning-track/" in path


def is_media_platform_ref(ref: str) -> bool:
    host = (urlparse(ref).hostname or "").lower()
    return any(token in host for token in ("kinescope", "mts-link", "webinar", "zoom"))


def is_useful_nested_ref(ref: str) -> bool:
    parsed = urlparse(ref)
    if parsed.scheme and parsed.scheme not in {"http", "https"}:
        return False
    path = parsed.path.lower()
    suffix = Path(path).suffix.lower()
    if not path and not parsed.netloc:
        return False
    if suffix in {".js", ".mjs", ".css", ".map", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico", ".woff", ".woff2", ".ttf", ".eot"}:
        return False
    if any(
        token in path
        for token in (
            "/oembed",
            "/logout",
            "/profile",
            "/user-portal",
            "/settings",
            "/calendar",
            "/grade",
            "/forum",
            "/api/",
            "/app/assets/",
            "/conn/",
            "/emoji-translations/",
            "/lng/",
        )
    ):
        return False
    if is_downloadable_url(ref) or is_media_platform_ref(ref):
        return True
    if any(token in path for token in ("/content/", "/proxy/", "/support/", "/record")):
        return True
    return is_probable_html_ref(ref)


def extract_links_from_html(payload: str, base_url: str | None) -> list[tuple[str, str]]:
    collector = EmbeddedLinkCollector()
    collector.feed(payload)
    discovered: list[tuple[str, str]] = []
    seen: set[str] = set()
    payload_for_regex = HTML_COMMENT_RE.sub(" ", SCRIPT_STYLE_RE.sub(" ", payload))

    def add_link(raw_ref: str, raw_title: str, *, from_regex: bool = False) -> None:
        ref = clean_whitespace(raw_ref)
        if not ref:
            return
        resolved = urljoin(base_url, ref) if base_url else ref
        resolved = resolved.split("#", 1)[0].rstrip(".,);")
        if not resolved or resolved in seen:
            return
        if not is_useful_nested_ref(resolved):
            return
        if from_regex and not (is_downloadable_url(resolved) or is_media_platform_ref(resolved) or "/content/info/" in urlparse(resolved).path.lower()):
            return
        seen.add(resolved)
        discovered.append((resolved, clean_whitespace(raw_title)))

    for href, text in collector.links[:MAX_RAW_LINKS_PER_PAGE]:
        add_link(href, text)

    for match in URL_RE.findall(payload_for_regex[:MAX_REGEX_URL_SCAN_CHARS]):
        add_link(match, "", from_regex=True)
    return discovered


def is_wrapper_noise_title(title: str) -> bool:
    normalized = normalize_casefold(title)
    return normalized in {"untitled lecture", "oembed", "player", "embed"} or normalized.endswith(" - oembed")


def nested_link_priority(title: str, ref: str, include_text: list[re.Pattern[str]], include_url: list[re.Pattern[str]]) -> tuple[int, int, int]:
    title_value = clean_whitespace(title)
    matches_text = int(any(pattern.search(title_value) for pattern in include_text)) if include_text else 0
    matches_url = int(any(pattern.search(ref) for pattern in include_url)) if include_url else 0
    downloadable = int(is_downloadable_url(ref) or is_media_platform_ref(ref))
    return (downloadable, matches_text, matches_url)


def canonicalize_item_title(title: str) -> str:
    value = clean_whitespace(title)
    value = UUID_SUFFIX_RE.sub("", value)
    return clean_whitespace(value)


def dedupe_lecture_items(items: list[LectureItem]) -> list[LectureItem]:
    unique: dict[tuple[str, str, str, str], LectureItem] = {}
    for item in items:
        dedupe_key = (
            canonicalize_item_title(item.title).casefold(),
            item.lecture_date or "",
            item.item_kind,
            (item.source_url or "").casefold(),
        )
        existing = unique.get(dedupe_key)
        if existing is None:
            unique[dedupe_key] = item
            continue
        existing_has_date = bool(existing.lecture_date)
        candidate_has_date = bool(item.lecture_date)
        if candidate_has_date and not existing_has_date:
            unique[dedupe_key] = item
            continue
        existing_canonical = canonicalize_item_title(existing.title)
        item_canonical = canonicalize_item_title(item.title)
        if item_canonical != existing_canonical and len(item_canonical) > len(existing_canonical):
            unique[dedupe_key] = item
            continue
        existing_ref_score = int(is_downloadable_url(existing.ref) or is_media_platform_ref(existing.ref))
        item_ref_score = int(is_downloadable_url(item.ref) or is_media_platform_ref(item.ref))
        if item_ref_score > existing_ref_score:
            unique[dedupe_key] = item
            continue
        if len(item.title) < len(existing.title):
            unique[dedupe_key] = item
    return sorted(unique.values(), key=lambda item: (item.lecture_date or "9999-99-99", item.title.lower()))


def discover_nested_items_from_ref(
    source: SourceConfig,
    parent_item: LectureItem,
    ref: str,
    *,
    include_text: list[re.Pattern[str]],
    include_url: list[re.Pattern[str]],
    exclude_text: list[re.Pattern[str]],
    exclude_url: list[re.Pattern[str]],
    depth: int = 1,
    visited: set[str] | None = None,
) -> list[LectureItem]:
    if depth < 0:
        return []
    if visited is None:
        visited = set()
    if ref in visited:
        return []
    visited.add(ref)

    parsed = urlparse(ref)
    if parsed.scheme not in {"http", "https"}:
        return []
    if is_media_platform_ref(ref):
        return []

    parent_origin = url_origin(parent_item.source_url or ref)
    current_origin = url_origin(ref)
    if parent_origin and current_origin and parent_origin != current_origin and not is_media_platform_ref(ref):
        return []
    if not is_probable_html_ref(ref):
        return []

    cache_key = (source.source_id, ref)
    if cache_key in _NESTED_LINK_CACHE:
        raw_links = _NESTED_LINK_CACHE[cache_key]
    else:
        try:
            payload = read_remote_text(ref, source, persist_snapshot=False)
        except Exception:
            return []
        raw_links = extract_links_from_html(payload, ref)
        _NESTED_LINK_CACHE[cache_key] = raw_links

    discovered_at = utc_now()
    items: list[LectureItem] = []
    ranked_links = sorted(
        raw_links,
        key=lambda pair: nested_link_priority(pair[1], pair[0], include_text, include_url),
        reverse=True,
    )
    for child_ref, child_text in ranked_links[:MAX_NESTED_DISCOVERY_LINKS]:
        if child_ref == ref:
            continue
        title = child_text or guess_title_from_ref(child_ref)
        if is_wrapper_noise_title(title):
            continue
        derived_title = build_ispring_module_title(parent_item.title, title)
        if is_wrapper_noise_title(derived_title):
            continue
        if not matches_item(derived_title, child_ref, include_text, include_url, exclude_text, exclude_url):
            if not is_downloadable_url(child_ref) and not is_media_platform_ref(child_ref):
                continue
        lecture_date = extract_date(f"{derived_title} {child_ref}") or parent_item.lecture_date
        content_type = Path(urlparse(child_ref).path).suffix.lower().lstrip(".") or None
        child_item = LectureItem(
            item_id=hash_item(source.source_id, child_ref, derived_title),
            title=derived_title,
            ref=child_ref,
            ref_kind="url",
            lecture_date=lecture_date,
            source_url=parent_item.source_url or ref,
            artifact_path=None,
            discovered_at=discovered_at,
            item_kind="material",
            content_type=content_type,
        )
        items.append(child_item)
        if (
            depth > 0
            and is_probable_html_ref(child_ref)
            and current_origin == url_origin(child_ref)
            and "/user-portal/" not in urlparse(child_ref).path.lower()
        ):
            items.extend(
                discover_nested_items_from_ref(
                    source,
                    child_item,
                    child_ref,
                    include_text=include_text,
                    include_url=include_url,
                    exclude_text=exclude_text,
                    exclude_url=exclude_url,
                    depth=depth - 1,
                    visited=visited,
                )
            )
    return items


def discover_ispring_learning_path_modules(
    source: SourceConfig,
    base_url: str,
    course_url: str,
    course_card: dict[str, Any],
    csrf_token: str,
) -> list[LectureItem]:
    course_id = clean_whitespace(str(course_card.get("id", "")))
    if not course_id:
        return []

    api_headers = build_ispring_api_headers(course_url, csrf_token)
    structure_payload = read_remote_json(
        urljoin(base_url, f"/content/info/{course_id}/get_learning_path_structure"),
        source,
        extra_headers=api_headers,
    )
    include_text = compile_patterns(source.include_text_patterns)
    include_url = compile_patterns(source.include_url_patterns)
    exclude_text = compile_patterns(source.exclude_text_patterns)
    exclude_url = compile_patterns(source.exclude_url_patterns)

    items: list[LectureItem] = []
    discovered_at = utc_now()
    for section_title, module in collect_ispring_section_modules(structure_payload):
        if bool(module.get("disabled", False)):
            continue
        module_id = clean_whitespace(str(module.get("id", "")))
        module_title = clean_whitespace(str(module.get("title", "")))
        module_description = clean_whitespace(str(module.get("description", "")))
        if not module_id or not module_title:
            continue

        title_for_filters = build_ispring_module_filter_text(section_title, module)
        synthetic_ref = f"{course_url}#{module_id}"
        if not matches_item(title_for_filters or module_title, synthetic_ref, include_text, include_url, exclude_text, exclude_url):
            continue

        content_payload = post_form_json(
            urljoin(base_url, "/content/get_info"),
            source,
            {"item_id": module_id, "learning_path_id": course_id},
            extra_headers=api_headers,
        )
        view_url = resolve_ispring_module_ref(source, base_url, course_url, csrf_token, content_payload)
        item_title = build_ispring_module_title(section_title, module_title)
        content_type = clean_whitespace(str(module.get("type", "") or content_payload.get("type", ""))) or None
        lecture_date = extract_date(f"{module_title} {module_description}")
        items.append(
            LectureItem(
                item_id=hash_item(source.source_id, module_id or view_url, item_title),
                title=item_title,
                ref=view_url or synthetic_ref,
                ref_kind="url",
                lecture_date=lecture_date,
                source_url=course_url,
                artifact_path=None,
                discovered_at=discovered_at,
                item_kind="material",
                content_type=content_type,
            )
        )
        if view_url and not is_media_platform_ref(view_url):
            items.extend(
                discover_nested_items_from_ref(
                    source,
                    items[-1],
                    view_url,
                    include_text=include_text,
                    include_url=include_url,
                    exclude_text=exclude_text,
                    exclude_url=exclude_url,
                    depth=0,
                )
            )
    return dedupe_lecture_items(items)


def discover_from_ispring_user_portal(source: SourceConfig) -> list[LectureItem]:
    portal_url = get_ispring_portal_url(source)
    portal_html = read_remote_text(portal_url, source)
    csrf_token = extract_csrf_token(portal_html)
    if not csrf_token:
        raise SystemExit(f"{source.source_id}: csrf-token not found in iSpring portal HTML.")

    base_url = url_origin(portal_url)
    api_headers = build_ispring_api_headers(portal_url, csrf_token)
    active_payload = read_remote_json(urljoin(base_url, "/api/user_portal/courses"), source, extra_headers=api_headers)
    completed_payload = read_remote_json(
        urljoin(base_url, "/api/user_portal/courses/completed"),
        source,
        extra_headers=api_headers,
    )
    cards = dedupe_ispring_cards(collect_ispring_cards(active_payload) + collect_ispring_cards(completed_payload))
    selected_cards = select_ispring_cards_for_source(source, cards)
    discovered_at = utc_now()

    items: list[LectureItem] = []
    for card in selected_cards:
        title = clean_whitespace(str(card.get("title", "")))
        content_url = build_ispring_content_url(base_url, card)
        content_type = clean_whitespace(str(card.get("contentType", ""))) or None
        if content_type == "learning_path":
            child_items = discover_ispring_learning_path_modules(source, base_url, content_url, card, csrf_token)
            if child_items:
                items.extend(child_items)
                continue
        item_kind = "learning-track" if content_type == "learning_track" else "course"
        items.append(
            LectureItem(
                item_id=hash_item(source.source_id, clean_whitespace(str(card.get("id", ""))) or content_url, title),
                title=title,
                ref=content_url,
                ref_kind="url",
                lecture_date=None,
                source_url=content_url,
                artifact_path=None,
                discovered_at=discovered_at,
                item_kind=item_kind,
                content_type=content_type,
            )
        )
    return sorted(items, key=lambda item: item.title.lower())


def parse_ispring_content_id_from_url(url: str | None) -> str | None:
    if not url:
        return None
    match = re.search(r"/content/info/([^/?#]+)", urlparse(url).path)
    return match.group(1) if match else None


def discover_from_ispring_learning_path_id(source: SourceConfig) -> list[LectureItem]:
    content_id = source.ispring_content_id or parse_ispring_content_id_from_url(source.inventory_url)
    if not content_id:
        raise SystemExit(f"{source.source_id}: ispring_content_id is required for ispring_learning_path mode.")

    portal_url = source.inventory_url or get_ispring_portal_url(source)
    if "/app/user-portal/" not in portal_url:
        portal_url = get_ispring_portal_url(source)
    portal_html = read_remote_text(portal_url, source)
    csrf_token = extract_csrf_token(portal_html)
    if not csrf_token:
        raise SystemExit(f"{source.source_id}: csrf-token not found in iSpring portal HTML.")

    base_url = url_origin(portal_url)
    course_path = f"/content/info/{content_id}"
    if source.ispring_parent_id:
        course_path = f"{course_path}/from/{source.ispring_parent_id}"
    course_url = urljoin(base_url, course_path)
    course_card = {
        "id": content_id,
        "title": source.course,
        "contentType": "learning_path",
    }
    return discover_ispring_learning_path_modules(source, base_url, course_url, course_card, csrf_token)


def discover_from_html(source: SourceConfig, html_text: str, base_url: str | None) -> list[LectureItem]:
    discovered_links = extract_links_from_html(html_text, base_url)
    include_text = compile_patterns(source.include_text_patterns)
    include_url = compile_patterns(source.include_url_patterns)
    exclude_text = compile_patterns(source.exclude_text_patterns)
    exclude_url = compile_patterns(source.exclude_url_patterns)

    items: dict[str, LectureItem] = {}
    discovered_at = utc_now()
    for resolved, text in discovered_links:
        title = text or guess_title_from_ref(resolved)
        if not matches_item(title, resolved, include_text, include_url, exclude_text, exclude_url):
            continue
        lecture_date = extract_date(f"{title} {resolved}")
        item = LectureItem(
            item_id=hash_item(source.source_id, resolved, title),
            title=title,
            ref=resolved,
            ref_kind="url",
            lecture_date=lecture_date,
            source_url=resolved if resolved.startswith("http") else base_url,
            artifact_path=None,
            discovered_at=discovered_at,
        )
        items[item.item_id] = item
    return sorted(items.values(), key=lambda item: item.title.lower())


def guess_title_from_ref(ref: str) -> str:
    parsed = urlparse(ref)
    last = parsed.path.rstrip("/").split("/")[-1]
    last = re.sub(r"[-_]+", " ", last)
    last = re.sub(r"\.[A-Za-z0-9]{2,5}$", "", last)
    return clean_whitespace(last) or "Untitled lecture"


def discover_from_directory(source: SourceConfig) -> list[LectureItem]:
    items: list[LectureItem] = []
    discovered_at = utc_now()
    roots = source.watch_folders or [source.source_folder]
    seen: set[Path] = set()
    for root in roots:
        if not root.exists():
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            if path.suffix.lower() not in SUPPORTED_FILE_EXTENSIONS:
                continue
            resolved = path.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)
            title = re.sub(r"[_-]+", " ", path.stem)
            items.append(
                LectureItem(
                    item_id=hash_item(source.source_id, str(resolved), title),
                    title=clean_whitespace(title),
                    ref=str(resolved),
                    ref_kind="file",
                    lecture_date=extract_date(path.name),
                    source_url=None,
                    artifact_path=resolved,
                    discovered_at=discovered_at,
                )
            )
    return items


def discover_from_json_manifest(source: SourceConfig, payload: str, base_url: str | None) -> list[LectureItem]:
    raw = json.loads(payload)
    items: list[LectureItem] = []
    discovered_at = utc_now()
    if not isinstance(raw, list):
        return items
    for entry in raw:
        if not isinstance(entry, dict):
            continue
        title = clean_whitespace(str(entry.get("title", "")))
        ref = clean_whitespace(str(entry.get("url", "") or entry.get("path", "")))
        if not title and not ref:
            continue
        if not title:
            title = guess_title_from_ref(ref)
        resolved_ref = urljoin(base_url, ref) if base_url and ref.startswith("/") else ref
        artifact_path = resolve_path(str(entry.get("artifact_path", "")).strip())
        lecture_date = str(entry.get("date", "")).strip() or extract_date(f"{title} {resolved_ref}")
        ref_kind = "url" if resolved_ref.startswith("http") else "file"
        items.append(
            LectureItem(
                item_id=hash_item(source.source_id, resolved_ref or title, title),
                title=title,
                ref=resolved_ref or title,
                ref_kind=ref_kind,
                lecture_date=lecture_date or None,
                source_url=resolved_ref if resolved_ref.startswith("http") else base_url,
                artifact_path=artifact_path,
                discovered_at=discovered_at,
            )
        )
    return items


def discover_items(source: SourceConfig) -> list[LectureItem]:
    mode = source.inventory_mode
    if mode == "directory_scan":
        return discover_from_directory(source)
    if mode == "html_url":
        if not source.inventory_url:
            return []
        if is_ispring_user_portal_source(source):
            return discover_from_ispring_user_portal(source)
        if is_moodle_course_source(source):
            return discover_from_moodle_course(source)
        html_text = read_remote_text(source.inventory_url, source)
        return discover_from_html(source, html_text, source.inventory_url)
    if mode == "ispring_learning_path":
        return discover_from_ispring_learning_path_id(source)
    if mode == "local_html":
        if not source.inventory_path or not source.inventory_path.exists():
            return []
        html_text = source.inventory_path.read_text(encoding="utf-8", errors="replace")
        base_url = source.inventory_url or None
        return discover_from_html(source, html_text, base_url)
    if mode == "json_manifest":
        if source.inventory_url:
            payload = read_remote_text(source.inventory_url, source)
            return discover_from_json_manifest(source, payload, source.inventory_url)
        if source.inventory_path and source.inventory_path.exists():
            payload = source.inventory_path.read_text(encoding="utf-8", errors="replace")
            return discover_from_json_manifest(source, payload, None)
        return []
    raise SystemExit(f"Unsupported inventory mode: {mode}")


def build_artifact_index(source: SourceConfig) -> ArtifactIndex:
    cached = _ARTIFACT_INDEX_CACHE.get(source.source_id)
    if cached is not None:
        return cached

    roots = source.watch_folders or [source.source_folder]
    candidates: list[ArtifactCandidate] = []
    by_token: dict[str, list[int]] = {}
    seen: set[Path] = set()
    for root in roots:
        if not root.exists():
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in SUPPORTED_FILE_EXTENSIONS:
                continue
            resolved = path.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)
            candidate = ArtifactCandidate(
                path=resolved,
                tokens=frozenset(tokenize(path.stem) | tokenize(path.name)),
            )
            index = len(candidates)
            candidates.append(candidate)
            for token in candidate.tokens:
                by_token.setdefault(token, []).append(index)

    artifact_index = ArtifactIndex(candidates=candidates, by_token=by_token)
    _ARTIFACT_INDEX_CACHE[source.source_id] = artifact_index
    return artifact_index


def find_candidate_artifact(source: SourceConfig, item: LectureItem) -> Path | None:
    if item.artifact_path and item.artifact_path.exists():
        return item.artifact_path.resolve()

    if item.ref_kind == "url" and source.download_remote:
        if is_downloadable_url(item.ref):
            return download_remote_artifact(source, item)
        try:
            resolved = resolve_remote_artifact_ref(source, item)
        except Exception:
            resolved = None
        if resolved is not None:
            resolved_ref, content_type_hint = resolved
            download_item = replace(item, ref=resolved_ref, content_type=content_type_hint or item.content_type)
            return download_remote_artifact(source, download_item)

    if not source.watch_folders:
        return None

    item_tokens = tokenize(item.title) | tokenize(item.ref)
    if item.lecture_date:
        item_tokens |= tokenize(item.lecture_date)
    artifact_index = build_artifact_index(source)
    if not artifact_index.candidates:
        return None

    candidate_indexes: set[int] = set()
    for token in item_tokens:
        candidate_indexes.update(artifact_index.by_token.get(token, []))
    if not candidate_indexes:
        candidate_indexes = set(range(len(artifact_index.candidates)))

    best_score = 0
    best_path: Path | None = None
    for index in candidate_indexes:
        candidate = artifact_index.candidates[index]
        score = len(item_tokens & candidate.tokens)
        if item.lecture_date and item.lecture_date in candidate.path.name:
            score += 3
        if score > best_score:
            best_score = score
            best_path = candidate.path
    if best_score >= 2:
        return best_path
    return None


def is_downloadable_url(url: str) -> bool:
    suffix = Path(urlparse(url).path).suffix.lower()
    return suffix in SUPPORTED_FILE_EXTENSIONS


def content_type_extension_hint(content_type: str) -> str | None:
    normalized = content_type.split(";", 1)[0].strip().lower()
    if not normalized:
        return None
    return CONTENT_TYPE_EXTENSION_HINTS.get(normalized)


def is_probable_download_response(url: str, content_type: str, content_disposition: str) -> bool:
    if is_downloadable_url(url):
        return True
    if "filename=" in content_disposition.lower():
        return True
    hint = content_type_extension_hint(content_type)
    return bool(hint and hint != "html")


def extract_downloadable_link_from_html(payload: str, base_url: str) -> str | None:
    links = extract_links_from_html(payload, base_url)
    candidates: list[str] = []
    for ref, _ in links:
        parsed_path = urlparse(ref).path.lower()
        if is_downloadable_url(ref) or "/pluginfile.php/" in parsed_path:
            candidates.append(ref)
    return candidates[0] if candidates else None


def resolve_remote_artifact_ref(source: SourceConfig, item: LectureItem) -> tuple[str, str | None] | None:
    module_type = item.content_type or moodle_module_type_from_ref(item.ref)
    if not is_moodle_module_ref(item.ref) or module_type not in MOODLE_MODULE_TYPES_FOR_DOWNLOAD:
        return None

    request = Request(item.ref, headers=build_request_headers(source, item.ref))
    with urlopen_with_retries(request, timeout=45) as response:
        final_url = response.geturl()
        content_type = response.headers.get("Content-Type", "")
        content_disposition = response.headers.get("Content-Disposition", "")
        hint = content_type_extension_hint(content_type)
        if is_probable_download_response(final_url, content_type, content_disposition):
            return (final_url, hint)

        charset = response.headers.get_content_charset() or "utf-8"
        payload = response.read(MAX_REGEX_URL_SCAN_CHARS).decode(charset, errors="replace")
        nested_download = extract_downloadable_link_from_html(payload, final_url)
        if nested_download:
            nested_hint = Path(urlparse(nested_download).path).suffix.lower().lstrip(".") or hint
            return (nested_download, nested_hint)
    return None


def remote_filename_for_item(item: LectureItem) -> str:
    raw_name = unquote(Path(urlparse(item.ref).path).name)
    raw_suffix = Path(raw_name).suffix.lower()
    suffix = raw_suffix if raw_suffix in SUPPORTED_FILE_EXTENSIONS else ""
    if not suffix:
        suffix_map = {
            "pdf": ".pdf",
            "doc": ".doc",
            "docx": ".docx",
            "xls": ".xls",
            "xlsx": ".xlsx",
            "ppt": ".ppt",
            "pptm": ".pptm",
            "pptx": ".pptx",
            "resource": ".bin",
            "presentation": ".html",
            "link": ".html",
        }
        suffix = suffix_map.get((item.content_type or "").lower(), ".bin")

    stem_source = Path(raw_name).stem if raw_suffix in SUPPORTED_FILE_EXTENSIONS else item.title
    stem_source = stem_source or item.title or "artifact"
    stem = slugify(stem_source, limit=96)
    return f"{stem}{suffix}"


def download_remote_artifact(source: SourceConfig, item: LectureItem) -> Path | None:
    target_dir = stage_dir(source, item)
    ensure_dir(target_dir)
    filename = remote_filename_for_item(item)
    target = target_dir / filename
    if target.exists():
        if target.suffix.lower() == ".pdf" and not is_complete_pdf(target):
            refreshed = redownload_remote_artifact(source, item, target)
            if refreshed is not None:
                return refreshed
        return target

    refreshed = redownload_remote_artifact(source, item, target)
    return refreshed or target


def redownload_remote_artifact(source: SourceConfig, item: LectureItem, target: Path) -> Path | None:
    last_error: Exception | None = None
    for attempt in range(1, DOWNLOAD_RETRY_ATTEMPTS + 1):
        tmp_target = target.with_suffix(target.suffix + f".download-{attempt}.tmp")
        tmp_target.unlink(missing_ok=True)
        try:
            request = Request(item.ref, headers=build_request_headers(source, item.ref))
            with urlopen_with_retries(request, timeout=90) as response, tmp_target.open("wb") as handle:
                shutil.copyfileobj(response, handle)
            if target.suffix.lower() == ".pdf" and not is_complete_pdf(tmp_target):
                tmp_target.unlink(missing_ok=True)
                time.sleep(HTTP_RETRY_SLEEP_SECONDS * attempt)
                continue
            tmp_target.replace(target)
            return target
        except Exception as exc:
            last_error = exc
            tmp_target.unlink(missing_ok=True)
            time.sleep(HTTP_RETRY_SLEEP_SECONDS * attempt)
    if last_error is not None and not target.exists():
        raise last_error
    return target if target.exists() else None


def stage_dir(source: SourceConfig, item: LectureItem) -> Path:
    date_value = item.lecture_date or utc_now()[:10]
    year, month, *_ = date_value.split("-")
    return source.source_folder / year / month / slugify(item.title)


def stage_artifact(source: SourceConfig, item: LectureItem, artifact_path: Path | None) -> Path | None:
    if artifact_path is None:
        return None
    resolved = artifact_path.resolve()
    try:
        resolved.relative_to(VAULT_ROOT)
        return resolved
    except Exception:
        pass

    target_dir = stage_dir(source, item)
    ensure_dir(target_dir)
    target = target_dir / resolved.name
    if not target.exists():
        shutil.copy2(resolved, target)
    return target


def html_to_text(payload: str) -> str:
    parser = TextExtractor()
    parser.feed(payload)
    text = html.unescape("".join(parser.chunks))
    lines = [clean_whitespace(line) for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def read_caption_file(path: Path) -> str:
    lines: list[str] = []
    for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.isdigit():
            continue
        if line.upper() == "WEBVTT":
            continue
        if "-->" in line:
            lines.append(f"[{line}]")
            continue
        lines.append(line)
    return "\n".join(lines)


def extract_pptx_text(path: Path) -> str:
    chunks: list[str] = []
    with zipfile.ZipFile(path) as archive:
        slide_names = sorted(name for name in archive.namelist() if name.startswith("ppt/slides/slide") and name.endswith(".xml"))
        for index, name in enumerate(slide_names, start=1):
            data = archive.read(name)
            root = ET.fromstring(data)
            texts = [node.text.strip() for node in root.findall(".//a:t", PPTX_NAMESPACE) if node.text and node.text.strip()]
            if not texts:
                continue
            chunks.append(f"### Slide {index}")
            chunks.append("\n".join(texts))
    return "\n\n".join(chunks).strip()


def extract_pdf_text(path: Path) -> tuple[str, str]:
    pdf_state = classify_pdf_file(path)
    if pdf_state != "complete":
        return ("", f"artifact_saved_pdf_{pdf_state}")
    if shutil.which("pdftotext") is None:
        text = extract_pdf_text_with_python(path)
        return (text, "pdf_text_extracted_python" if text else "artifact_saved_needs_pdf_ocr")
    with tempfile.TemporaryDirectory() as temp_dir:
        output = Path(temp_dir) / "out.txt"
        cmd = ["pdftotext", "-layout", str(path), str(output)]
        completed = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if completed.returncode != 0 or not output.exists():
            text = extract_pdf_text_with_python(path)
            return (text, "pdf_text_extracted_python" if text else "artifact_saved_pdf_extract_failed")
        text = output.read_text(encoding="utf-8", errors="replace").strip()
        return (text, "pdf_text_extracted" if text else "artifact_saved_pdf_empty")


def extract_pdf_text_with_python(path: Path) -> str:
    text = extract_pdf_text_with_module(path)
    if text:
        return text

    python_cmd = shutil.which("python3")
    if not python_cmd:
        return ""
    cmd = [
        python_cmd,
        "-c",
        (
            "import sys\n"
            "text=''\n"
            "try:\n"
            " from pypdf import PdfReader\n"
            " reader=PdfReader(sys.argv[1])\n"
            " text='\\n'.join((page.extract_text() or '') for page in reader.pages)\n"
            "except Exception:\n"
            " try:\n"
            "  from PyPDF2 import PdfReader\n"
            "  reader=PdfReader(sys.argv[1])\n"
            "  text='\\n'.join((page.extract_text() or '') for page in reader.pages)\n"
            " except Exception:\n"
            "  text=''\n"
            "sys.stdout.write(text)\n"
        ),
        str(path),
    ]
    completed = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return completed.stdout.strip() if completed.returncode == 0 else ""


def extract_pdf_text_with_module(path: Path) -> str:
    for module_name in ("pypdf", "PyPDF2"):
        try:
            module = __import__(module_name, fromlist=["PdfReader"])
            stderr = io.StringIO()
            logging.getLogger(module_name).disabled = True
            with contextlib.redirect_stderr(stderr):
                reader = module.PdfReader(str(path))
                parts = [(page.extract_text() or "") for page in reader.pages]
            text = "\n".join(parts).strip()
            if text:
                return text
        except Exception:
            continue
    return ""


def classify_pdf_file(path: Path) -> str:
    try:
        size = path.stat().st_size
        with path.open("rb") as handle:
            head = handle.read(16)
            if size > 2048:
                handle.seek(max(0, size - 2048))
                tail = handle.read()
            else:
                tail = head + handle.read()
    except Exception:
        return "unreadable"
    if not head.startswith(b"%PDF-"):
        return "not_pdf"
    if b"%%EOF" not in tail:
        return "incomplete"
    if size < PDF_MIN_REASONABLE_BYTES:
        return "too_small"
    return "complete"


def is_complete_pdf(path: Path) -> bool:
    return classify_pdf_file(path) == "complete"


def extract_docx_text(path: Path) -> tuple[str, str]:
    namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    try:
        with zipfile.ZipFile(path) as archive:
            data = archive.read("word/document.xml")
    except Exception:
        return ("", "artifact_saved_docx_extract_failed")

    try:
        root = ET.fromstring(data)
    except Exception:
        return ("", "artifact_saved_docx_extract_failed")

    paragraphs: list[str] = []
    for paragraph in root.findall(".//w:p", namespace):
        texts = [node.text for node in paragraph.findall(".//w:t", namespace) if node.text]
        line = clean_whitespace("".join(texts))
        if line:
            paragraphs.append(line)
    text = "\n".join(paragraphs).strip()
    return (text, "docx_text_extracted" if text else "artifact_saved_docx_empty")


def transcribe_media(path: Path) -> tuple[str, str]:
    try:
        from faster_whisper import WhisperModel
    except Exception:
        return ("", "artifact_saved_needs_stt_runtime")

    input_path = path
    temp_wav: Path | None = None
    if path.suffix.lower() != ".wav":
        if shutil.which("ffmpeg") is None:
            return ("", "artifact_saved_needs_ffmpeg")
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as handle:
            temp_wav = Path(handle.name)
        cmd = ["ffmpeg", "-y", "-i", str(path), "-vn", "-ac", "1", "-ar", "16000", str(temp_wav)]
        completed = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if completed.returncode != 0:
            temp_wav.unlink(missing_ok=True)
            return ("", "artifact_saved_ffmpeg_failed")
        input_path = temp_wav

    try:
        model_name = os.getenv("WHISPER_MODEL", "small")
        device = os.getenv("WHISPER_DEVICE", "cpu")
        model = WhisperModel(model_name, device=device, compute_type="int8")
        segments, _ = model.transcribe(str(input_path), beam_size=5, vad_filter=True)
        rendered: list[str] = []
        for segment in segments:
            text = clean_whitespace(segment.text)
            if not text:
                continue
            rendered.append(f"[{seconds_to_clock(segment.start)}] {text}")
        transcript = "\n".join(rendered).strip()
        return (transcript, "media_transcribed" if transcript else "artifact_saved_media_empty")
    except Exception:
        return ("", "artifact_saved_stt_failed")
    finally:
        if temp_wav is not None:
            temp_wav.unlink(missing_ok=True)


def seconds_to_clock(value: float) -> str:
    whole = int(value)
    hours, remainder = divmod(whole, 3600)
    minutes, seconds = divmod(remainder, 60)
    if hours:
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    return f"{minutes:02d}:{seconds:02d}"


def extract_text_from_artifact(path: Path | None) -> tuple[str, str]:
    if path is None or not path.exists():
        return ("", "metadata_only")
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md"}:
        text = path.read_text(encoding="utf-8", errors="replace").strip()
        return (text, "text_file_imported" if text else "text_file_empty")
    if suffix in {".html", ".htm"}:
        text = html_to_text(path.read_text(encoding="utf-8", errors="replace"))
        return (text, "html_text_extracted" if text else "html_empty")
    if suffix in {".srt", ".vtt"}:
        text = read_caption_file(path)
        return (text, "captions_imported" if text else "captions_empty")
    if suffix in SUPPORTED_SLIDE_EXTENSIONS:
        if suffix != ".pptx":
            return ("", "slides_saved_needs_conversion")
        text = extract_pptx_text(path)
        return (text, "slides_text_extracted" if text else "slides_empty")
    if suffix == ".pdf":
        return extract_pdf_text(path)
    if suffix == ".docx":
        return extract_docx_text(path)
    if suffix in {".doc"}:
        return ("", "doc_saved_needs_conversion")
    if suffix in {".xls", ".xlsx"}:
        return ("", "spreadsheet_saved")
    if suffix in SUPPORTED_MEDIA_EXTENSIONS:
        return transcribe_media(path)
    return ("", "artifact_saved_unsupported")


def note_transcript_status(note_path: Path) -> str:
    if not note_path.exists():
        return ""
    try:
        for line in note_path.read_text(encoding="utf-8", errors="replace").splitlines()[:80]:
            if line.startswith("transcript_status:"):
                return clean_whitespace(line.split(":", 1)[1]).strip("'").strip('"')
    except OSError:
        return ""
    return ""


def note_path_for_item(source: SourceConfig, item: LectureItem, existing_path: str | None) -> Path:
    if existing_path:
        candidate = resolve_path(existing_path)
        if candidate is not None and candidate.exists():
            if item.lecture_date and item.lecture_date.startswith("2026-"):
                candidate_text = candidate.as_posix()
                if "/2036/" in candidate_text or candidate.name.startswith("2036-"):
                    candidate = None
            if candidate is not None:
                return candidate
        elif candidate is not None and item.lecture_date:
            candidate_text = candidate.as_posix()
            if item.lecture_date not in candidate_text and ("/2036/" in candidate_text or candidate.name.startswith("2036-")):
                candidate = None
        if candidate is not None and candidate.exists():
            return candidate
    target_dir = source.raw_note_folder
    if source.notes_subdir_by_month:
        date_value = item.lecture_date or utc_now()[:10]
        year, month, *_ = date_value.split("-")
        target_dir = target_dir / year / month
    ensure_dir(target_dir)
    raw_kind = "lecture" if item.item_kind == "lecture" else slugify(item.item_kind)
    if item.item_kind != "lecture" and not item.lecture_date:
        return target_dir / f"{raw_kind} raw - {slugify(item.title)}.md"
    date_value = item.lecture_date or utc_now()[:10]
    return target_dir / f"{date_value} - {raw_kind} raw - {slugify(item.title)}.md"


def yaml_scalar(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return '""'
    text = str(value).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{text}"'


def dump_frontmatter(payload: dict[str, Any]) -> str:
    order = [
        "title",
        "kind",
        "domain",
        "status",
        "processed",
        "capture_source",
        "capture_type",
        "capture_stage",
        "platform",
        "course",
        "lecture_date",
        "domain_candidate",
        "source_item_id",
        "source_url",
        "artifact_path",
        "transcript_status",
        "integration_targets",
        "tags",
    ]
    lines = ["---"]
    for key in order:
        if key not in payload:
            continue
        value = payload[key]
        if isinstance(value, list):
            lines.append(f"{key}:")
            for item in value:
                lines.append(f"  - {yaml_scalar(item)}")
        else:
            lines.append(f"{key}: {yaml_scalar(value)}")
    lines.append("---")
    return "\n".join(lines)


def item_kind_label(item_kind: str) -> str:
    return {
        "lecture": "Лекция",
        "course": "Курс",
        "learning-track": "Траектория",
    }.get(item_kind, "Материал")


def render_note(source: SourceConfig, item: LectureItem, artifact_path: Path | None, extracted_text: str, transcript_status: str) -> str:
    lecture_date = item.lecture_date or ""
    item_label = item_kind_label(item.item_kind)
    if item.item_kind == "lecture":
        note_title = f"{item_label} - {source.course} - {lecture_date or item.title} - raw transcript"
    else:
        scope = item.title if normalize_casefold(item.title) == normalize_casefold(source.course) else f"{source.course} - {item.title}"
        note_title = f"{item_label} - {scope} - raw capture"
    frontmatter = dump_frontmatter(
        {
            "title": note_title,
            "kind": "capture",
            "domain": "cross-domain",
            "status": "raw",
            "processed": False,
            "capture_source": "lecture-sync",
            "capture_type": item.item_kind,
            "capture_stage": "raw",
            "platform": source.platform,
            "course": source.course,
            "lecture_date": lecture_date,
            "domain_candidate": source.domain_candidate,
            "source_item_id": item.item_id,
            "source_url": item.source_url or item.ref if item.ref_kind == "url" else "",
            "artifact_path": to_vault_relative(artifact_path) or str(artifact_path or ""),
            "transcript_status": transcript_status,
            "integration_targets": source.integration_targets,
            "tags": [
                "technical-product-management",
                "lecture-capture",
                source.platform,
                *source.tags,
            ],
        }
    )
    context_lines = [
        "# Контекст",
        f"- курс: {source.course}",
        f"- платформа: {source.platform}",
        f"- domain candidate: {source.domain_candidate}",
        f"- item kind: {item.item_kind}",
        f"- source item: `{item.item_id}`",
        f"- source ref: {item.ref}",
        f"- content type: {item.content_type or '-'}",
        f"- lecture date: {lecture_date or '-'}",
        f"- artifact path: {to_vault_relative(artifact_path) or artifact_path or '-'}",
        "",
        "# Интеграция в vault",
    ]
    if source.integration_targets:
        context_lines.extend(f"- {target}" for target in source.integration_targets)
    else:
        context_lines.append("- цели интеграции будут определены при enrichment")

    context_lines.extend(
        [
            "",
            "# Raw Text",
        ]
    )
    if extracted_text.strip():
        context_lines.append(extracted_text.strip())
    else:
        context_lines.extend(
            [
                "> [!warning]",
                "> Автоматический sync создал только карточку источника. Для полного raw text нужен доступный артефакт: captions, text/html, pptx/pdf или media для транскриба.",
            ]
        )

    context_lines.extend(
        [
            "",
            "# Что интегрировать в vault",
            "- темы:",
            "- термины:",
            "- задачи и кейсы:",
            "- формулы и ограничения:",
            "- ссылки на target notes:",
        ]
    )
    return frontmatter + "\n\n" + "\n".join(context_lines).rstrip() + "\n"


def materialize_item(
    source: SourceConfig,
    item: LectureItem,
    existing: dict[str, Any] | None,
    dry_run: bool,
) -> MaterializeResult:
    existing = existing or {}
    candidate_artifact = find_candidate_artifact(source, item)
    staged_artifact = stage_artifact(source, item, candidate_artifact) if not dry_run else candidate_artifact
    extracted_text, transcript_status = extract_text_from_artifact(staged_artifact)
    note_path = note_path_for_item(source, item, existing.get("note_path"))
    existing_transcript_status = note_transcript_status(note_path)
    if existing_transcript_status in {"scorm_video_index_extracted"} and not extracted_text.strip():
        return MaterializeResult(
            note_path=note_path,
            note_created=False,
            note_updated=False,
            transcript_status=existing_transcript_status,
            has_extracted_text=True,
            artifact_path=staged_artifact,
        )
    payload = render_note(source, item, staged_artifact, extracted_text, transcript_status)

    note_created = False
    note_updated = False
    if note_path.exists():
        current = note_path.read_text(encoding="utf-8")
        if current != payload:
            note_updated = True
            if not dry_run:
                note_path.write_text(payload, encoding="utf-8")
    else:
        note_created = True
        if not dry_run:
            ensure_dir(note_path.parent)
            note_path.write_text(payload, encoding="utf-8")

    return MaterializeResult(
        note_path=note_path,
        note_created=note_created,
        note_updated=note_updated,
        transcript_status=transcript_status,
        has_extracted_text=bool(extracted_text.strip()),
        artifact_path=staged_artifact,
    )


def queue_task_exists(task_id: str) -> bool:
    return task_id in get_existing_queue_task_ids()


def get_existing_queue_task_ids() -> set[str]:
    global _QUEUE_TASK_IDS_CACHE
    if _QUEUE_TASK_IDS_CACHE is not None:
        return _QUEUE_TASK_IDS_CACHE

    task_ids: set[str] = set()
    for folder_name in QUEUE_SCAN_FOLDERS:
        folder = QUEUE_ROOT / folder_name
        if not folder.exists():
            continue
        for path in folder.glob("task-*.json"):
            task_ids.add(path.stem.removeprefix("task-"))
    _QUEUE_TASK_IDS_CACHE = task_ids
    return task_ids


def create_codex_task(source: SourceConfig, item: LectureItem, materialized: MaterializeResult, dry_run: bool) -> str | None:
    if not materialized.has_extracted_text and not source.queue_without_text:
        return None

    note_rel = to_vault_relative(materialized.note_path)
    task_id = safe_task_id(f"lecture_sync_{item.item_id}")
    if queue_task_exists(task_id):
        return task_id

    prompt = "\n".join(
        [
            "Обработай raw lecture note внутри Obsidian vault.",
            f"Путь: {note_rel}",
            f"Платформа: {source.platform}",
            f"Курс: {source.course}",
            f"Домен: {source.domain_candidate}",
            "",
            "Что нужно сделать:",
            "1. Не удаляя raw text, нормализовать note: выделить темы, термины, формулы, задачи, кейсы и Q&A.",
            "2. Если материала достаточно, создать или обновить domain draft в соответствующем домене рядом с canonical notes.",
            "3. Сохранить ссылки на target notes и явно указать, что ещё осталось недоразобранным.",
            "4. При необходимости обновить coverage/source map соответствующего домена, но не трогать unrelated notes.",
        ]
    )

    payload = {
        "task_id": task_id,
        "created_at": utc_now(),
        "source": "lecture-sync",
        "type": "codex_job",
        "payload": {
            "prompt": prompt,
        },
    }

    if dry_run:
        return task_id

    inbox_dir = QUEUE_ROOT / "inbox"
    ensure_dir(inbox_dir)
    tmp_path = inbox_dir / f"task-{task_id}.tmp"
    final_path = inbox_dir / f"task-{task_id}.json"
    tmp_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp_path.replace(final_path)
    get_existing_queue_task_ids().add(task_id)
    return task_id


def process_source(source: SourceConfig, state: dict[str, Any], dry_run: bool) -> dict[str, int]:
    ensure_dir(source.raw_note_folder)
    ensure_dir(source.source_folder)

    source_bucket = state.setdefault("sources", {}).setdefault(source.source_id, {"items": {}, "last_run_at": None})
    items = discover_items(source)

    summary = {
        "discovered": 0,
        "notes_created": 0,
        "notes_updated": 0,
        "tasks_queued": 0,
    }
    seen_ids: set[str] = set()
    for item in items:
        seen_ids.add(item.item_id)
        existing = source_bucket["items"].get(item.item_id)
        if existing is None:
            summary["discovered"] += 1
        record = source_bucket["items"].setdefault(item.item_id, {})
        materialized = materialize_item(source, item, existing, dry_run)
        task_id = create_codex_task(source, item, materialized, dry_run)
        record.update(
            {
                "title": item.title,
                "ref": item.ref,
                "ref_kind": item.ref_kind,
                "lecture_date": item.lecture_date,
                "discovered_at": existing.get("discovered_at", item.discovered_at) if existing else item.discovered_at,
                "last_seen_at": utc_now(),
                "source_url": item.source_url,
                "note_path": to_vault_relative(materialized.note_path),
                "artifact_path": to_vault_relative(materialized.artifact_path) or str(materialized.artifact_path or ""),
                "transcript_status": materialized.transcript_status,
                "has_extracted_text": materialized.has_extracted_text,
                "queued_task_id": task_id or record.get("queued_task_id", ""),
            }
        )
        if materialized.note_created:
            summary["notes_created"] += 1
        if materialized.note_updated:
            summary["notes_updated"] += 1
        previous_task_id = existing.get("queued_task_id") if existing else ""
        if task_id and task_id != previous_task_id:
            summary["tasks_queued"] += 1

    stale_item_ids = set(source_bucket["items"]) - seen_ids
    if stale_item_ids and not dry_run:
        for stale_item_id in stale_item_ids:
            source_bucket["items"].pop(stale_item_id, None)
    source_bucket["last_run_at"] = utc_now()
    source_bucket["known_item_ids"] = sorted(seen_ids)
    return summary


def process_source_with_retries(source: SourceConfig, state: dict[str, Any], dry_run: bool) -> dict[str, int]:
    last_error: Exception | None = None
    for attempt in range(1, SOURCE_RETRY_ATTEMPTS + 1):
        try:
            return process_source(source, state, dry_run)
        except Exception as exc:
            last_error = exc
            if attempt >= SOURCE_RETRY_ATTEMPTS:
                raise
            time.sleep(SOURCE_RETRY_SLEEP_SECONDS * attempt)
    if last_error is not None:
        raise last_error
    raise RuntimeError("process_source_with_retries failed without an exception")


def print_status(state: dict[str, Any]) -> int:
    sources = state.get("sources", {})
    if not sources:
        print("No lecture sync state yet.")
        return 0
    for source_id, payload in sorted(sources.items()):
        items = payload.get("items", {})
        with_text = sum(1 for item in items.values() if item.get("has_extracted_text"))
        queued = sum(1 for item in items.values() if item.get("queued_task_id"))
        print(f"{source_id}: items={len(items)} with_text={with_text} queued={queued} last_run_at={payload.get('last_run_at', '-')}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sync lectures into Obsidian raw notes and automation queue.")
    parser.add_argument("command", choices=["run", "status"], nargs="?", default="run")
    parser.add_argument("--registry", default=str(DEFAULT_REGISTRY))
    parser.add_argument("--state", default=str(DEFAULT_STATE))
    parser.add_argument("--source", action="append", dest="sources")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    state_path = Path(args.state).expanduser().resolve()
    state = load_state(state_path)
    if args.command == "status":
        return print_status(state)

    configs = [config for config in load_registry(Path(args.registry).expanduser().resolve()) if config.enabled]
    if args.sources:
        allowed = set(args.sources)
        configs = [config for config in configs if config.source_id in allowed]
    if not configs:
        print("No enabled lecture sources found.")
        return 0

    totals = {
        "discovered": 0,
        "notes_created": 0,
        "notes_updated": 0,
        "tasks_queued": 0,
    }
    errors = 0
    for config in configs:
        try:
            summary = process_source_with_retries(config, state, args.dry_run)
            for key, value in summary.items():
                totals[key] += value
            if not args.dry_run:
                save_state(state_path, state)
            print(
                f"{config.source_id}: discovered={summary['discovered']} "
                f"notes_created={summary['notes_created']} notes_updated={summary['notes_updated']} "
                f"tasks_queued={summary['tasks_queued']}",
                flush=True,
            )
        except Exception as exc:
            errors += 1
            print(f"{config.source_id}: error={type(exc).__name__}: {exc}", flush=True)

    if not args.dry_run:
        save_state(state_path, state)
    print(
        "TOTAL: "
        f"discovered={totals['discovered']} "
        f"notes_created={totals['notes_created']} "
        f"notes_updated={totals['notes_updated']} "
        f"tasks_queued={totals['tasks_queued']} "
        f"errors={errors}"
    )
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
