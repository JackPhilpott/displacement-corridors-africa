"""Compare the loaded UNHCR and IDMC totals with their published copies and write docs/checks.md.

Usage:  python scripts/check_totals.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from corridors.checks import CHECKS_MD, run  # noqa: E402

if __name__ == "__main__":
    for c in run():
        print(f"{c.name}: {c.compared:,} compared, {len(c.mismatches):,} mismatches")
    print(f"wrote {CHECKS_MD}")
