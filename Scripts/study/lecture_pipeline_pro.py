#!/usr/bin/env python3
"""Production-grade lecture ingestion pipeline for Colab and local runs.

Pipeline: source inventory -> discovery -> safe download -> text extraction/transcription ->
Obsidian-ready Markdown + JSONL audit log.

The module is intentionally self-contained: paste it into Colab or run it locally.
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import hashlib
import io
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
import zipfile
from dataclasses import asdict, dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any, Iterable, Iterator, Sequence
from urllib.parse import parse_qs, unquote, urljoin, urlparse

try:
    import requests
    from bs4 import BeautifulSoup
except Exception:  # pragma: no cover
    requests = None  # type: ignore
    BeautifulSoup = None  # type: ignore

DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/136 Safari/537.36",
    "Accept-Language": "ru,en;q=0.9",
}
ENGINE_VERSION = "2026.05-pro-v2"
TEXT_EXTENSIONS = {".txt", ".md", ".html", ".htm", ".srt", ".vtt", ".csv", ".json"}
DOC_EXTENSIONS = {".pdf", ".docx", ".pptx"}
MEDIA_EXTENSIONS = {".mp3", ".mp4", ".m4a", ".wav", ".ogg", ".webm", ".mov", ".mkv"}
ARCHIVE_EXTENSIONS = {".zip"}
PLAYLIST_EXTENSIONS = {".m3u8"}
SUPPORTED_EXTENSIONS = TEXT_EXTENSIONS | DOC_EXTENSIONS | MEDIA_EXTENSIONS | ARCHIVE_EXTENSIONS | PLAYLIST_EXTENSIONS
DISCOVERABLE_URL_RE = re.compile(r"https?://[^\s\"'<>\\)]+", re.I)
CSRF_TOKEN_RE = re.compile(r"<meta[^>]+name=[\"']csrf-token[\"'][^>]+content=[\"']([^\"']+)", re.I)
ISPRING_ID_RE = re.compile(r"(?:content/info/|content_id[=:]\s*[\"']?|contentId[=:]\s*[\"']?)(\d+)", re.I)
KINESCOPE_PLAYER_OPTIONS_RE = re.compile(r"var\s+playerOptions\s*=\s*(\{.*?\});", re.S)
_WHISPER_CACHE: dict[str, Any] = {}
STATIC_ASSET_EXTENSIONS = {
    ".js", ".css", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico", ".map",
    ".woff", ".woff2", ".ttf", ".eot", ".otf", ".xml",
}
MTS_NOISE_HOST_TOKENS = (
    "static.webinar.ru",
    "mu.webinar.ru",
    "gw.mts-link.ru",
    "prod-gw-chat.mts-link.ru",
    "dev-gateway-chat.mts-link.ru",
    "box-gateway-chat.mts-link.ru",
    "doski.mts-link.ru",
    "help.mts-link.ru",
    "albato.mts-link.ru",
    "albato-dev.mts-link.ru",
    "tag.a.mts.ru",
    "reactjs.org",
    "mui.com",
    "googleapis.com",
    "vimeo.com",
    "w3.org",
    "example.com",
)


@dataclass(frozen=True)
class PipelineConfig:
    output_root: Path = Path("lecture_output")
    max_depth: int = 2
    max_children: int = 80
    max_download_mb: int = 4096
    request_timeout: int = 120
    retries: int = 3
    rate_limit_seconds: float = 0.2
    whisper_model: str = "small"
    language: str | None = "ru"
    dry_run: bool = False
    resume: bool = True
    force: bool = False
    cookie_header_by_host: dict[str, str] = field(default_factory=dict)
    extra_headers_by_host: dict[str, dict[str, str]] = field(default_factory=dict)

    @property
    def downloads_dir(self) -> Path:
        return self.output_root / "downloads"

    @property
    def reports_dir(self) -> Path:
        return self.output_root / "reports"

    @property
    def manifests_dir(self) -> Path:
        return self.output_root / "manifests"

    @property
    def cache_dir(self) -> Path:
        return self.output_root / "cache"

    @property
    def audit_path(self) -> Path:
        return self.output_root / "audit.jsonl"

    def ensure_dirs(self) -> None:
        for folder in (self.output_root, self.downloads_dir, self.reports_dir, self.manifests_dir, self.cache_dir):
            folder.mkdir(parents=True, exist_ok=True)


@dataclass
class Artifact:
    source: str
    path: str = ""
    kind: str = ""
    extractor: str = ""
    sha256: str = ""
    size_bytes: int = 0
    text_chars: int = 0
    ok: bool = True
    error: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class PipelineResult:
    source: str
    title: str = ""
    artifacts: list[Artifact] = field(default_factory=list)
    children: list[str] = field(default_factory=list)
    report_path: str = ""
    json_path: str = ""
    manifest_path: str = ""
    ok: bool = True
    error: str = ""
    elapsed_seconds: float = 0.0
    engine_version: str = ENGINE_VERSION


class PipelineError(RuntimeError):
    pass


def clean_whitespace(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def slugify(value: Any, limit: int = 96) -> str:
    text = clean_whitespace(value).lower().replace("ё", "е")
    text = re.sub(r"[^a-z0-9а-я_-]+", "-", text)
    text = re.sub(r"-{2,}", "-", text).strip("-")
    return (text or "lecture")[:limit]


def stable_id(value: str) -> str:
    return hashlib.sha1(value.encode("utf-8", errors="replace")).hexdigest()[:12]


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()


def is_url(value: str) -> bool:
    return urlparse(str(value)).scheme in {"http", "https"}


def host_of(url: str) -> str:
    return (urlparse(url).netloc or "").lower().removeprefix("www.")


def parse_sources(value: Any) -> list[str]:
    if isinstance(value, str):
        rows = value.splitlines()
    else:
        rows = list(value or [])
    out: list[str] = []
    for row in rows:
        item = str(row).strip()
        if item and not item.startswith("#"):
            out.append(item)
    return dedupe_keep_order(out, 10000)


def dedupe_keep_order(items: Iterable[Any], limit: int = 1000) -> list[Any]:
    seen: set[str] = set()
    out: list[Any] = []
    for item in items:
        key = json.dumps(item, ensure_ascii=False, sort_keys=True) if isinstance(item, (dict, list)) else str(item)
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(item)
        if len(out) >= limit:
            break
    return out


def pretty_clock(seconds: float) -> str:
    seconds = int(seconds or 0)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def extract_date(value: Any) -> str:
    def normalize_two_digit_year(year_2d: str) -> int:
        candidate = 2000 + int(year_2d)
        max_reasonable_year = datetime.now(timezone.utc).year + 1
        while candidate > max_reasonable_year:
            candidate -= 10
        return candidate

    text = clean_whitespace(value)
    patterns = [
        re.compile(r"\b(20\d{2})[-_.](\d{1,2})[-_.](\d{1,2})\b"),
        re.compile(r"\b(\d{1,2})[.](\d{1,2})[.](20\d{2})\b"),
        re.compile(r"\b(\d{1,2})[.](\d{1,2})[.](\d{2})\b"),
    ]
    for pattern in patterns:
        match = pattern.search(text)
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
    return ""


def safe_target_path(target_dir: Path, filename: str) -> Path:
    target_dir.mkdir(parents=True, exist_ok=True)
    filename = filename.strip() or "download.bin"
    suffix = Path(filename).suffix.lower()
    stem = slugify(Path(filename).stem or filename, 140)
    candidate = (target_dir / stem).with_suffix(suffix) if suffix else target_dir / stem
    if not candidate.exists():
        return candidate
    for index in range(2, 1000):
        alt = candidate.with_name(f"{candidate.stem}-{index}{candidate.suffix}")
        if not alt.exists():
            return alt
    return candidate.with_name(f"{candidate.stem}-{stable_id(str(time.time()))}{candidate.suffix}")


def normalize_discovered_url(url: str) -> str:
    value = clean_whitespace(url).strip("\"'`")
    value = value.rstrip(".,);]")
    if not value or any(token in value for token in ("${", "encodeURIComponent(", "undefined", "null", "`")):
        return ""
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return ""
    host = host_of(value)
    if not host or any(token in host for token in ("${", "{", "}")):
        return ""
    return value


def is_static_asset_url(url: str) -> bool:
    suffix = url_suffix(url)
    return suffix in STATIC_ASSET_EXTENSIONS


def is_mts_noise_url(url: str, base_url: str = "") -> bool:
    normalized = normalize_discovered_url(url)
    if not normalized:
        return True
    low = normalized.lower()
    host = host_of(normalized)
    path = clean_whitespace(urlparse(normalized).path or "/").lower()
    base_host = host_of(base_url)
    if any(token in host for token in MTS_NOISE_HOST_TOKENS):
        return True
    if is_static_asset_url(normalized):
        return True
    if any(token in low for token in ("/forms", "/boards", "/chats", "/account/auth", "/article/", "/help/")):
        return True
    if host in {"my.mts-link.ru", "mts-link.ru", base_host} and path in {"", "/", "/forms", "/forms/select", "/boards", "/courses", "/chats", "/chats/"}:
        return True
    if looks_downloadable(normalized) or "kinescope.io" in host or "disk.yandex" in host or "yadi.sk" in host:
        return False
    if host in {"my.mts-link.ru", "mts-link.ru", base_host}:
        if re.search(r"^/(j|v)/[^/]+/\d+", path):
            return False
        if "/record" in path or "/download" in path or "/file" in path:
            return False
    return True


def filter_discovered_urls(urls: Iterable[str], *, base_url: str = "") -> list[str]:
    normalized = [normalize_discovered_url(url) for url in urls]
    normalized = [url for url in normalized if url]
    base_host = host_of(base_url)
    filtered: list[str] = []
    for url in normalized:
        host = host_of(url)
        if host in {"www.w3.org", "w3.org"}:
            continue
        if is_static_asset_url(url):
            continue
        if any(token in url.lower() for token in ("reactjs.org/docs/error-decoder", "mui.com/production-error", "www.googleapis.com/auth/drive.file")):
            continue
        if ("mts-link" in base_host or "webinar" in base_host) and is_mts_noise_url(url, base_url=base_url):
            continue
        filtered.append(url)
    return dedupe_keep_order(filtered, 1000)


def atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        Path(tmp_name).replace(path)
    finally:
        with contextlib.suppress(FileNotFoundError):
            Path(tmp_name).unlink()


def atomic_write_json(path: Path, payload: Any) -> None:
    atomic_write_text(path, json.dumps(payload, ensure_ascii=False, indent=2))


def content_type(response: Any) -> str:
    return clean_whitespace((response.headers.get("content-type") or "").split(";")[0]).lower()


def extension_from_content_type(ct: str) -> str:
    return {
        "application/pdf": ".pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
        "application/vnd.openxmlformats-officedocument.presentationml.presentation": ".pptx",
        "text/html": ".html",
        "application/xhtml+xml": ".html",
        "text/plain": ".txt",
        "text/vtt": ".vtt",
        "application/zip": ".zip",
        "application/json": ".json",
        "video/mp4": ".mp4",
        "audio/mpeg": ".mp3",
        "audio/mp4": ".m4a",
        "audio/x-m4a": ".m4a",
        "application/x-mpegurl": ".m3u8",
        "application/vnd.apple.mpegurl": ".m3u8",
    }.get(clean_whitespace(ct).lower(), "")


def url_suffix(url: str) -> str:
    return Path(unquote(urlparse(url).path)).suffix.lower()


def looks_downloadable(url: str) -> bool:
    if re.search(r"https?://(?:www\.)?kinescope\.io/[A-Za-z0-9]+/?$", url, re.I):
        return True
    if url_suffix(url) in SUPPORTED_EXTENSIONS:
        return True
    return bool(re.search(r"(download|export|attachment|file|document|video|audio|master\.m3u8|playlist\.m3u8)", url, re.I))


def extract_csrf_token(html_text: str) -> str:
    match = CSRF_TOKEN_RE.search(html_text or "")
    return match.group(1) if match else ""


def url_origin(url: str) -> str:
    parsed = urlparse(url)
    if not parsed.scheme or not parsed.netloc:
        return ""
    return f"{parsed.scheme}://{parsed.netloc}"


def extract_kinescope_m3u8_from_log_json(path: Path) -> str:
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return ""
    playlist = None
    for key in ("options", "rawOptions"):
        payload = data.get(key)
        if isinstance(payload, dict) and isinstance(payload.get("playlist"), dict):
            playlist = payload["playlist"]
            break
    if not isinstance(playlist, dict):
        return ""
    video_id = clean_whitespace(playlist.get("id"))
    if not video_id:
        return ""
    return f"https://kinescope.io/{video_id}/master.m3u8"


def maybe_float(value: Any) -> float:
    with contextlib.suppress(Exception):
        return float(value)
    return 0.0


def parse_kinescope_player_options(html_text: str) -> dict[str, Any]:
    match = KINESCOPE_PLAYER_OPTIONS_RE.search(html_text or "")
    if not match:
        return {}
    try:
        payload = json.loads(match.group(1))
    except Exception:
        return {}
    playlist = payload.get("playlist")
    if isinstance(playlist, list) and playlist:
        item = playlist[0]
    elif isinstance(playlist, dict):
        item = playlist
    else:
        return {}
    if not isinstance(item, dict):
        return {}
    sources = item.get("sources") if isinstance(item.get("sources"), dict) else {}
    hls = sources.get("hls") if isinstance(sources.get("hls"), dict) else {}
    meta = item.get("meta") if isinstance(item.get("meta"), dict) else {}
    subtitles: list[str] = []
    for track in item.get("subtitles") or []:
        if isinstance(track, dict):
            src = clean_whitespace(track.get("src"))
            if src:
                subtitles.append(src)
    return {
        "title": clean_whitespace(item.get("title") or payload.get("title") or meta.get("title")),
        "duration_seconds": maybe_float(meta.get("duration")),
        "audio_only_url": clean_whitespace(hls.get("q0")),
        "stream_url": clean_whitespace(hls.get("src")),
        "subtitle_urls": dedupe_keep_order(subtitles, 20),
    }


def headers_for(url: str, config: PipelineConfig) -> dict[str, str]:
    host = host_of(url)
    headers = dict(DEFAULT_HEADERS)
    cookie = config.cookie_header_by_host.get(host) or config.cookie_header_by_host.get("*") or ""
    if cookie:
        headers["Cookie"] = clean_whitespace(cookie)
    headers.update(config.extra_headers_by_host.get(host, {}))
    return headers


def require_requests() -> None:
    if requests is None or BeautifulSoup is None:  # pragma: no cover
        raise PipelineError("Install dependencies: pip install requests beautifulsoup4")


class AuditLogger:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def emit(self, event: str, **payload: Any) -> None:
        record = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "event": event, **payload}
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")


class LecturePipeline:
    def __init__(self, config: PipelineConfig):
        require_requests()
        self.config = config
        self.config.ensure_dirs()
        self.session = requests.Session()  # type: ignore[union-attr]
        self.audit = AuditLogger(config.audit_path)

    def request(self, method: str, url: str, *, stream: bool = False, data: dict | None = None, headers: dict | None = None, timeout: int | None = None) -> Any:
        last_exc: Exception | None = None
        for attempt in range(1, self.config.retries + 1):
            try:
                time.sleep(self.config.rate_limit_seconds)
                response = self.session.request(
                    method,
                    url,
                    headers=headers or headers_for(url, self.config),
                    data=data,
                    stream=stream,
                    timeout=timeout or self.config.request_timeout,
                )
                if response.status_code in {429, 500, 502, 503, 504} and attempt < self.config.retries:
                    time.sleep(1.5 * attempt)
                    continue
                response.raise_for_status()
                return response
            except Exception as exc:  # pragma: no cover - network dependent
                last_exc = exc
                if attempt < self.config.retries:
                    time.sleep(1.5 * attempt)
        assert last_exc is not None
        raise last_exc

    def filename_from_response(self, url: str, response: Any, preferred_stem: str = "download") -> str:
        cd = response.headers.get("content-disposition", "")
        match = re.search(r"filename\*=UTF-8''([^;]+)", cd) or re.search(r'filename="?([^";]+)', cd)
        filename = unquote(match.group(1)) if match else unquote(Path(urlparse(url).path).name)
        if not filename:
            filename = slugify(preferred_stem)
        if not Path(filename).suffix:
            filename += extension_from_content_type(content_type(response)) or ".bin"
        return filename

    def download_http(self, url: str, target_dir: Path) -> Path:
        response = self.request("GET", url, stream=True, timeout=300)
        length = int(response.headers.get("content-length") or 0)
        max_bytes = self.config.max_download_mb * 1024 * 1024
        if length and length > max_bytes:
            raise PipelineError(f"remote file is too large: {length} bytes > {max_bytes}")
        target = safe_target_path(target_dir, self.filename_from_response(url, response, host_of(url)))
        bytes_written = 0
        with target.open("wb") as fh:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if not chunk:
                    continue
                bytes_written += len(chunk)
                if bytes_written > max_bytes:
                    raise PipelineError(f"download exceeded max_download_mb={self.config.max_download_mb}")
                fh.write(chunk)
        self.audit.emit("download_http", url=url, path=str(target), size_bytes=bytes_written)
        return target

    def run_cmd(self, cmd: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
        self.audit.emit("command_start", cmd=cmd[:6])
        cp = subprocess.run(cmd, capture_output=True, text=True, check=False)
        self.audit.emit("command_end", returncode=cp.returncode, stderr_tail=cp.stderr[-1000:])
        if check and cp.returncode:
            raise PipelineError(f"Command failed {cp.returncode}: {' '.join(cmd[:6])}\n{cp.stderr[-4000:]}")
        return cp

    def download_with_ytdlp(self, url: str, target_dir: Path) -> Path:
        target_dir.mkdir(parents=True, exist_ok=True)
        before = {p.resolve() for p in target_dir.glob("*")}
        template = str(target_dir / "%(title).150s.%(ext)s")
        cmd = [sys.executable, "-m", "yt_dlp", "--no-playlist", "--restrict-filenames", "-f", "bv*+ba/bestaudio/best", "--merge-output-format", "mp4", "-o", template, url]
        self.run_cmd(cmd)
        after = [p for p in target_dir.glob("*") if p.resolve() not in before and p.is_file()]
        if not after:
            raise FileNotFoundError("yt-dlp did not create an output file")
        path = max(after, key=lambda p: p.stat().st_mtime)
        self.audit.emit("download_ytdlp", url=url, path=str(path), size_bytes=path.stat().st_size)
        return path

    def download_hls_audio_with_ffmpeg(self, url: str, target_dir: Path, *, preferred_stem: str = "audio") -> Path:
        target_dir.mkdir(parents=True, exist_ok=True)
        target = safe_target_path(target_dir, f"{slugify(preferred_stem, 120)}.m4a")
        cmd = [
            "ffmpeg",
            "-hide_banner",
            "-nostdin",
            "-y",
            "-reconnect",
            "1",
            "-reconnect_streamed",
            "1",
            "-reconnect_delay_max",
            "10",
            "-user_agent",
            DEFAULT_HEADERS["User-Agent"],
            "-i",
            url,
            "-vn",
            "-c:a",
            "copy",
            str(target),
        ]
        try:
            self.run_cmd(cmd)
        except Exception:
            with contextlib.suppress(Exception):
                target.unlink()
            raise
        self.audit.emit("download_ffmpeg_hls_audio", url=url, path=str(target), size_bytes=target.stat().st_size)
        return target

    def resolve_kinescope_to_file(self, source: str, target_dir: Path) -> Path:
        if ".m3u8" in source.lower():
            return self.download_hls_audio_with_ffmpeg(source, target_dir, preferred_stem="kinescope-audio")
        meta = parse_kinescope_player_options(self.fetch_html_text(source))
        preferred_stem = meta.get("title") or stable_id(source)
        if meta.get("audio_only_url"):
            return self.download_hls_audio_with_ffmpeg(meta["audio_only_url"], target_dir, preferred_stem=f"{preferred_stem}-audio")
        if meta.get("stream_url"):
            return self.download_with_ytdlp(meta["stream_url"], target_dir)
        return self.download_with_ytdlp(source, target_dir)

    def yandex_download(self, source: str, target_dir: Path) -> Path:
        meta = self.session.get("https://cloud-api.yandex.net/v1/disk/public/resources", params={"public_key": source}, timeout=120)
        meta.raise_for_status()
        payload = meta.json()
        href_resp = self.session.get("https://cloud-api.yandex.net/v1/disk/public/resources/download", params={"public_key": source}, timeout=120)
        href_resp.raise_for_status()
        href = href_resp.json()["href"]
        response = self.session.get(href, stream=True, timeout=300)
        response.raise_for_status()
        filename = payload.get("name") or self.filename_from_response(href, response, "yandex-disk")
        if payload.get("type") == "dir" and not str(filename).endswith(".zip"):
            filename = f"{filename}.zip"
        target = safe_target_path(target_dir, filename)
        with target.open("wb") as fh:
            shutil.copyfileobj(response.raw, fh)
        self.audit.emit("download_yandex", source=source, path=str(target))
        return target

    def html_soup(self, url: str) -> tuple[Any, str]:
        response = self.request("GET", url, timeout=120)
        return BeautifulSoup(response.text, "html.parser"), response.text  # type: ignore[misc]

    def fetch_html_text(self, url: str) -> str:
        try:
            response = self.request("GET", url, timeout=120)
            return response.text
        except Exception:
            cmd = [
                "curl",
                "-L",
                "--fail",
                "--silent",
                "--show-error",
                "-A",
                DEFAULT_HEADERS["User-Agent"],
                url,
            ]
            cp = self.run_cmd(cmd)
            return cp.stdout

    def request_json(self, url: str, *, headers: dict[str, str] | None = None) -> Any:
        response = self.request("GET", url, headers=headers, timeout=120)
        return response.json()

    def post_form_json(self, url: str, data: dict[str, Any], *, headers: dict[str, str] | None = None) -> Any:
        merged = dict(headers or headers_for(url, self.config))
        merged.setdefault("Content-Type", "application/x-www-form-urlencoded; charset=UTF-8")
        response = self.request("POST", url, headers=merged, data=data, timeout=120)
        return response.json()

    def build_ispring_api_headers(self, page_url: str, csrf_token: str) -> dict[str, str]:
        headers = headers_for(page_url, self.config)
        headers.update(
            {
                "Accept": "application/json, text/plain, */*",
                "Referer": page_url,
                "X-Requested-With": "FetchApiRequest",
                "X-Csrf-Token": csrf_token,
            }
        )
        origin = url_origin(page_url)
        if origin:
            headers["Origin"] = origin
        return headers

    def collect_ispring_cards(self, payload: Any) -> list[dict[str, Any]]:
        if not isinstance(payload, dict):
            return []
        cards: list[dict[str, Any]] = []
        last_viewed = payload.get("lastViewed")
        if isinstance(last_viewed, dict):
            cards.append(last_viewed)
        for key in ("required", "optional"):
            value = payload.get(key)
            if isinstance(value, list):
                cards.extend(item for item in value if isinstance(item, dict))
        return cards

    def build_ispring_content_url(self, base_url: str, card: dict[str, Any]) -> str:
        raw_id = clean_whitespace(card.get("id"))
        content_type = clean_whitespace(card.get("contentType"))
        if content_type == "learning_track":
            return urljoin(base_url, f"/app/user-portal/learning-track/{raw_id}")
        return urljoin(base_url, f"/content/info/{raw_id}")

    def resolve_ispring_module_ref(
        self,
        *,
        base_url: str,
        course_url: str,
        course_id: str,
        content_payload: dict[str, Any],
        api_headers: dict[str, str],
    ) -> str:
        module_url = urljoin(base_url, clean_whitespace(content_payload.get("view_content_url")))
        content_key = clean_whitespace(content_payload.get("key"))
        learning_path_id = clean_whitespace(content_payload.get("learning_path_id")) or course_id
        if not content_key or not learning_path_id:
            return module_url
        payload = self.post_form_json(
            urljoin(base_url, "/view_content_item_ajax"),
            {"vc_cik": content_key, "vc_lpid": learning_path_id},
            headers=api_headers,
        )
        redirect_url = clean_whitespace(payload.get("redirect_url"))
        if redirect_url:
            return urljoin(base_url, redirect_url)
        view_options = payload.get("view_content_options")
        if isinstance(view_options, dict):
            download_url = clean_whitespace(view_options.get("download_url"))
            if download_url:
                return urljoin(base_url, download_url)
            view_url = clean_whitespace(view_options.get("view_url"))
            if view_url:
                return urljoin(base_url, view_url)
        return module_url

    def discover_ispring_portal_items(self, url: str, max_children: int | None = None) -> list[dict[str, Any]]:
        response = self.request("GET", url, headers=headers_for(url, self.config), timeout=120)
        html = response.text
        csrf_token = extract_csrf_token(html)
        if not csrf_token:
            return [{"title": "", "ref": ref, "content_type": "", "lecture_date": ""} for ref in self.discover_generic_html(url, max_children=max_children)]
        page_url = response.url or url
        base = url_origin(page_url)
        api_headers = self.build_ispring_api_headers(page_url, csrf_token)
        active = self.request_json(urljoin(base, "/api/user_portal/courses"), headers=api_headers)
        completed = self.request_json(urljoin(base, "/api/user_portal/courses/completed"), headers=api_headers)
        cards = self.collect_ispring_cards(active) + self.collect_ispring_cards(completed)
        unique: dict[str, dict[str, Any]] = {}
        for card in cards:
            card_id = clean_whitespace(card.get("id"))
            title = clean_whitespace(card.get("title"))
            if not card_id or not title:
                continue
            existing = unique.get(card_id)
            if existing is None or len(card) > len(existing):
                unique[card_id] = card
        items = [
            {
                "title": clean_whitespace(card.get("title")),
                "ref": self.build_ispring_content_url(base, card),
                "content_type": clean_whitespace(card.get("contentType")),
                "lecture_date": "",
            }
            for card in unique.values()
        ]
        items = sorted(items, key=lambda item: self.score_url(item.get("ref", "")), reverse=True)
        return dedupe_keep_order(items, max_children or self.config.max_children)

    def discover_ispring_course_items(self, url: str, max_children: int | None = None) -> list[dict[str, Any]]:
        response = self.request("GET", url, headers=headers_for(url, self.config), timeout=120)
        html = response.text
        csrf_token = extract_csrf_token(html)
        if not csrf_token:
            return [{"title": "", "ref": ref, "content_type": "", "lecture_date": ""} for ref in self.discover_generic_html(url, max_children=max_children)]
        page_url = response.url or url
        base = url_origin(page_url)
        course_id = clean_whitespace(Path(urlparse(page_url).path).name)
        if not course_id.isdigit():
            match = ISPRING_ID_RE.search(page_url)
            course_id = match.group(1) if match else ""
        if not course_id:
            return [{"title": "", "ref": ref, "content_type": "", "lecture_date": ""} for ref in self.discover_generic_html(url, max_children=max_children)]
        api_headers = self.build_ispring_api_headers(page_url, csrf_token)
        structure = self.request_json(urljoin(base, f"/content/info/{course_id}/get_learning_path_structure"), headers=api_headers)
        sections = (((structure or {}).get("data") or {}).get("sections") or [])
        items: list[dict[str, Any]] = []
        for section in sections:
            if not isinstance(section, dict):
                continue
            section_title = clean_whitespace(section.get("title"))
            modules = section.get("modules")
            if not isinstance(modules, list):
                continue
            for module in modules:
                if not isinstance(module, dict) or module.get("disabled"):
                    continue
                module_id = clean_whitespace(module.get("id"))
                module_title = clean_whitespace(module.get("title"))
                module_desc = clean_whitespace(module.get("description"))
                if not module_id or not module_title:
                    continue
                content_payload = self.post_form_json(
                    urljoin(base, "/content/get_info"),
                    {"item_id": module_id, "learning_path_id": course_id},
                    headers=api_headers,
                )
                payload = content_payload if isinstance(content_payload, dict) else {}
                ref = self.resolve_ispring_module_ref(
                    base_url=base,
                    course_url=page_url,
                    course_id=course_id,
                    content_payload=payload,
                    api_headers=api_headers,
                )
                title = module_title if not section_title else f"{section_title} - {module_title}"
                items.append(
                    {
                        "title": title,
                        "ref": ref,
                        "content_type": clean_whitespace(module.get("type") or payload.get("type")),
                        "lecture_date": extract_date(f"{module_title} {module_desc}"),
                    }
                )
        items = sorted(items, key=lambda item: self.score_url(item.get("ref", "")), reverse=True)
        return dedupe_keep_order(items, max_children or self.config.max_children)

    def extract_urls_from_text(self, text: str, base_url: str = "") -> list[str]:
        urls = [m.group(0).rstrip(".,);]") for m in DISCOVERABLE_URL_RE.finditer(text)]
        if base_url:
            soup = BeautifulSoup(text, "html.parser")  # type: ignore[misc]
            for tag in soup.find_all(["a", "source", "video", "audio", "track", "iframe", "script", "link"]):
                for attr in ("href", "src", "data-src", "data-url", "data-href"):
                    value = tag.get(attr)
                    if value:
                        urls.append(urljoin(base_url, value))
        return filter_discovered_urls([u for u in urls if is_url(u)], base_url=base_url)

    def score_url(self, url: str) -> int:
        low = url.lower()
        if is_static_asset_url(url):
            return -250
        if any(token in low for token in ("reactjs.org/docs/error-decoder", "mui.com/production-error", "www.googleapis.com/auth/drive.file")):
            return -250
        if "mts-link" in host_of(url) or "webinar" in host_of(url):
            if is_mts_noise_url(url):
                return -250
        score = 0
        if looks_downloadable(url): score += 50
        for key, points in (("kinescope", 45), (".m3u8", 50), (".mp4", 50), (".pdf", 45), (".pptx", 40), (".docx", 35), ("disk.yandex", 45), ("mts-link", 25), ("ispring", 25), ("content/info", 30), ("view_content", 30), ("caption", 20), (".vtt", 35), (".srt", 35)):
            if key in low:
                score += points
        if any(bad in low for bad in ("logout", "signin", "login", "register", "mailto:", "tel:")):
            score -= 100
        return score

    def discover_generic_html(self, url: str, max_children: int | None = None) -> list[str]:
        _, html = self.html_soup(url)
        candidates = self.extract_urls_from_text(html, url)
        ranked = sorted(candidates, key=lambda u: self.score_url(u), reverse=True)
        ranked = [u for u in ranked if self.score_url(u) > -50]
        return dedupe_keep_order(ranked, max_children or self.config.max_children)

    def discover_ispring_portal(self, url: str, max_children: int | None = None) -> list[str]:
        items = self.discover_ispring_portal_items(url, max_children=max_children)
        return dedupe_keep_order([item.get("ref", "") for item in items if item.get("ref")], max_children or self.config.max_children)

    def discover_ispring_course(self, url: str, max_children: int | None = None) -> list[str]:
        items = self.discover_ispring_course_items(url, max_children=max_children)
        return dedupe_keep_order([item.get("ref", "") for item in items if item.get("ref")], max_children or self.config.max_children)

    def discover_ispring(self, url: str, max_children: int | None = None) -> list[str]:
        path = urlparse(url).path or "/"
        if path.startswith("/courses") or path.startswith("/app/user-portal/courses"):
            return self.discover_ispring_portal(url, max_children=max_children)
        if "/content/info/" in path:
            return self.discover_ispring_course(url, max_children=max_children)
        return self.discover_generic_html(url, max_children=max_children)

    def discover_source(self, url: str) -> list[str]:
        host = host_of(url)
        if "ispring" in host or "hse" in host or "/content/info/" in url:
            return self.discover_ispring(url)
        if "mts-link" in host or "webinar" in host:
            return self.discover_generic_html(url)
        return self.discover_generic_html(url)

    def resolve_to_file(self, source: str) -> Path:
        if not is_url(source):
            path = Path(source).expanduser().resolve()
            if not path.exists():
                raise FileNotFoundError(path)
            if path.suffix.lower() == ".json":
                m3u8 = extract_kinescope_m3u8_from_log_json(path)
                if m3u8:
                    target_dir = self.config.downloads_dir / "kinescope-log-json" / stable_id(str(path))
                    return self.download_hls_audio_with_ffmpeg(m3u8, target_dir, preferred_stem=path.stem)
            return path
        target_dir = self.config.downloads_dir / slugify(host_of(source) or "remote") / stable_id(source)
        host = host_of(source)
        low = source.lower()
        if "disk.yandex" in host or "yadi.sk" in host:
            return self.yandex_download(source, target_dir)
        if "kinescope.io" in host or ".m3u8" in low:
            return self.resolve_kinescope_to_file(source, target_dir)
        if "youtube.com" in host or "youtu.be" in host:
            return self.download_with_ytdlp(source, target_dir)
        return self.download_http(source, target_dir)

    def process_leaf(self, source: str) -> Artifact:
        path: Path | None = None
        try:
            path = self.resolve_to_file(source)
            text, meta = extract_file_text(path, whisper_model=self.config.whisper_model, language=self.config.language)
            return Artifact(source=source, path=str(path), kind=path.suffix.lower(), extractor=meta.get("extractor", ""), sha256=sha256_file(path), size_bytes=path.stat().st_size, text_chars=len(text), ok=True, metadata={**meta, "text": text})
        except Exception as exc:
            self.audit.emit("leaf_error", source=source, error=f"{type(exc).__name__}: {exc}")
            artifact = Artifact(source=source, ok=False, error=f"{type(exc).__name__}: {exc}", metadata={"traceback": traceback.format_exc(limit=8)})
            if path and path.exists():
                artifact.path = str(path)
                artifact.kind = path.suffix.lower()
                artifact.size_bytes = path.stat().st_size
                with contextlib.suppress(Exception):
                    artifact.sha256 = sha256_file(path)
            return artifact

    def process_source(self, source: str, *, course: str = "", domain: str = "cross-domain", title: str = "") -> PipelineResult:
        start = time.time()
        result = PipelineResult(source=source, title=title or slugify(source, 80))
        manifest_path = self.config.manifests_dir / f"{stable_id(source)}.json"
        result.manifest_path = str(manifest_path)
        if self.config.resume and manifest_path.exists() and not self.config.force and not self.config.dry_run:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            return PipelineResult(**data)
        queue: list[tuple[str, int]] = [(source, 0)]
        seen: set[str] = set()
        discovered: list[str] = []
        while queue:
            current, depth = queue.pop(0)
            if current in seen:
                continue
            seen.add(current)
            if is_url(current) and depth < self.config.max_depth and not looks_downloadable(current):
                try:
                    children = [c for c in self.discover_source(current) if c not in seen]
                    if children:
                        discovered.extend(children)
                        queue.extend((child, depth + 1) for child in children[: self.config.max_children])
                        self.audit.emit("discover", source=current, children=len(children), depth=depth)
                        continue
                except Exception as exc:
                    result.artifacts.append(Artifact(source=current, ok=False, error=f"discover failed: {type(exc).__name__}: {exc}"))
            if self.config.dry_run:
                result.artifacts.append(Artifact(source=current, ok=True, metadata={"dry_run": True}))
            else:
                result.artifacts.append(self.process_leaf(current))
        result.children = dedupe_keep_order(discovered, self.config.max_children * 10)
        texts: list[str] = []
        for artifact in result.artifacts:
            text = artifact.metadata.pop("text", "") if isinstance(artifact.metadata, dict) else ""
            if text:
                texts.append(f"<!-- source: {artifact.source} -->\n{text}")
        result.ok = any(a.ok and a.text_chars for a in result.artifacts) or self.config.dry_run
        if texts and not self.config.dry_run:
            combined = "\n\n".join(texts)
            report = render_report(title or result.title, source, combined, {"path": "; ".join(a.path for a in result.artifacts if a.path), "extractor": "batch-combined"}, course=course, domain=domain)
            report_path = safe_target_path(self.config.reports_dir, f"{title or result.title}.md")
            json_path = report_path.with_suffix(".json")
            atomic_write_text(report_path, report)
            result.report_path = str(report_path)
            result.json_path = str(json_path)
        result.elapsed_seconds = round(time.time() - start, 3)
        payload = asdict(result)
        if result.json_path:
            atomic_write_json(Path(result.json_path), payload)
        if not self.config.dry_run:
            atomic_write_json(manifest_path, payload)
        return result

    def run_batch(self, sources: Sequence[str], *, course: str = "", domain: str = "cross-domain") -> list[PipelineResult]:
        results: list[PipelineResult] = []
        for source in sources:
            self.audit.emit("source_start", source=source)
            result = self.process_source(source, course=course, domain=domain)
            results.append(result)
            self.audit.emit("source_end", source=source, ok=result.ok, artifacts=len(result.artifacts))
        index_path = self.config.reports_dir / "batch_index.json"
        atomic_write_json(index_path, [asdict(r) for r in results])
        return results


def extract_pdf(path: Path) -> str:
    import fitz
    with fitz.open(path) as doc:
        return "\n\n".join((page.get_text("text") or "").strip() for page in doc if (page.get_text("text") or "").strip()).strip()


def extract_docx(path: Path) -> str:
    from docx import Document
    doc = Document(path)
    parts = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                parts.append(" | ".join(cells))
    return "\n".join(parts).strip()


def extract_pptx(path: Path) -> str:
    from pptx import Presentation
    prs = Presentation(path)
    slides: list[str] = []
    for i, slide in enumerate(prs.slides, 1):
        parts: list[str] = []
        for shape in slide.shapes:
            text = clean_whitespace(getattr(shape, "text", ""))
            if text:
                parts.append(text)
        if parts:
            slides.append(f"## Slide {i}\n" + "\n".join(parts))
    return "\n\n".join(slides).strip()


def extract_html(path: Path) -> str:
    require_requests()
    soup = BeautifulSoup(path.read_text(encoding="utf-8", errors="replace"), "html.parser")  # type: ignore[misc]
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    lines = [clean_whitespace(x) for x in soup.get_text("\n").splitlines()]
    return "\n".join(x for x in lines if x).strip()


def extract_caption(path: Path) -> str:
    out: list[str] = []
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.isdigit() or "-->" in line or line.startswith(("WEBVTT", "NOTE")):
            continue
        out.append(line)
    return "\n".join(out).strip()


def safe_extract_zip(path: Path, target: Path) -> list[Path]:
    extracted: list[Path] = []
    target = target.resolve()
    target.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path) as zf:
        for member in zf.infolist():
            member_path = PurePosixPath(member.filename)
            if member.is_dir() or member_path.is_absolute() or ".." in member_path.parts:
                continue
            dest = (target / Path(*member_path.parts)).resolve()
            if not str(dest).startswith(str(target)):
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(member) as src, dest.open("wb") as dst:
                shutil.copyfileobj(src, dst)
            extracted.append(dest)
    return extracted


def extract_zip(path: Path) -> str:
    parts: list[str] = []
    target = path.with_suffix("")
    for child in safe_extract_zip(path, target):
        if child.is_file() and child.suffix.lower() in {".txt", ".md", ".html", ".htm", ".srt", ".vtt", ".pdf", ".docx", ".pptx"}:
            with contextlib.suppress(Exception):
                text, _ = extract_file_text(child)
                if text:
                    parts.append(f"# {child.name}\n{text}")
    return "\n\n".join(parts).strip()


def get_whisper_model(name: str):
    try:
        import whisper
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("openai-whisper is not installed/importable") from exc
    if name not in _WHISPER_CACHE:
        _WHISPER_CACHE[name] = whisper.load_model(name)
    return _WHISPER_CACHE[name]


def transcribe_media_openai_whisper(path: Path, *, model_name: str = "small", language: str | None = "ru") -> tuple[str, dict]:
    model = get_whisper_model(model_name)
    result = model.transcribe(str(path), fp16=False, language=language, verbose=False)
    lines: list[str] = []
    for segment in result.get("segments", []):
        text = clean_whitespace(segment.get("text"))
        if text:
            lines.append(f"[{pretty_clock(segment.get('start', 0))}] {text}")
    result["_backend"] = "openai-whisper"
    result["_model_name"] = model_name
    return "\n".join(lines).strip(), result


def mlx_whisper_repo(model_name: str) -> str:
    if "/" in model_name:
        return model_name
    normalized = clean_whitespace(model_name).lower().replace(".en", "")
    alias = {
        "tiny": "tiny",
        "base": "base",
        "small": "small",
        "medium": "medium",
        "large": "large-v3",
        "large-v2": "large-v2",
        "large-v3": "large-v3",
        "turbo": "large-v3-turbo",
    }.get(normalized, normalized or "small")
    return f"mlx-community/whisper-{alias}-mlx"


def transcribe_media_mlx_whisper(path: Path, *, model_name: str = "small", language: str | None = "ru") -> tuple[str, dict]:
    try:
        import mlx_whisper
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("mlx_whisper is not installed/importable") from exc
    repo = mlx_whisper_repo(model_name)
    result = mlx_whisper.transcribe(str(path), path_or_hf_repo=repo, language=language)
    lines: list[str] = []
    for segment in result.get("segments", []):
        text = clean_whitespace(segment.get("text"))
        if text:
            lines.append(f"[{pretty_clock(segment.get('start', 0))}] {text}")
    result["_backend"] = "mlx-whisper"
    result["_model_name"] = repo
    return "\n".join(lines).strip(), result


def transcribe_media(path: Path, *, model_name: str = "small", language: str | None = "ru") -> tuple[str, dict]:
    try:
        return transcribe_media_openai_whisper(path, model_name=model_name, language=language)
    except RuntimeError:
        return transcribe_media_mlx_whisper(path, model_name=model_name, language=language)


def extract_file_text(path: Path, *, whisper_model: str = "small", language: str | None = "ru") -> tuple[str, dict]:
    suffix = path.suffix.lower()
    meta = {"path": str(path), "suffix": suffix, "mime_type": mimetypes.guess_type(path.name)[0] or ""}
    if suffix == ".pdf": meta["extractor"] = "pymupdf"; return extract_pdf(path), meta
    if suffix == ".docx": meta["extractor"] = "python-docx"; return extract_docx(path), meta
    if suffix == ".pptx": meta["extractor"] = "python-pptx"; return extract_pptx(path), meta
    if suffix in {".html", ".htm"}: meta["extractor"] = "beautifulsoup4"; return extract_html(path), meta
    if suffix in {".srt", ".vtt"}: meta["extractor"] = "caption-parser"; return extract_caption(path), meta
    if suffix in {".txt", ".md", ".csv", ".json"}: meta["extractor"] = "plain-text"; return path.read_text(encoding="utf-8", errors="replace").strip(), meta
    if suffix in ARCHIVE_EXTENSIONS: meta["extractor"] = "zip-recursive-safe"; return extract_zip(path), meta
    if suffix in MEDIA_EXTENSIONS:
        meta["extractor"] = "whisper"
        text, raw = transcribe_media(path, model_name=whisper_model, language=language)
        meta["transcription_language"] = raw.get("language", "")
        meta["transcription_backend"] = raw.get("_backend", "")
        meta["transcription_model"] = raw.get("_model_name", "")
        return text, meta
    meta["extractor"] = "unsupported"
    return "", meta


def extract_highlights(text: str) -> dict[str, list[str]]:
    lines = [clean_whitespace(x) for x in text.splitlines()]
    lines = [x for x in lines if x]
    return {
        "headings": dedupe_keep_order([x for x in lines if len(x) <= 100 and not x.endswith(".")], 30),
        "terms": dedupe_keep_order(re.findall(r"\b[A-ZА-ЯЁ][A-ZА-ЯЁ0-9/_-]{1,}\b", text), 60),
        "metrics_or_formula_lines": dedupe_keep_order([x for x in lines if re.search(r"(=|>=|<=|p-value|confidence|доверительн|конверси|retention|arpu|a/b|mde|srm|lift)", x, re.I)], 40),
        "tasks_or_cases": dedupe_keep_order([x for x in lines if re.search(r"(домашн|задани|упражн|exercise|homework|task|кейс|case|сделать|построить|посчитать)", x, re.I)], 30),
        "questions": dedupe_keep_order([x for x in lines if "?" in x], 30),
    }


def render_report(title: str, source: str, text: str, metadata: dict[str, Any], *, course: str = "", domain: str = "cross-domain") -> str:
    title = title or Path(metadata.get("path", "lecture")).stem
    highlights = extract_highlights(text)
    fm = {
        "title": title,
        "kind": "capture",
        "domain_candidate": domain or "cross-domain",
        "status": "raw",
        "processed": False,
        "capture_source": "lecture-pipeline-pro",
        "capture_stage": "raw",
        "engine_version": ENGINE_VERSION,
        "course": course,
        "source_url": source if is_url(source) else "",
        "artifact_path": metadata.get("path", ""),
        "extractor": metadata.get("extractor", ""),
        "text_chars": len(text),
    }
    frontmatter = ["---"] + [f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in fm.items()] + ["---"]
    sections = ["\n".join(frontmatter), "", "# Контекст", f"- source: {source}", f"- local artifact: {metadata.get('path', '-')}", f"- extractor: {metadata.get('extractor', '-')}", "", "# Быстрые сигналы"]
    for key, values in highlights.items():
        sections += [f"## {key}", *([f"- {v}" for v in values] or ["- -"])]
    sections += ["", "# Raw Text", text.strip() or "> No text extracted"]
    return "\n".join(sections).strip() + "\n"


def load_json_mapping(path: Path | None) -> dict:
    if not path:
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Automated lecture discovery/download/extraction pipeline")
    parser.add_argument("sources", nargs="*", help="URL or local path. Can also pass --sources-file.")
    parser.add_argument("--sources-file", type=Path, help="Text file with one source per line")
    parser.add_argument("--output-root", type=Path, default=Path("lecture_output"))
    parser.add_argument("--course", default="")
    parser.add_argument("--domain", default="cross-domain")
    parser.add_argument("--max-depth", type=int, default=2)
    parser.add_argument("--max-children", type=int, default=80)
    parser.add_argument("--max-download-mb", type=int, default=4096)
    parser.add_argument("--whisper-model", default="small")
    parser.add_argument("--language", default="ru")
    parser.add_argument("--cookies-json", type=Path, help='JSON mapping: {"host": "cookie=value; ..."}')
    parser.add_argument("--headers-json", type=Path, help='JSON mapping: {"host": {"Header": "value"}}')
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--no-resume", action="store_true")
    parser.add_argument("--force", action="store_true")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    sources = list(args.sources)
    if args.sources_file:
        sources.extend(parse_sources(args.sources_file.read_text(encoding="utf-8")))
    sources = parse_sources(sources)
    if not sources:
        print("No sources provided", file=sys.stderr)
        return 2
    config = PipelineConfig(
        output_root=args.output_root,
        max_depth=args.max_depth,
        max_children=args.max_children,
        max_download_mb=args.max_download_mb,
        whisper_model=args.whisper_model,
        language=None if args.language.lower() in {"", "auto", "none"} else args.language,
        dry_run=args.dry_run,
        resume=not args.no_resume,
        force=args.force,
        cookie_header_by_host=load_json_mapping(args.cookies_json),
        extra_headers_by_host=load_json_mapping(args.headers_json),
    )
    pipeline = LecturePipeline(config)
    results = pipeline.run_batch(sources, course=args.course, domain=args.domain)
    ok = sum(1 for r in results if r.ok)
    print(f"processed={len(results)} ok={ok} output={config.output_root}")
    return 0 if ok == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
