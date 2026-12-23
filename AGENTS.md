# Working on Hatchery

- Run `make start` from this checkout for automatic reloads when editing the app.
- Register utilities in `hatchery/app.py` with Streamlit navigation. Give each utility its own module with a `render()` function and utility-specific session state keys.
- Keep the video downloader’s visible UI icon-only. Keep settings out of the main flow when a sensible default is available.
- Restrict the downloader to supported video hosts, keeping temporary files scoped to each download, and the in-memory file size bounded.
- When changing startup or dependencies, verify the documented uvx command and update the README.
