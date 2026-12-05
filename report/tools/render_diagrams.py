# Dung cac so do PlantUML trong report/diagrams thanh PNG trong report/assets/diagrams.
# Cach dung: python -m report.tools.render_diagrams [ten_so_do ...]
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from report.tools.fetch_plantuml import fetch

ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = ROOT / "report" / "diagrams"
OUT_DIR = ROOT / "report" / "assets" / "diagrams"


def render(names: list[str] | None = None) -> list[Path]:
    jar = fetch()
    sources = sorted(p for p in SRC_DIR.glob("*.puml") if not names or p.stem in names)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cmd = ["java", "-Djava.awt.headless=true", "-jar", str(jar), "-tpng", "-charset", "UTF-8",
           "-failfast2", "-o", str(OUT_DIR)] + [str(p) for p in sources]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if result.returncode != 0:
        raise RuntimeError(f"PlantUML lỗi:\n{result.stdout}\n{result.stderr}")
    return [OUT_DIR / f"{p.stem}.png" for p in sources]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for path in render(sys.argv[1:] or None):
        print(path)
