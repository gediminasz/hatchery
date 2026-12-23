import logging
from pathlib import Path
from tempfile import TemporaryDirectory

import streamlit as st
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError, sanitize_filename

MAX_BYTES = 100 * 1024 * 1024
logger = logging.getLogger(__name__)


def check_download_size(progress: dict) -> None:
    if progress.get("downloaded_bytes", 0) > MAX_BYTES:
        raise DownloadError("Download exceeded 100 MB.")


def download_video(url: str) -> tuple[str, bytes]:
    with TemporaryDirectory(prefix="yt-dlp-") as directory:
        output = Path(directory) / "video.mp4"
        options = {
            "outtmpl": str(output.with_suffix(".%(ext)s")),
            "format": "bv[ext=mp4][vcodec^=avc1][height<=720]+ba[ext=m4a]/b[ext=mp4][height<=?720]",
            "merge_output_format": "mp4",
            "noplaylist": True,
            "playlist_items": "1",
            "quiet": True,
            "color": "never",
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
        if entries := info.get("entries"):
            info = next(iter(entries), None) or {}
        title = sanitize_filename(info.get("title") or "video")
        return f"{title}.mp4", output.read_bytes()


def render() -> None:
    with st.form("video_download", border=False):
        url = st.text_input(
            "Video URL",
            placeholder="Video URL",
            icon=":material/link:",
            label_visibility="collapsed",
        )
        submitted = st.form_submit_button(
            "", icon=":material/check:", type="primary", width="stretch",
        )

    if submitted:
        st.session_state.pop("video_download_file", None)
        with st.spinner(""):
            try:
                st.session_state.video_download_file = download_video(url.strip())
            except (DownloadError, OSError) as e:
                logger.exception("Could not prepare video")
                st.error(f":material/error: {e}")
                return

    if result := st.session_state.get("video_download_file"):
        filename, data = result
        st.download_button(
            "", data, filename, "video/mp4", icon=":material/download:",
            on_click="ignore", type="secondary", width="stretch",
        )
