import logging
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

import streamlit as st
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError, sanitize_filename

MAX_BYTES = 100 * 1024 * 1024
logger = logging.getLogger(__name__)


def video_url(link: str) -> str:
    """Normalize supported video links and drop tracking parameters."""
    url = urlsplit(link.strip())
    host = url.netloc.lower()
    if url.scheme not in {"http", "https"}:
        raise ValueError("Expected an HTTP video link.")

    video_id = ""
    if host == "youtu.be":
        video_id = url.path.strip("/")
    elif host in {"youtube.com", "www.youtube.com", "m.youtube.com"}:
        if url.path == "/watch":
            video_id = parse_qs(url.query).get("v", [""])[0]
        elif url.path.startswith(("/shorts/", "/live/")):
            video_id = url.path.rstrip("/").rsplit("/", 1)[-1]
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        return f"https://www.youtube.com/watch?v={video_id}"

    if host in {"facebook.com", "www.facebook.com", "m.facebook.com"}:
        if url.path.rstrip("/") in {"/watch", "/video.php"}:
            video_id = parse_qs(url.query).get("v", [""])[0]
        else:
            match = re.fullmatch(r"/(?:reel|(?:[^/]+/)?videos)/([0-9]+)/?", url.path)
            video_id = match[1] if match else ""
        if re.fullmatch(r"[0-9]+", video_id):
            return f"https://www.facebook.com/watch/?v={video_id}"
    if host == "fb.watch" and re.fullmatch(r"/[A-Za-z0-9_-]+/?", url.path):
        return f"https://fb.watch{url.path}"
    raise ValueError("Expected a supported video link.")


def check_download_size(progress: dict) -> None:
    if progress.get("downloaded_bytes", 0) > MAX_BYTES:
        raise DownloadError("Download exceeded 100 MB.")


def download_video(url: str) -> tuple[str, bytes]:
    with TemporaryDirectory(prefix="hatchery-") as directory:
        output = Path(directory) / "video.mp4"
        options = {
            "outtmpl": str(output.with_suffix(".%(ext)s")),
            "format": "bv[ext=mp4][vcodec^=avc1][height<=720]+ba[ext=m4a]/b[ext=mp4][height<=?720]",
            "merge_output_format": "mp4",
            "noplaylist": True,
            "quiet": True,
            "max_filesize": MAX_BYTES,
            "match_filter": lambda info, *, incomplete: (
                "Live broadcasts are unavailable until they end."
                if info.get("is_live") else None
            ),
            "progress_hooks": [check_download_size],
            "socket_timeout": 20,
            "retries": 2,
        }
        with YoutubeDL(options) as downloader:
            info = downloader.extract_info(url, download=True)
        if not output.is_file() or output.stat().st_size > MAX_BYTES:
            raise DownloadError("No MP4 within the download size limit.")
        title = sanitize_filename(info.get("title") or "video")
        return f"{title}.mp4", output.read_bytes()


def render() -> None:
    st.html("""
        <style>
        [data-testid="stHeader"],
        .st-key-video_panel [data-testid="InputInstructions"] {
            display: none;
        }
        .st-key-video_panel h1 {
            text-align: center;
            color: var(--st-primary-color);
            padding: 0.3rem 0 0.8rem;
        }
        .st-key-video_panel button,
        .st-key-video_panel input {
            min-height: 3.5rem;
        }
        .st-key-video_panel button [data-testid="stIconMaterial"] {
            font-size: 1.65rem;
        }
        .st-key-video_panel button [data-testid="stMarkdownContainer"] {
            position: absolute;
            width: 1px;
            height: 1px;
            overflow: hidden;
            clip-path: inset(50%);
        }
        </style>
    """)
    with st.container(key="video_panel", border=True):
        with st.form("video_download", border=False):
            link = st.text_input(
                "Video link", icon=":material/link:", label_visibility="collapsed",
            )
            submitted = st.form_submit_button(
                "Prepare video", icon=":material/download:", type="primary", width="stretch",
            )

        if submitted:
            st.session_state.pop("video_download_file", None)
            try:
                url = video_url(link)
            except ValueError:
                st.warning(":material/link_off:")
                return

            with st.spinner(""):
                try:
                    st.session_state.video_download_file = download_video(url)
                except (DownloadError, OSError):
                    logger.exception("Could not prepare video")
                    st.error(":material/error:")
                    return

        if result := st.session_state.get("video_download_file"):
            filename, data = result
            st.download_button(
                "Save video", data, filename, "video/mp4", icon=":material/download:",
                on_click="ignore", type="secondary", width="stretch",
            )
