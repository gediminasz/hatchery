# Hatchery

Hatchery is a Streamlit app for small browser-based utilities. The video downloader is the first one. Paste a Facebook or YouTube link into the link field, click the play icon to prepare the video, then click the download icon to save the MP4. Hatchery disables Streamlit’s first-run email prompt and usage tracking.

## Run locally

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), [FFmpeg](https://ffmpeg.org/download.html), and [Deno](https://docs.deno.com/runtime/getting_started/installation/). Make sure `uvx`, `ffmpeg`, and `deno` are on your PATH. From this checkout, run:

```sh
uvx --with-editable . streamlit run hatchery/app.py --server.address 127.0.0.1 --server.headless true --browser.gatherUsageStats false --server.runOnSave true
```

If you have Make installed, `make start` runs the same command. Streamlit watches the files in your checkout and reloads the open app when you save.

Open <http://localhost:8501>. Press Ctrl+C in the terminal to stop the app.

## Run on a server

Install the same prerequisites and put a checkout on the server. Replace `/opt/hatchery` with its actual path. Start the app with one command:

```sh
uvx --from /opt/hatchery hatchery --server.address 0.0.0.0 --server.port 8501
```

Visit `http://YOUR_SERVER:8501` from your private network. For access over the internet, bind to `127.0.0.1` and use an HTTPS reverse proxy with authentication. The app has no built-in sign-in. To keep it running after logout or a reboot, use the same command in your service manager.

If a video site changes and downloads stop working, add `--upgrade-package yt-dlp` before `--from` to refresh yt-dlp.

## What it downloads

The app handles a single public Facebook or YouTube video at a time, including Facebook Watch, Reels, and YouTube Shorts, and saves an MP4 up to 100 MB, capped at 720p when resolution is available. Use it for videos you have permission to download. Temporary files are removed after each attempt. The latest download stays in memory for the browser session so you can save it.
