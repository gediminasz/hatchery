import sys
from pathlib import Path

from streamlit.web.cli import main as streamlit


def main() -> None:
    app = Path(__file__).with_name("app.py")
    sys.argv[1:1] = [
        "run",
        str(app),
        "--server.address=0.0.0.0",
        "--server.port=8501",
        "--server.headless=true",
        "--browser.gatherUsageStats=false",
    ]
    streamlit()
