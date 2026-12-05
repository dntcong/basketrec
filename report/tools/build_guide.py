# Dung tai lieu huong dan su dung: cap nhat bang doi chieu nguon trong docs/user-guide.md, roi xuat PDF
# (Markdown -> HTML -> PDF bang trinh duyet Chromium o che do headless).
# Cach dung: python -m report.tools.build_guide --out report/build/HuongDanSuDung.pdf [--browser duong_dan_chrome]
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from markdown_it import MarkdownIt

from report.tools.build_report import ROOT
from report.tools.source_map import build_map, to_markdown

SOURCE = ROOT / "docs" / "user-guide.md"
MAP_RE = re.compile(r"(<!-- source-map:start -->\n).*?(<!-- source-map:end -->)", re.S)
IMG_RE = re.compile(r'<p><img src="([^"]+)" alt="([^"]*)"\s*/?></p>')
BROWSER_CANDIDATES = [
    os.environ.get("CHROME_PATH", ""),
    *sorted(glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\ms-playwright\chromium-*\chrome-win64\chrome.exe")), reverse=True),
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/chromium", "/usr/bin/google-chrome",
]
CSS = """
@page { size: A4; margin: 18mm 17mm 18mm 17mm;
  @bottom-center { content: counter(page) " / " counter(pages); font: 9pt "Segoe UI", Arial, sans-serif; color: #555; } }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #111; }
h1 { font-size: 20pt; margin: 0 0 8pt; color: #0b3d6e; }
h2 { font-size: 14pt; margin: 18pt 0 6pt; padding-bottom: 3pt; border-bottom: 1.5px solid #0b3d6e; color: #0b3d6e;
     break-after: avoid; }
h3 { font-size: 11.5pt; margin: 12pt 0 4pt; break-after: avoid; }
p, li { margin: 4pt 0; }
table { border-collapse: collapse; width: 100%; font-size: 9pt; margin: 6pt 0 10pt; }
th, td { border: 1px solid #b9c2cc; padding: 3pt 5pt; vertical-align: top; text-align: left; overflow-wrap: anywhere; }
th { background: #e8eef5; }
tr { break-inside: avoid; }
code { font-family: Consolas, "Courier New", monospace; font-size: 9pt; background: #f2f4f7; padding: 0 2pt; }
pre { background: #f5f7fa; border: 1px solid #d5dbe3; padding: 6pt 8pt; white-space: pre-wrap; break-inside: avoid; }
pre code { background: none; padding: 0; font-size: 8.5pt; }
figure { margin: 8pt 0 12pt; text-align: center; break-inside: avoid; }
figure img { max-width: 100%; max-height: 120mm; border: 1px solid #d5dbe3; }
figcaption { font-size: 9pt; font-style: italic; color: #333; margin-top: 3pt; }
.source-map table { font-size: 8.5pt; table-layout: fixed; }
.source-map td:nth-child(1), .source-map th:nth-child(1) { width: 10%; }
.source-map td:nth-child(2), .source-map th:nth-child(2) { width: 27%; }
.source-map td:nth-child(3), .source-map th:nth-child(3) { width: 25%; }
.source-map code { font-size: 8pt; }
"""


def update_source_map(text: str) -> str:
    """Thay bang doi chieu giua hai dau danh dau bang ban moi sinh tu nguon bao cao."""
    if not MAP_RE.search(text):
        raise ValueError("Thiếu dấu <!-- source-map:start/end --> trong docs/user-guide.md")
    return MAP_RE.sub(lambda m: m.group(1) + to_markdown(build_map()) + m.group(2), text)


def to_html(text: str) -> str:
    body = MarkdownIt("commonmark").enable("table").render(text)
    body = IMG_RE.sub(r'<figure><img src="\1" alt="\2"><figcaption>\2</figcaption></figure>', body)
    return (f'<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><base href="{ROOT.as_uri()}/">'
            f"<title>Hướng dẫn sử dụng BasketRec</title><style>{CSS}</style></head><body>{body}</body></html>")


def find_browser(explicit: str | None) -> str:
    for path in [explicit or "", *BROWSER_CANDIDATES]:
        if path and Path(path).exists():
            return path
    raise FileNotFoundError("Không tìm thấy Chrome, Chromium hoặc Edge; chỉ định bằng --browser hoặc biến CHROME_PATH")


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Dựng HuongDanSuDung.pdf từ docs/user-guide.md")
    parser.add_argument("--out", type=Path, default=ROOT / "report" / "build" / "HuongDanSuDung.pdf")
    parser.add_argument("--browser", help="Đường dẫn Chrome, Chromium hoặc Edge")
    args = parser.parse_args(argv)

    text = update_source_map(SOURCE.read_text(encoding="utf-8"))
    SOURCE.write_text(text, encoding="utf-8", newline="\n")
    html_path = args.out.with_suffix(".html")
    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(to_html(text), encoding="utf-8")
    out = args.out.resolve()
    subprocess.run([find_browser(args.browser), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", html_path.resolve().as_uri()], check=True, capture_output=True)
    print(json.dumps({"out": str(out), "html": str(html_path)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
