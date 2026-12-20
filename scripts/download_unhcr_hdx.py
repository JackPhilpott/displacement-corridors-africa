"""Download the unhcr_hdx files listed in config.yml into data/raw/ (see data/README.md for the licence).

Usage:  python scripts/download_unhcr_hdx.py [--repin]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from corridors.download import download_source  # noqa: E402

if __name__ == "__main__":
    sys.exit(download_source("unhcr_hdx", sys.argv[1:]))
