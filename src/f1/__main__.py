"""Atalho: `poetry run python -m f1` inicia o dashboard."""

import subprocess
import sys
from pathlib import Path


def main() -> int:
    dashboard = Path(__file__).parent / "app" / "dashboard.py"
    return subprocess.call([sys.executable, "-m", "streamlit", "run", str(dashboard)])


if __name__ == "__main__":
    raise SystemExit(main())
