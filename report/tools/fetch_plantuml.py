# Tai PlantUML (ban MIT) tu Maven Central vao report/tools/bin/ va kiem tra SHA-1.
# Cach dung: python -m report.tools.fetch_plantuml
from __future__ import annotations

import hashlib
import sys
import urllib.request
from pathlib import Path

VERSION = "1.2026.10"
BASE_URL = f"https://repo1.maven.org/maven2/net/sourceforge/plantuml/plantuml-mit/{VERSION}"
JAR_NAME = f"plantuml-mit-{VERSION}.jar"
BIN_DIR = Path(__file__).resolve().parent / "bin"
JAR_PATH = BIN_DIR / JAR_NAME


def fetch(force: bool = False) -> Path:
    if JAR_PATH.exists() and not force:
        return JAR_PATH
    BIN_DIR.mkdir(parents=True, exist_ok=True)
    data = urllib.request.urlopen(f"{BASE_URL}/{JAR_NAME}", timeout=120).read()
    expected = urllib.request.urlopen(f"{BASE_URL}/{JAR_NAME}.sha1", timeout=60).read().decode().split()[0]
    actual = hashlib.sha1(data).hexdigest()
    if actual != expected:
        raise RuntimeError(f"SHA-1 không khớp: {actual} != {expected}")
    JAR_PATH.write_bytes(data)
    return JAR_PATH


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(fetch())
