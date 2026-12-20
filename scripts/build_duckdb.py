"""Load the raw downloads into data/corridors.duckdb and write data/interim/countries.parquet.

Usage:  python scripts/build_duckdb.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from corridors.load import DB, build  # noqa: E402

if __name__ == "__main__":
    build()
    print(f"built {DB}")
